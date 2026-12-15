"""Tiered per-line edition aligner: additive ``tiered_anchors`` table and ``discrepancy_queue`` view.

The strict ``anchors`` table from build.py (unique, reciprocal five-sign windows) is left
untouched. This script adds a second, explicitly tiered layer to ``local/atlas.sqlite``:

  exact_5gram   copy of every existing ``anchors`` row (score = number of windows)
  dp_high_conf  CEIPP numbered mark aligned to the *same* base code by a semi-global
                Needleman-Wunsch alignment of the paired line, where the line alignment has
                identity >= 0.75, the line pairing is reciprocal 1-to-1, and neither the CEIPP
                mark nor the target mark already holds an ``anchors`` row for that edition
                (score = line identity)
  disputed      aligned position inside such a high-identity line alignment where both marks
                carry numeric codes that differ (score = line identity)

Line pairing per object and edition: candidates are the same label (rongopy ``Aa1`` is read as
``Aa01``), the ``staff-lines.csv`` crosswalk for the Staff (I), and the target line holding most
of the CEIPP line's existing anchors. The best candidate by identity wins; if two CEIPP lines
claim one target line only the higher-identity pairing is kept (reciprocity).

Scoring: equal numeric codes +3, unequal numeric codes -1, any non-numbered mark 0, gap -2;
leading and trailing gaps are free. Codes compare by integer Barthel base (suffixes ignored).

Usage:
    python3 rongorongo/atlas/align_editions.py [--db PATH] [--report]
"""
from __future__ import annotations

import argparse
import collections
import csv
import json
import re
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DEFAULT_DB = ROOT / 'local' / 'atlas.sqlite'
CROSSWALK = ROOT / 'staff-lines.csv'
REPORT_JSON = ROOT / 'alignment_metrics.json'
EDITIONS = ('barthel', 'fischer', 'rrtop', 'rongopy')
VECTOR_EDITIONS = ('barthel', 'fischer')
MIN_IDENTITY = 0.75
MATCH, MISMATCH, NEUTRAL, GAP = 3, -1, 0, -2
# Validation: inside accepted line alignments, does DP reproduce the strict 5-gram anchors?
AGREEMENT: dict[str, collections.Counter] = collections.defaultdict(collections.Counter)


def norm_label(label: str) -> str:
    """``Aa1`` -> ``Aa01`` (rongopy); other labels unchanged."""
    m = re.fullmatch(r'([A-Z][a-z])(\d+)', label)
    return f'{m[1]}{int(m[2]):02d}' if m else label


def semiglobal(a: list[int | None], b: list[int | None]) -> tuple[list[tuple[int | None, int | None]], dict]:
    """Semi-global NW over code lists (None = not comparable). Returns index pairs and stats."""
    n, m = len(a), len(b)
    W = m + 1
    H = [0] * ((n + 1) * W)
    T = bytearray((n + 1) * W)  # 1 diag, 2 up (a vs gap), 3 left (gap vs b)
    for i in range(1, n + 1):
        T[i * W] = 2
    for j in range(1, m + 1):
        T[j] = 3
    for i in range(1, n + 1):
        ai = a[i - 1]
        row, prev = i * W, (i - 1) * W
        for j in range(1, m + 1):
            bj = b[j - 1]
            if ai is None or bj is None:
                s = NEUTRAL
            elif ai == bj:
                s = MATCH
            else:
                s = MISMATCH
            d = H[prev + j - 1] + s
            u = H[prev + j] + (0 if j == m else GAP)
            left = H[row + j - 1] + (0 if i == n else GAP)
            if d >= u and d >= left:
                H[row + j], T[row + j] = d, 1
            elif u >= left:
                H[row + j], T[row + j] = u, 2
            else:
                H[row + j], T[row + j] = left, 3
    i, j, pairs = n, m, []
    while i > 0 or j > 0:
        t = T[i * W + j]
        if t == 1:
            pairs.append((i - 1, j - 1)); i -= 1; j -= 1
        elif t == 2:
            pairs.append((i - 1, None)); i -= 1
        else:
            pairs.append((None, j - 1)); j -= 1
    pairs.reverse()
    both = [(x, y) for x, y in pairs if x is not None and y is not None]
    comparable = [(x, y) for x, y in both if a[x] is not None and b[y] is not None]
    matches = sum(1 for x, y in comparable if a[x] == b[y])
    return pairs, {
        'score': H[n * W + m], 'aligned': len(both), 'comparable': len(comparable), 'matches': matches,
        'identity': matches / len(comparable) if comparable else 0.0,
    }


