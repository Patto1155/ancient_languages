"""Offline catalogue and uncertainty regressions, without third-party downloads."""
import json
import sqlite3
from pathlib import Path
from tempfile import TemporaryDirectory

import sys

import align_editions
import catalogue
import enrich
from status import classify

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'taxonomy'))
import build_graphemes  # noqa: E402


def check():
    uncertain = {'modifiers': ['inverted', 'uncertain']}
    for raw in ('600', '059'):
        assert classify('rrtop/Ma02', raw, int(raw), uncertain) == 'flagged'
    assert classify('rrtop/Ma02', '000', 0, uncertain) == 'unknown'
    assert classify('rrtop/Ma02', '700', 700, {'modifiers': []}) == 'numbered'
    assert classify('ceipp/Ma02', '522?', 522, None) == 'flagged'
    assert classify('ceipp/Ia01', '999', 999, None) == 'divider'

    records = json.loads((catalogue.ROOT / 'candidates.json').read_text())
    ids = sorted(row['id'] for row in records)
    with sqlite3.connect(':memory:') as db, TemporaryDirectory() as folder:
        db.execute('PRAGMA foreign_keys=ON')
        catalogue.install(db)
        assert db.execute('PRAGMA integrity_check').fetchone() == ('ok',)
        assert not db.execute('PRAGMA foreign_key_check').fetchall()
        actual = db.execute("SELECT id FROM object_catalogue WHERE scope='Supplement' ORDER BY id")
        assert [row[0] for row in actual] == ids
        output = Path(folder) / 'Catalogue.html'
        catalogue.render(db, output)
        html = output.read_text()
        assert html.count('<tr data-scope="A–Z">') == 26
        assert html.count('<tr data-scope="Supplement">') == len(ids)

    # Verify enrichment tables and views work offline on a minimal in-memory schema.
    with sqlite3.connect(':memory:') as db:
        db.executescript("""
            CREATE TABLE lines(id TEXT PRIMARY KEY, source TEXT, edition TEXT, item TEXT, label TEXT, original TEXT);
            CREATE TABLE marks(id TEXT PRIMARY KEY, line TEXT, seq INTEGER, unit INTEGER, part INTEGER,
                raw TEXT, code INTEGER, joiner TEXT, status TEXT, drawing TEXT, metadata TEXT);
            CREATE TABLE anchors(ceipp TEXT, target TEXT, edition TEXT, windows INTEGER);
            INSERT INTO lines VALUES ('rrtop/Aa01','rrtop','rrtop','A','Aa01',NULL);
            INSERT INTO marks VALUES ('rrtop/Aa01/0001','rrtop/Aa01',1,1,1,'430',430,'','numbered',NULL,NULL);
            INSERT INTO marks VALUES ('rrtop/Aa01/0002','rrtop/Aa01',2,2,1,'076',76,'','numbered',NULL,NULL);
            INSERT INTO marks VALUES ('rrtop/Aa01/0003','rrtop/Aa01',3,2,2,'021',21,'.','numbered',NULL,NULL);
        """)
        sample_api = {
            'glyphs': [{'code': '001', 'meaning': {'en': 'Standing human figure', 'status': 'proposed'}, 'renderings_count': 2, 'occurrences_count': 10}],
            'renderings': [{'code': '001a', 'glyph': '001', 'occurrences_count': 5}],
            'ligatures': [{'code': '001.076', 'glyphs': ['001', '076'], 'occurrences_count': 3}],
        }
        enrich.install(db, sample_api)
        assert db.execute('SELECT meaning_en FROM glyph_catalog WHERE base_code=1').fetchone()[0] == 'Standing human figure'
        assert db.execute('SELECT parts FROM ligature_catalog WHERE code="001.076"').fetchone()[0] == 2
        # Shifted edge for seq=2 looks at seq=3 (part=2 -> shifted_joined_prev=1)
        assert db.execute('SELECT raw_joined_prev, shifted_joined_prev FROM rrtop_shifted_edges WHERE seq=2').fetchone() == (0, 1)
        # The tracked grapheme map loads additively; raw marks are untouched.
        assert db.execute("SELECT count(*) FROM grapheme_map WHERE tier='published_horley'").fetchone()[0] > 600
        assert db.execute('SELECT code FROM marks ORDER BY seq').fetchall() == [(430,), (76,), (21,)]

    check_grapheme_map()
    check_tiered_anchors()


