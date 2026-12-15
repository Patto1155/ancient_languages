"""Cross-object Smith-Waterman parallel-passage aligner for Rongorongo (CEIPP).

Aligns lines across distinct objects to discover:
1. High-confidence parallel passages (independent of prior exemplar lists).
2. Flanked 1-to-1 empirical sign substitutions (M [X vs Y] M) — separating visual
   allographs from potential functional/lexical variants using pixel-atlas prototypes.
3. Flanked 1-sign optional insertions/deletions (M [X vs -] M).

Usage:
    python3 rongorongo/parallels/align.py
"""
from __future__ import annotations

import collections
import csv
import json
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ATLAS_DB = ROOT.parent / 'atlas' / 'local' / 'atlas.sqlite'
PIXELS_DIR = ROOT.parent / 'atlas' / 'local' / 'pixels'


def load_ceipp_lines(db_path: Path) -> list[tuple[str, str, list[int]]]:
    con = sqlite3.connect(f'file:{db_path}?mode=ro', uri=True)
    rows = con.execute("""
        SELECT l.item, m.line, m.code, m.status
        FROM marks m JOIN lines l ON m.line = l.id
        WHERE l.edition = 'ceipp'
        ORDER BY m.line, m.seq
    """).fetchall()
    con.close()

    by_line: dict[tuple[str, str], list[int]] = collections.defaultdict(list)
    for item, line_id, code, status in rows:
        if status == 'numbered' and code is not None and code not in (0, 999):
            by_line[(item, line_id)].append(int(code))
    return [(item, line_id, seq) for (item, line_id), seq in sorted(by_line.items()) if len(seq) >= 6]


def smith_waterman(
    a: list[int],
    b: list[int],
    match: int = 3,
    mismatch: int = -2,
    gap: int = -3,
) -> tuple[int, list[tuple[int | None, int | None]], int, int]:
    """Return best local alignment (score, aligned_pairs, start_a, start_b)."""
    n, m = len(a), len(b)
    H = [[0] * (m + 1) for _ in range(n + 1)]
    T = [[0] * (m + 1) for _ in range(n + 1)]  # 1=diag, 2=up(gap in b), 3=left(gap in a)
    best_score = 0
    best_pos = (0, 0)

    for i in range(1, n + 1):
        ai = a[i - 1]
        hi = H[i]
        hprev = H[i - 1]
        ti = T[i]
        for j in range(1, m + 1):
            d = hprev[j - 1] + (match if ai == b[j - 1] else mismatch)
            u = hprev[j] + gap
            l = hi[j - 1] + gap
            best = 0
            tb = 0
            if d > best:
                best, tb = d, 1
            if u > best:
                best, tb = u, 2
            if l > best:
                best, tb = l, 3
            hi[j] = best
            ti[j] = tb
            if best > best_score:
                best_score = best
                best_pos = (i, j)

    if best_score == 0:
        return 0, [], 0, 0

    pairs: list[tuple[int | None, int | None]] = []
    i, j = best_pos
    while i > 0 and j > 0 and H[i][j] > 0:
        tb = T[i][j]
        if tb == 1:
            pairs.append((a[i - 1], b[j - 1]))
            i -= 1
            j -= 1
        elif tb == 2:
            pairs.append((a[i - 1], None))
            i -= 1
        elif tb == 3:
            pairs.append((None, b[j - 1]))
            j -= 1
        else:
            break
    pairs.reverse()
    return best_score, pairs, i, j


def load_visual_prototypes() -> dict[int, list[float]]:
    """Compute mean L2-normalized pixel feature vector per Barthel base code if pixel atlas exists."""
    feat_path = PIXELS_DIR / 'features.npy'
    idx_path = PIXELS_DIR / 'index.csv'
    if not (feat_path.exists() and idx_path.exists()):
        return {}
    try:
        import numpy as np
    except ImportError:
        return {}

    feats = np.load(feat_path, mmap_mode='r')
    sums: dict[int, np.ndarray] = {}
    counts: collections.Counter[int] = collections.Counter()
    with idx_path.open() as f:
        for row in csv.DictReader(f):
            if row.get('edition') != 'barthel':
                continue
            code_str = row.get('code') or ''
            if not code_str.isdigit():
                continue
            code = int(code_str)
            ridx = int(row['row'])
            vec = np.asarray(feats[ridx], dtype=np.float64)
            if code not in sums:
                sums[code] = vec.copy()
            else:
                sums[code] += vec
            counts[code] += 1

    protos: dict[int, list[float]] = {}
    for code, v in sums.items():
        norm = float(np.linalg.norm(v))
        if norm > 0:
            protos[code] = (v / norm).tolist()
    return protos


def cosine(u: list[float] | None, v: list[float] | None) -> float | None:
    if not u or not v:
        return None
    return sum(x * y for x, y in zip(u, v))