def load_lines(con: sqlite3.Connection, edition: str) -> dict[str, dict[str, list[tuple]]]:
    """item -> label -> [(mark_id, comparable_code, raw, code, status)] in seq order."""
    out: dict[str, dict[str, list[tuple]]] = collections.defaultdict(dict)
    rows = con.execute("""SELECT l.item, l.label, m.id, m.code, m.raw, m.status FROM marks m
        JOIN lines l ON l.id = m.line WHERE l.edition = ? ORDER BY l.item, l.label, m.seq""", (edition,))
    for item, label, mid, code, raw, status in rows:
        comparable = code if status == 'numbered' and code not in (None, 0, 999) else None
        out[item].setdefault(norm_label(label), []).append((mid, comparable, raw, code, status))
    return out


def load_crosswalk() -> dict[tuple[str, str], str]:
    walk = {}
    if CROSSWALK.exists():
        with CROSSWALK.open(newline='') as f:
            for row in csv.DictReader(f):
                ed, label = row['source_line'].split('/', 1)
                walk[(row['ceipp_line'].split('/', 1)[1], ed)] = norm_label(label)
    return walk


def align_edition(con, edition, ceipp, crosswalk, anchors_by_ceipp, anchored_targets):
    target = load_lines(con, edition)
    label_of_mark = {mid: label for item in target.values() for label, ms in item.items() for mid, *_ in ms}
    proposals = []  # (ceipp_label, target_label, item, stats, pairs)
    for item, lines in sorted(ceipp.items()):
        tlines = target.get(item, {})
        if not tlines:
            continue
        for label, cmarks in sorted(lines.items()):
            cands = []
            if (label, edition) in crosswalk:
                cands.append(crosswalk[(label, edition)])
            elif label in tlines:
                cands.append(label)
            votes = collections.Counter(label_of_mark[t] for mid, *_ in cmarks
                                        for t in [anchors_by_ceipp.get((mid, edition))] if t in label_of_mark)
            if votes:
                cands.append(votes.most_common(1)[0][0])
            best = None
            for cand in dict.fromkeys(c for c in cands if c in tlines):
                pairs, stats = semiglobal([x[1] for x in cmarks], [x[1] for x in tlines[cand]])
                if best is None or (stats['identity'], stats['matches']) > (best[1]['identity'], best[1]['matches']):
                    best = (cand, stats, pairs)
            if best:
                proposals.append((label, best[0], item, best[1], best[2]))
    # Reciprocity: one CEIPP line per target line (highest identity, then label order).
    owner = {}
    for p in sorted(proposals, key=lambda p: (-p[3]['identity'], -p[3]['matches'], p[0])):
        owner.setdefault((p[2], p[1]), p[0])
    rows, line_stats = [], []
    for clabel, tlabel, item, stats, pairs in proposals:
        reciprocal = owner[(item, tlabel)] == clabel
        line_stats.append({'edition': edition, 'ceipp_line': clabel, 'target_line': tlabel,
                           'identity': round(stats['identity'], 4), 'comparable': stats['comparable'],
                           'matches': stats['matches'], 'reciprocal': reciprocal})
        if not reciprocal or stats['identity'] < MIN_IDENTITY:
            continue
        cm, tm = ceipp[item][clabel], target[item][tlabel]
        aligned_to = {cm[x][0]: tm[y][0] for x, y in pairs if x is not None and y is not None}
        for c in cm:
            anchored = anchors_by_ceipp.get((c[0], edition))
            if anchored:
                AGREEMENT[edition]['agree' if aligned_to.get(c[0]) == anchored else 'disagree'] += 1
        for x, y in pairs:
            if x is None or y is None:
                continue
            c, t = cm[x], tm[y]
            if c[4] != 'numbered' or c[3] in (None, 0, 999) or t[1] is None:
                continue
            if c[3] == t[3]:
                if (c[0], edition) in anchors_by_ceipp or (t[0], edition) in anchored_targets:
                    continue
                rows.append((c[0], t[0], edition, 'dp_high_conf', round(stats['identity'], 4)))
            else:
                rows.append((c[0], t[0], edition, 'disputed', round(stats['identity'], 4)))
    return rows, line_stats


