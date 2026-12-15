"""Full-Tablet Structural Map of Mamari (Tablet C, All 28 Lines).

Maps all 28 lines of Mamari (Ca01-Ca14, Cb01-Cb14) to answer:
1. Does the remaining 87.5% of Mamari outside Ca06-08 share calendar dividers,
   crescent (040) runs, or structured list templates?
2. How does Mamari partition by line/side (Core vs Tail, vocabulary richness,
   crescent density, 76 density, reduplication/ABAB, repeating motifs)?
3. Which multi-sign passages (3-grams and 4-grams) on Mamari appear on other
   tablets in A-Z?

Usage:
    python3 rongorongo/discovery/mamari_map.py
"""
from __future__ import annotations

import collections
import json
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parent.parent
ATLAS_DB = REPO / 'rongorongo' / 'atlas' / 'local' / 'atlas.sqlite'
GRAPHEME_MAP = REPO / 'rongorongo' / 'taxonomy' / 'grapheme_map.json'


def main() -> None:
    gmap_doc = json.loads(GRAPHEME_MAP.read_text())
    code_to_t1: dict[int, list[str]] = {
        int(e['code']): list(e['graphemes']) for e in gmap_doc['tier1']
    }

    con = sqlite3.connect(f'file:{ATLAS_DB}?mode=ro', uri=True)
    rows = con.execute("""
        SELECT l.item, l.label, m.seq, m.unit, m.part, m.raw, m.code, m.status
        FROM marks m JOIN lines l ON m.line = l.id
        WHERE l.edition = 'ceipp'
        ORDER BY l.item, l.label, m.seq
    """).fetchall()
    con.close()

    # Build corpus-wide Tier-1 frequency to define Core (top 52) vs Tail
    t1_all_counts: collections.Counter[str] = collections.Counter()
    by_item_line_codes: dict[tuple[str, str], list[int]] = collections.defaultdict(list)
    by_item_line_t1: dict[tuple[str, str], list[str]] = collections.defaultdict(list)
    mamari_units: dict[str, int] = collections.Counter()

    for item, label, seq, unit, part, raw, code, status in rows:
        if status == 'numbered' and code not in (None, 0, 999):
            c = int(code)
            t1s = code_to_t1.get(c, [f'b{c}'])
            by_item_line_codes[(item, label)].append(c)
            by_item_line_t1[(item, label)].extend(t1s)
            t1_all_counts.update(t1s)
            if item == 'C' and part == 1:
                mamari_units[label] += 1

    core52 = {g for g, _ in t1_all_counts.most_common(52)}

    # 1. Line-by-line structural profile of all 28 Mamari lines
    mamari_lines = sorted(
        [(label, by_item_line_codes[('C', label)], by_item_line_t1[('C', label)])
         for (it, label) in by_item_line_codes if it == 'C']
    )

    line_profiles = []
    cal_lines = {'Ca06', 'Ca07', 'Ca08'}
    for label, codes, t1s in mamari_lines:
        n_c = len(codes)
        n_t1 = len(t1s)
        c40 = sum(1 for c in codes if c == 40)
        c41 = sum(1 for c in codes if c == 41)
        c711 = sum(1 for c in codes if c == 711)
        c76 = sum(1 for c in codes if c == 76)
        c200 = sum(1 for c in codes if c == 200)
        c600 = sum(1 for c in codes if c in (400, 600))
        tail_n = sum(1 for g in t1s if g not in core52)
        redup = sum(1 for a, b in zip(t1s, t1s[1:]) if a == b)
        abab = sum(
            1 for i in range(len(t1s) - 3)
            if t1s[i] == t1s[i + 2] and t1s[i + 1] == t1s[i + 3] and t1s[i] != t1s[i + 1]
        )
        # Longest consecutive run of 40s
        max40 = cur = 0
        for c in codes:
            if c == 40:
                cur += 1
                max40 = max(max40, cur)
            else:
                cur = 0
        line_profiles.append({
            'line': label,
            'side': 'Ca' if label.startswith('Ca') else 'Cb',
            'in_calendar': label in cal_lines,
            'ceipp_codes': n_c,
            't1_tokens': n_t1,
            't1_types': len(set(t1s)),
            'ttr': round(len(set(t1s)) / max(1, n_t1), 3),
            'tail_rate': round(tail_n / max(1, n_t1), 3),
            'c040': c40,
            'max_run_040': max40,
            'c041': c41,
            'c711': c711,
            'c076': c76,
            'c200': c200,
            'c400_600': c600,
            'redup': redup,
            'abab': abab,
        })

    # 2. Internal repeating motifs on Mamari OUTSIDE Ca06-08 vs INSIDE Ca06-08
    outside_ng3: collections.Counter[tuple[int, int, int]] = collections.Counter()
    outside_ng3_lines: dict[tuple[int, int, int], list[str]] = collections.defaultdict(list)
    outside_ng2: collections.Counter[tuple[int, int]] = collections.Counter()
    outside_ng2_lines: dict[tuple[int, int], set[str]] = collections.defaultdict(set)
    cal_ng3: collections.Counter[tuple[int, int, int]] = collections.Counter()

    for label, codes, _ in mamari_lines:
        for i in range(len(codes) - 2):
            tg = (codes[i], codes[i + 1], codes[i + 2])
            if label in cal_lines:
                cal_ng3[tg] += 1
            else:
                outside_ng3[tg] += 1
                outside_ng3_lines[tg].append(label)
        if label not in cal_lines:
            for i in range(len(codes) - 1):
                bg = (codes[i], codes[i + 1])
                outside_ng2[bg] += 1
                outside_ng2_lines[bg].add(label)

    # Check whether calendar divider signs (390, 41, 378, 670, 8, 78, 711) or 40 recur outside Ca06-08
    cal_divider_bigrams = {(390, 41), (41, 378), (378, 41), (41, 670), (670, 8), (8, 78), (78, 711), (40, 40)}
    cal_motifs_outside = {
        f'{a}-{b}': {'count': outside_ng2[(a, b)], 'lines': sorted(outside_ng2_lines[(a, b)])}
        for (a, b) in sorted(cal_divider_bigrams)
        if outside_ng2[(a, b)] > 0
    }

    # 3. Cross-tablet shared 4-grams & 3-grams involving Mamari (outside Ca06-08 vs inside)
    other_4g: dict[tuple[int, int, int, int], set[str]] = collections.defaultdict(set)
    other_3g: dict[tuple[int, int, int], set[str]] = collections.defaultdict(set)
    for (item, label), codes in by_item_line_codes.items():
        if item == 'C':
            continue
        for i in range(len(codes) - 3):
            other_4g[(codes[i], codes[i + 1], codes[i + 2], codes[i + 3])].add(f'{item}:{label}')
        for i in range(len(codes) - 2):
            other_3g[(codes[i], codes[i + 1], codes[i + 2])].add(item)

    shared_4g_hits = []
    shared_3g_by_other: collections.Counter[str] = collections.Counter()
    for label, codes, _ in mamari_lines:
        for i in range(len(codes) - 3):
            fg = (codes[i], codes[i + 1], codes[i + 2], codes[i + 3])
            if fg in other_4g:
                shared_4g_hits.append({
                    'mamari_line': label,
                    'in_calendar': label in cal_lines,
                    'codes': list(fg),
                    'other_witnesses': sorted(other_4g[fg])[:6],
                })
        seen3 = set()
        for i in range(len(codes) - 2):
            tg = (codes[i], codes[i + 1], codes[i + 2])
            if tg in other_3g and tg not in seen3:
                seen3.add(tg)
                for it in other_3g[tg]:
                    shared_3g_by_other[it] += 1

    # 4. Compare Ca (non-cal) vs Calendar (Ca06-08) vs Cb (verso)
    def agg(pred) -> dict:
        sub = [r for r in line_profiles if pred(r)]
        n_c = sum(r['ceipp_codes'] for r in sub)
        n_t1 = sum(r['t1_tokens'] for r in sub)
        return {
            'lines': len(sub),
            'ceipp_codes': n_c,
            't1_tokens': n_t1,
            'c040_total': sum(r['c040'] for r in sub),
            'c040_per_100': round(100 * sum(r['c040'] for r in sub) / max(1, n_c), 2),
            'c041_total': sum(r['c041'] for r in sub),
            'c711_total': sum(r['c711'] for r in sub),
            'c076_total': sum(r['c076'] for r in sub),
            'c200_total': sum(r['c200'] for r in sub),
            'c400_600_total': sum(r['c400_600'] for r in sub),
            'tail_rate': round(sum(r['tail_rate'] * r['t1_tokens'] for r in sub) / max(1, n_t1), 3),
            'redup_per_100': round(100 * sum(r['redup'] for r in sub) / max(1, n_t1), 2),
            'abab_total': sum(r['abab'] for r in sub),
        }

    out = {
        'section_comparison': {
            'calendar_Ca06_08': agg(lambda r: r['in_calendar']),
            'recto_non_calendar_Ca': agg(lambda r: r['side'] == 'Ca' and not r['in_calendar']),
            'verso_Cb': agg(lambda r: r['side'] == 'Cb'),
        },
        'calendar_motifs_outside_Ca06_08': cal_motifs_outside,
        'top_repeating_3grams_outside_calendar': [
            {'codes': list(tg), 'count': cnt, 'lines': outside_ng3_lines[tg]}
            for tg, cnt in outside_ng3.most_common(12)
            if cnt >= 2
        ],
        'top_repeating_2grams_outside_calendar': [
            {'codes': list(bg), 'count': cnt, 'n_lines': len(outside_ng2_lines[bg])}
            for bg, cnt in outside_ng2.most_common(12)
            if cnt >= 4
        ],
        'cross_tablet_shared_4grams': shared_4g_hits,
        'cross_tablet_shared_3grams_top_objects': shared_3g_by_other.most_common(10),
        'line_profiles': line_profiles,
    }

    local_dir = ROOT / 'local'
    local_dir.mkdir(exist_ok=True)
    (local_dir / 'mamari_map.json').write_text(json.dumps(out, indent=2) + '\n')
    print(json.dumps({k: v for k, v in out.items() if k != 'line_profiles'}, indent=2))


if __name__ == '__main__':
    main()
