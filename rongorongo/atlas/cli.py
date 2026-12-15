"""Zero-dependency CLI for querying the local Rongorongo SQLite atlas.

Examples:
    python3 rongorongo/atlas/cli.py stats
    python3 rongorongo/atlas/cli.py families
    python3 rongorongo/atlas/cli.py concordance 76 --limit 15
    python3 rongorongo/atlas/cli.py editions ceipp/Ia01/0139
    python3 rongorongo/atlas/cli.py taxonomy 600
    python3 rongorongo/atlas/cli.py line ceipp/Ca08
"""
from __future__ import annotations

import argparse
import json
import sqlite3
import sys
from pathlib import Path

DEFAULT_DB = Path(__file__).resolve().parent / 'local' / 'atlas.sqlite'


def connect(db_path: Path) -> sqlite3.Connection:
    if not db_path.exists():
        raise SystemExit(f'Atlas database not found at {db_path}. Run build.py first.')
    con = sqlite3.connect(f'file:{db_path}?mode=ro', uri=True)
    con.row_factory = sqlite3.Row
    return con


def cmd_stats(con: sqlite3.Connection, args: argparse.Namespace) -> None:
    print('=== Editions ===')
    for r in con.execute("""
        SELECT l.edition, COUNT(DISTINCT l.id) AS lines, COUNT(m.id) AS marks,
               SUM(m.status='numbered') AS numbered, SUM(m.status='flagged') AS flagged,
               SUM(m.status='unknown') AS unknown, SUM(m.drawing IS NOT NULL) AS drawings
        FROM lines l JOIN marks m ON m.line = l.id
        GROUP BY l.edition ORDER BY l.edition
    """):
        print(f"  {r['edition']:<10} lines={r['lines']:<4} marks={r['marks']:<6} "
              f"numbered={r['numbered']:<6} flagged={r['flagged']:<4} unknown={r['unknown']:<4} drawings={r['drawings']}")
    print('\n=== Enriched Tables ===')
    for tbl in ('glyph_catalog', 'rendering_catalog', 'ligature_catalog', 'parallel_families', 'parallel_edges'):
        try:
            n = con.execute(f'SELECT COUNT(*) FROM {tbl}').fetchone()[0]
            print(f'  {tbl:<20} {n} rows')
        except sqlite3.OperationalError:
            print(f'  {tbl:<20} (not installed — rebuild atlas)')


def cmd_families(con: sqlite3.Connection, args: argparse.Namespace) -> None:
    rows = con.execute("""
        SELECT family_id, family_label, cluster_size, split_role,
               GROUP_CONCAT(item, ',') AS items, SUM(shared_4grams) AS total_links
        FROM parallel_families
        GROUP BY family_id, family_label, cluster_size, split_role
        ORDER BY family_id
    """).fetchall()
    if args.json:
        print(json.dumps([dict(r) for r in rows], indent=2))
        return
    for r in rows:
        print(f"{r['family_label']:<14} size={r['cluster_size']:<3} role={r['split_role']:<24} items={r['items']}")
    if args.edges:
        print('\nTop cross-object edges (shared CEIPP 4-grams):')
        for e in con.execute('SELECT item_a, item_b, shared_4grams FROM parallel_edges ORDER BY shared_4grams DESC LIMIT 20'):
            print(f"  {e['item_a']}-{e['item_b']}: {e['shared_4grams']}")


def cmd_concordance(con: sqlite3.Connection, args: argparse.Namespace) -> None:
    window = args.window
    rows = con.execute("""
        SELECT m.id, m.line, l.item, m.seq, m.raw, m.code, m.joiner, m.status
        FROM marks m JOIN lines l ON m.line = l.id
        WHERE l.edition = ? AND m.code = ? AND m.status = 'numbered'
        ORDER BY m.line, m.seq
        LIMIT ?
    """, (args.edition, args.code, args.limit)).fetchall()
    if not rows:
        print(f'No numbered occurrences of {args.code} in edition {args.edition}.')
        return
    for r in rows:
        ctx = con.execute("""
            SELECT seq, raw, joiner FROM marks
            WHERE line = ? AND seq BETWEEN ? AND ?
            ORDER BY seq
        """, (r['line'], r['seq'] - window, r['seq'] + window)).fetchall()
        left = ' '.join(f"{c['joiner']}{c['raw']}" for c in ctx if c['seq'] < r['seq'])
        mid = f"[{r['joiner']}{r['raw']}]"
        right = ' '.join(f"{c['joiner']}{c['raw']}" for c in ctx if c['seq'] > r['seq'])
        print(f"{r['id']:<22} {left:>28}  {mid:<10}  {right}")