def install(con: sqlite3.Connection) -> dict:
    anchors = con.execute('SELECT ceipp, target, edition, windows FROM anchors').fetchall()
    anchors_by_ceipp = {(c, e): t for c, t, e, _ in anchors}
    anchored_targets = {(t, e) for c, t, e, _ in anchors}
    ceipp = load_lines(con, 'ceipp')
    crosswalk = load_crosswalk()
    con.executescript("""
    DROP VIEW IF EXISTS discrepancy_queue;
    DROP TABLE IF EXISTS tiered_anchors;
    CREATE TABLE tiered_anchors(
        ceipp TEXT NOT NULL REFERENCES marks,
        target TEXT NOT NULL REFERENCES marks,
        edition TEXT NOT NULL,
        tier TEXT NOT NULL CHECK (tier IN ('exact_5gram','dp_high_conf','disputed')),
        score REAL,
        PRIMARY KEY (ceipp, edition, tier, target)
    );
    CREATE INDEX by_tiered_target ON tiered_anchors(target, edition);
    """)
    con.executemany('INSERT INTO tiered_anchors VALUES (?,?,?,?,?)',
                    [(c, t, e, 'exact_5gram', w) for c, t, e, w in anchors])
    all_lines = []
    for ed in EDITIONS:
        rows, line_stats = align_edition(con, ed, ceipp, crosswalk, anchors_by_ceipp, anchored_targets)
        con.executemany('INSERT INTO tiered_anchors VALUES (?,?,?,?,?)', rows)
        all_lines += line_stats
    con.executescript("""
    CREATE VIEW discrepancy_queue AS
    WITH ceipp_numbered AS (
        SELECT m.id, l.item, m.line, m.seq, m.raw, m.code FROM marks m JOIN lines l ON l.id = m.line
        WHERE l.edition = 'ceipp' AND m.status = 'numbered' AND m.code NOT IN (0, 999)
    ), items AS (
        SELECT 'disputed' AS kind, c.id AS ceipp_id, c.item, c.line, c.seq, c.raw AS ceipp_raw, c.code AS ceipp_code,
               t.edition, t.target AS target_id, tm.raw AS target_raw, tm.code AS target_code, t.score
        FROM tiered_anchors t JOIN ceipp_numbered c ON c.id = t.ceipp JOIN marks tm ON tm.id = t.target
        WHERE t.tier = 'disputed'
        UNION ALL
        SELECT 'unmatched', c.id, c.item, c.line, c.seq, c.raw, c.code, NULL, NULL, NULL, NULL, NULL
        FROM ceipp_numbered c
        WHERE NOT EXISTS (SELECT 1 FROM tiered_anchors t WHERE t.ceipp = c.id
                          AND t.edition IN ('barthel','fischer') AND t.tier IN ('exact_5gram','dp_high_conf'))
    )
    SELECT i.*,
        (SELECT group_concat(raw, ' ') FROM (SELECT raw FROM marks p WHERE p.line = i.line
             AND p.seq BETWEEN i.seq - 3 AND i.seq - 1 ORDER BY p.seq)) AS context_before,
        (SELECT group_concat(raw, ' ') FROM (SELECT raw FROM marks p WHERE p.line = i.line
             AND p.seq BETWEEN i.seq + 1 AND i.seq + 3 ORDER BY p.seq)) AS context_after
    FROM items i;
    """)
    con.commit()
    return metrics(con, all_lines)