def check_grapheme_map():
    src = "horley_encoding = {'1': '1', '11': '1', '12': '21 11', '13': '21 ?', '21': '21', '1v': '1v'}\n"
    enc = build_graphemes.parse_horley(src)
    rules, suffix = build_graphemes.tier1_rules(enc)
    assert suffix == ['1v']
    assert {c: r['op'] for c, r in rules.items()} == {1: 'identity', 11: 'merge', 12: 'split', 13: 'unresolved', 21: 'identity'}
    lines = [[1, 11, 12, 13, 99]]
    assert build_graphemes.apply_lines(lines, rules) == [['h1', 'h1', 'h21', 'h11', 'b13', 'b99']]
    assert build_graphemes.apply_lines(lines, rules, splits=False) == [['h1', 'h1', 'b12', 'b13', 'b99']]
    freq = __import__('collections').Counter({'h1': 5, 'h21': 2, 'b99': 1})
    subs = [{'code_a': 1, 'code_b': 21, 'count': 2, 'object_pairs': ['A-B', 'C-D']},
            {'code_a': 21, 'code_b': 99, 'count': 3, 'object_pairs': ['H-P', 'P-Q']},
            {'code_a': 1, 'code_b': 99, 'count': 1, 'object_pairs': ['A-B']}]
    r2 = build_graphemes.tier2_rules(subs, rules, freq)
    assert [(r['code_a'], r['code_b'], r['hpq_only'], r['status']) for r in r2] == [(1, 21, False, 'applied'), (21, 99, True, 'applied')]
    assert build_graphemes.canonicalise(r2, freq, include_hpq=False) == {'h21': 'h1'}
    assert build_graphemes.canonicalise(r2, freq, include_hpq=True) == {'h21': 'h1', 'b99': 'h1'}
    # Tracked map: raw inventory preserved and Tier 1 reduces it.
    doc = json.loads(build_graphemes.OUT.read_text())
    summ = doc['summary']
    assert summ['ceipp_raw'] == {'tokens': 13662, 'types': 629, 'top52_coverage': 0.6543}
    assert summ['ceipp_tier1']['types'] < summ['ceipp_tier1_merge_only']['types'] < 629
    with sqlite3.connect(':memory:') as db:
        n = enrich.install_grapheme_map(db, {'version': 't', 'tier1': [r for r in rules.values()],
                                             'tier2': r2, 'tier2_canonical': {'h21': 'h1'}})
        assert n == len(rules) + 2 * len(r2)
        assert db.execute('SELECT canonical FROM grapheme_map WHERE code=12 AND tier="published_horley"').fetchone() == ('h1 h11',)


def check_tiered_anchors():
    pairs, stats = align_editions.semiglobal([1, 2, 3, 4], [9, 1, 2, 5, 4])
    assert stats['comparable'] == 4 and stats['matches'] == 3 and stats['identity'] == 0.75
    assert (2, 3) in pairs and (None, 0) in pairs
    assert align_editions.norm_label('Aa1') == 'Aa01' and align_editions.norm_label('Ia11') == 'Ia11'
    with sqlite3.connect(':memory:') as db:
        db.executescript('''
            CREATE TABLE lines(id TEXT PRIMARY KEY, source TEXT, edition TEXT, item TEXT, label TEXT, original TEXT);
            CREATE TABLE marks(id TEXT PRIMARY KEY, line TEXT, seq INTEGER, unit INTEGER, part INTEGER,
                raw TEXT, code INTEGER, joiner TEXT, status TEXT, drawing TEXT, metadata TEXT);
            CREATE TABLE anchors(ceipp TEXT, target TEXT UNIQUE, edition TEXT, windows INTEGER, PRIMARY KEY(ceipp,edition));
            INSERT INTO lines VALUES ('ceipp/Xa01','c','ceipp','X','Xa01',NULL), ('barthel/Xa01','b','barthel','X','Xa01',NULL);
        ''')
        ceipp = [1, 2, 3, 4, 5, 6, 7, 8]
        barthel = [1, 2, 3, 40, 5, 6, 7, 8]
        for ed, codes in (('ceipp', ceipp), ('barthel', barthel)):
            db.executemany('INSERT INTO marks VALUES (?,?,?,?,1,?,?,"","numbered",NULL,NULL)',
                           [(f'{ed}/Xa01/{i:04}', f'{ed}/Xa01', i, i, f'{c:03}', c) for i, c in enumerate(codes, 1)])
        db.execute("INSERT INTO anchors VALUES ('ceipp/Xa01/0001','barthel/Xa01/0001','barthel',1)")
        m = align_editions.install(db)
        tiers = dict(((c, t), tier) for c, t, tier in db.execute('SELECT ceipp, target, tier FROM tiered_anchors'))
        assert tiers[('ceipp/Xa01/0001', 'barthel/Xa01/0001')] == 'exact_5gram'
        assert tiers[('ceipp/Xa01/0004', 'barthel/Xa01/0004')] == 'disputed'
        assert sum(t == 'dp_high_conf' for t in tiers.values()) == 6
        assert m['baseline_without_vector_anchor'] == 7 and m['baseline_still_without_vector_witness'] == 1
        queue = db.execute('SELECT kind, ceipp_id, context_before FROM discrepancy_queue ORDER BY kind').fetchall()
        assert queue == [('disputed', 'ceipp/Xa01/0004', '001 002 003'), ('unmatched', 'ceipp/Xa01/0004', '001 002 003')]
        assert db.execute('SELECT count(*) FROM anchors').fetchone()[0] == 1


if __name__ == '__main__':
    check()
    print('registry checks passed')