def main() -> None:
    lines = load_ceipp_lines(ATLAS_DB)
    # Pre-filter candidate cross-object line pairs sharing at least one 3-gram for speed
    trigrams: dict[tuple[int, int, int], list[int]] = collections.defaultdict(list)
    for idx, (_, _, seq) in enumerate(lines):
        seen_in_line: set[tuple[int, int, int]] = set()
        for i in range(len(seq) - 2):
            tg = (seq[i], seq[i + 1], seq[i + 2])
            if tg not in seen_in_line:
                seen_in_line.add(tg)
                trigrams[tg].append(idx)

    cand_pairs: collections.Counter[tuple[int, int]] = collections.Counter()
    for idxs in trigrams.values():
        if len(idxs) > 40:
            continue
        for p in range(len(idxs)):
            i = idxs[p]
            item_i = lines[i][0]
            for q in range(p + 1, len(idxs)):
                j = idxs[q]
                if item_i != lines[j][0]:
                    cand_pairs[(i, j)] += 1

    alignments = []
    subs: collections.Counter[tuple[int, int]] = collections.Counter()
    sub_examples: dict[tuple[int, int], list[str]] = collections.defaultdict(list)
    sub_obj_pairs: dict[tuple[int, int], set[tuple[str, str]]] = collections.defaultdict(set)
    indels: collections.Counter[int] = collections.Counter()
    indel_obj_pairs: dict[int, set[tuple[str, str]]] = collections.defaultdict(set)

    for (i, j), shared_tg in sorted(cand_pairs.items()):
        if shared_tg < 2:
            continue
        item_a, line_a, seq_a = lines[i]
        item_b, line_b, seq_b = lines[j]
        score, pairs, sa, sb = smith_waterman(seq_a, seq_b)
        if score < 15 or len(pairs) < 6:
            continue
        matches = sum(1 for x, y in pairs if x is not None and x == y)
        identity = matches / len(pairs)
        if identity < 0.65:
            continue

        alignments.append({
            'line_a': line_a,
            'line_b': line_b,
            'item_a': item_a,
            'item_b': item_b,
            'score': score,
            'length': len(pairs),
            'matches': matches,
            'identity': round(identity, 4),
            'start_a': sa,
            'start_b': sb,
        })

        obj_pair = tuple(sorted((item_a, item_b)))
        # Extract strictly flanked 1-to-1 substitutions and 1-sign indels
        for k in range(1, len(pairs) - 1):
            prev_x, prev_y = pairs[k - 1]
            cur_x, cur_y = pairs[k]
            next_x, next_y = pairs[k + 1]
            if prev_x is None or prev_x != prev_y:
                continue
            if next_x is None or next_x != next_y:
                continue
            if cur_x is not None and cur_y is not None and cur_x != cur_y:
                pair_key = (min(cur_x, cur_y), max(cur_x, cur_y))
                subs[pair_key] += 1
                sub_obj_pairs[pair_key].add(obj_pair)
                if len(sub_examples[pair_key]) < 4:
                    sub_examples[pair_key].append(
                        f'{line_a} vs {line_b}: {prev_x} [{cur_x}/{cur_y}] {next_x}'
                    )
            elif (cur_x is None) ^ (cur_y is None):
                sym = cur_x if cur_x is not None else cur_y
                assert sym is not None
                indels[sym] += 1
                indel_obj_pairs[sym].add(obj_pair)

    protos = load_visual_prototypes()
    top_subs = []
    for (x, y), cnt in subs.most_common(30):
        sim = cosine(protos.get(x), protos.get(y))
        top_subs.append({
            'code_a': x,
            'code_b': y,
            'count': cnt,
            'object_pairs': sorted(f'{a}-{b}' for a, b in sub_obj_pairs[(x, y)]),
            'barthel_visual_cosine': round(sim, 4) if sim is not None else None,
            'examples': sub_examples[(x, y)],
        })

    top_indels = [
        {
            'code': code,
            'count': cnt,
            'object_pairs': sorted(f'{a}-{b}' for a, b in indel_obj_pairs[code]),
        }
        for code, cnt in indels.most_common(20)
    ]

    summary = {
        'aligned_line_pairs': len(alignments),
        'total_flanked_substitutions': sum(subs.values()),
        'distinct_substitution_pairs': len(subs),
        'total_flanked_indels': sum(indels.values()),
        'top_substitutions': top_subs,
        'top_optional_signs': top_indels,
        # Every flanked substitution pair (consumed by rongorongo/taxonomy/build_graphemes.py).
        'all_substitutions': [
            {
                'code_a': x,
                'code_b': y,
                'count': cnt,
                'object_pairs': sorted(f'{a}-{b}' for a, b in sub_obj_pairs[(x, y)]),
                'barthel_visual_cosine': (lambda s: round(s, 4) if s is not None else None)(
                    cosine(protos.get(x), protos.get(y))),
            }
            for (x, y), cnt in sorted(subs.items(), key=lambda kv: (-kv[1], kv[0]))
        ],
        'top_alignments': sorted(alignments, key=lambda r: (-r['score'], r['line_a'], r['line_b']))[:20],
    }

    local_dir = ROOT / 'local'
    local_dir.mkdir(exist_ok=True)
    (local_dir / 'alignments.json').write_text(json.dumps(summary, indent=2) + '\n')

    print(f"Aligned cross-object line pairs (score>=15, len>=6, id>=0.65): {summary['aligned_line_pairs']}")
    print(f"Flanked 1-to-1 substitutions: {summary['total_flanked_substitutions']} across {summary['distinct_substitution_pairs']} distinct pairs")
    print('\nTop 15 empirical substitutions (with Barthel prototype visual cosine):')
    for row in top_subs[:15]:
        sim_s = f"{row['barthel_visual_cosine']:.3f}" if row['barthel_visual_cosine'] is not None else 'n/a'
        print(f"  {row['code_a']:>3} <-> {row['code_b']:<3}  n={row['count']:<3}  vis_cos={sim_s}  pairs={','.join(row['object_pairs'])}")
    print('\nTop 10 flanked optional (inserted/deleted) signs:')
    for row in top_indels[:10]:
        print(f"  {row['code']:>3}  n={row['count']:<3}  pairs={','.join(row['object_pairs'])}")


if __name__ == '__main__':
    main()