def metrics(con: sqlite3.Connection, line_stats: list[dict]) -> dict:
    q = lambda sql, *a: con.execute(sql, a).fetchall()
    numbered = "SELECT m.id FROM marks m JOIN lines l ON l.id=m.line WHERE l.edition='ceipp' AND m.status='numbered' AND m.code NOT IN (0,999)"
    unflagged = {r[0] for r in q(numbered)}
    exact_vec = {r[0] for r in q("SELECT ceipp FROM anchors WHERE edition IN ('barthel','fischer')")}
    baseline = unflagged - exact_vec
    tier_sets = collections.defaultdict(set)
    for c, e, tier in q('SELECT ceipp, edition, tier FROM tiered_anchors'):
        tier_sets[(e, tier)].add(c)
    gained = {e: len(baseline & tier_sets[(e, 'dp_high_conf')]) for e in VECTOR_EDITIONS}
    gained_any = baseline & (tier_sets[('barthel', 'dp_high_conf')] | tier_sets[('fischer', 'dp_high_conf')])
    disputed_vec = baseline & (tier_sets[('barthel', 'disputed')] | tier_sets[('fischer', 'disputed')])
    remaining = baseline - gained_any
    dis_pairs = collections.Counter()
    for cc, tc, e in q("""SELECT c.code, t.code, a.edition FROM tiered_anchors a JOIN marks c ON c.id=a.ceipp
                          JOIN marks t ON t.id=a.target WHERE a.tier='disputed'"""):
        dis_pairs[(min(cc, tc), max(cc, tc))] += 1
    dis_by_ed = collections.Counter(e for (e,) in q("SELECT edition FROM tiered_anchors WHERE tier='disputed'"))
    hi = [s for s in line_stats if s['reciprocal'] and s['identity'] >= MIN_IDENTITY]
    by_item = collections.Counter(c.split('/')[1][0] for c in remaining)
    return {
        'min_identity': MIN_IDENTITY,
        'validation_exact_anchor_agreement': {e: dict(AGREEMENT[e]) for e in EDITIONS},
        'scoring': {'match': MATCH, 'mismatch': MISMATCH, 'non_numbered': NEUTRAL, 'gap': GAP, 'end_gaps': 'free'},
        'ceipp_unflagged_numbered': len(unflagged),
        'baseline_without_vector_anchor': len(baseline),
        'tier_rows': {f'{e}/{t}': len(s) for (e, t), s in sorted(tier_sets.items())},
        'dp_high_conf_gain_on_baseline': gained,
        'dp_high_conf_gain_on_baseline_either_vector': len(gained_any),
        'baseline_still_without_vector_witness': len(remaining),
        'baseline_still_without_vector_witness_disputed': len(remaining & disputed_vec),
        'baseline_still_without_vector_witness_by_object': dict(sorted(by_item.items())),
        'line_pairs': {e: {'paired': sum(1 for s in line_stats if s['edition'] == e),
                           'reciprocal_high_identity': sum(1 for s in hi if s['edition'] == e)} for e in EDITIONS},
        'disputed_rows_by_edition': dict(sorted(dis_by_ed.items())),
        'top_disagreements': [{'codes': list(k), 'count': n} for k, n in dis_pairs.most_common(25)],
        'low_identity_lines': sorted(
            ({k: s[k] for k in ('edition', 'ceipp_line', 'target_line', 'identity', 'comparable')}
             for s in line_stats if s['identity'] < MIN_IDENTITY and s['comparable'] >= 10),
            key=lambda s: (s['edition'], s['ceipp_line']))[:60],
    }


def main(argv: list[str] | None = None) -> None:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument('--db', type=Path, default=DEFAULT_DB)
    p.add_argument('--no-report', action='store_true', help='Do not rewrite alignment_metrics.json')
    args = p.parse_args(argv)
    con = sqlite3.connect(args.db)
    try:
        before = con.execute('SELECT count(*), total(windows) FROM anchors').fetchone()
        m = install(con)
        assert con.execute('SELECT count(*), total(windows) FROM anchors').fetchone() == before
    finally:
        con.close()
    if not args.no_report:
        REPORT_JSON.write_text(json.dumps(m, indent=1) + '\n')
    for k in ('validation_exact_anchor_agreement', 'ceipp_unflagged_numbered', 'baseline_without_vector_anchor', 'dp_high_conf_gain_on_baseline',
              'dp_high_conf_gain_on_baseline_either_vector', 'baseline_still_without_vector_witness',
              'baseline_still_without_vector_witness_disputed', 'tier_rows', 'line_pairs', 'disputed_rows_by_edition'):
        print(f'{k}: {m[k]}')
    print('top disagreements:', ', '.join(f"{a}/{b}x{d['count']}" for d in m['top_disagreements'][:12] for a, b in [d['codes']]))


if __name__ == '__main__':
    main()