def cmd_editions(con: sqlite3.Connection, args: argparse.Namespace) -> None:
    row = con.execute('SELECT * FROM edition_consensus WHERE ceipp_id = ?', (args.ceipp_id,)).fetchone()
    if not row:
        raise SystemExit(f'CEIPP id not found: {args.ceipp_id}')
    if args.json:
        print(json.dumps(dict(row), indent=2))
        return
    for k in row.keys():
        print(f'  {k:<20} {row[k]}')
    anchors = con.execute('SELECT edition, target, windows FROM anchors WHERE ceipp = ? ORDER BY edition', (args.ceipp_id,)).fetchall()
    if anchors:
        print('  anchors:')
        for a in anchors:
            print(f"    {a['edition']:<10} -> {a['target']} (windows={a['windows']})")


def cmd_taxonomy(con: sqlite3.Connection, args: argparse.Namespace) -> None:
    rows = con.execute(
        'SELECT * FROM glyph_catalog WHERE base_code = ? OR code = ? ORDER BY code',
        (args.code, str(args.code).zfill(3)),
    ).fetchall()
    if not rows:
        print(f'No glyph_catalog entries for {args.code}.')
        return
    for r in rows:
        print(f"code={r['code']} occ={r['occurrences_count']} renderings={r['renderings_count']}")
        if r['meaning_en']:
            print(f"  meaning ({r['meaning_status']}): {r['meaning_en']}")
            print(f"  source: {r['source_en']}")
    rends = con.execute('SELECT code, occurrences_count FROM rendering_catalog WHERE glyph = ? ORDER BY code', (rows[0]['code'],)).fetchall()
    if rends:
        print('  renderings:', ', '.join(f"{x['code']}({x['occurrences_count']})" for x in rends[:20]))


def cmd_line(con: sqlite3.Connection, args: argparse.Namespace) -> None:
    rows = con.execute('SELECT seq, unit, part, joiner, raw, code, status FROM marks WHERE line = ? ORDER BY seq', (args.line_id,)).fetchall()
    if not rows:
        raise SystemExit(f'Line not found: {args.line_id}')
    tokens = [f"{r['joiner']}{r['raw']}" for r in rows]
    print(f'{args.line_id} ({len(rows)} slots):')
    print(''.join(tokens))


def main(argv: list[str] | None = None) -> None:
    p = argparse.ArgumentParser(description='Query the Rongorongo SQLite atlas.')
    p.add_argument('--db', type=Path, default=DEFAULT_DB, help='Path to atlas.sqlite')
    sub = p.add_subparsers(dest='cmd', required=True)

    sub.add_parser('stats', help='Show edition and enriched table counts')

    pf = sub.add_parser('families', help='Show cross-object parallel families and holdout splits')
    pf.add_argument('--edges', action='store_true', help='Also print top pairwise shared 4-gram edges')
    pf.add_argument('--json', action='store_true')

    pc = sub.add_parser('concordance', help='Show KWIC concordance for a numeric sign code')
    pc.add_argument('code', type=int)
    pc.add_argument('--edition', default='ceipp')
    pc.add_argument('--window', type=int, default=3)
    pc.add_argument('--limit', type=int, default=20)

    pe = sub.add_parser('editions', help='Show cross-edition consensus for a CEIPP mark ID')
    pe.add_argument('ceipp_id')
    pe.add_argument('--json', action='store_true')

    pt = sub.add_parser('taxonomy', help='Show glyph catalog, pictographic gloss, and renderings')
    pt.add_argument('code', type=int)

    pl = sub.add_parser('line', help='Print reconstructed line text from marks')
    pl.add_argument('line_id')

    args = p.parse_args(argv)
    con = connect(args.db)
    try:
        {
            'stats': cmd_stats,
            'families': cmd_families,
            'concordance': cmd_concordance,
            'editions': cmd_editions,
            'taxonomy': cmd_taxonomy,
            'line': cmd_line,
        }[args.cmd](con, args)
    finally:
        con.close()


if __name__ == '__main__':
    main()
