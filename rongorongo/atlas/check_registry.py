"""Offline catalogue and uncertainty regressions, without third-party downloads."""
import json
import sqlite3
from pathlib import Path
from tempfile import TemporaryDirectory

import catalogue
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


if __name__ == '__main__':
    check()
