"""Offline catalogue and uncertainty regressions, without third-party downloads."""
import json
import sqlite3
from pathlib import Path
from tempfile import TemporaryDirectory

import catalogue
import enrich
from status import classify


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


if __name__ == '__main__':
    check()
