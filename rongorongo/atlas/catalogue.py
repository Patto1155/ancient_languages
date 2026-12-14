"""Import the object registry and render its portable catalogue table."""
import csv
import json
import sqlite3
from html import escape
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent


def public_url(url):
    parsed = urlsplit(url)
    if parsed.scheme != 'https' or not parsed.hostname or parsed.username:
        raise ValueError(f'Expected a public HTTPS URL: {url}')
    return url


def install(db):
    records = json.loads((ROOT / 'objects.json').read_text())
    candidates = json.loads((ROOT / 'candidates.json').read_text())
    db.executescript('''
        DROP TABLE IF EXISTS object_evidence;
        DROP TABLE IF EXISTS object_catalogue;
        CREATE TABLE object_catalogue (
            id TEXT PRIMARY KEY, name TEXT NOT NULL, scope TEXT NOT NULL,
            catalogue_label TEXT, accession TEXT, holding TEXT, material TEXT,
            dimensions_mm TEXT, condition TEXT, collection TEXT, dating TEXT, note TEXT
        );
        CREATE TABLE object_evidence (
            object_id TEXT NOT NULL REFERENCES object_catalogue(id),
            role TEXT NOT NULL, label TEXT NOT NULL, source_url TEXT NOT NULL,
            image_url TEXT, note TEXT
        );
    ''')
    candidate_ids = {candidate['id'] for candidate in candidates}
    entries = [(code, item, {}) for code, item in records.items() if code not in candidate_ids]
    entries += [(candidate['id'], records.get(candidate['id'], {}), candidate) for candidate in candidates]
    for code, item, candidate in entries:
        source = candidate.get('url') or item['source']
        label = item.get('label') if candidate else code
        fields = ('accession', 'holding', 'material', 'dimensions_mm', 'condition', 'collection', 'dating')
        db.execute('INSERT INTO object_catalogue VALUES (?,?,?,?,?,?,?,?,?,?,?,?)', (
            code, candidate.get('name') or item['name'], 'Supplement' if candidate else 'A–Z',
            label, *(item.get(field) for field in fields), candidate.get('note') or item.get('note'),
        ))
        evidence = [('description', candidate.get('reference', 'CEIPP catalogue'), source, None, None)]
        if media := item.get('media'):
            evidence.append(('media', media['kind'], media.get('source', source), media.get('image'), media.get('locator')))
        for field in ('collection', 'dating'):
            if item.get(field):
                evidence.append((field, field.capitalize() + ' source', item.get(field + '_source', source), None, None))
        for witness in item.get('witnesses', []):
            evidence.append(('witness', witness['label'], witness['source'], None, witness['status']))
        for role, description, url, image, note in evidence:
            db.execute('INSERT INTO object_evidence VALUES (?,?,?,?,?,?)', (
                code, role, description, public_url(url), public_url(image) if image else None, note,
            ))


def link(url, label):
    return f'<a href="{escape(url)}" target="_blank" rel="noopener noreferrer">{escape(label)}</a>'


def render(db, output):
    with (ROOT / 'coverage.csv').open(newline='') as source:
        coverage = list(csv.DictReader(source))
    candidates = {item['id']: item for item in json.loads((ROOT / 'candidates.json').read_text())}
    rows = []
    for code, name, scope, label, accession, holder, material, size, condition, collection, dating, note in db.execute(
        'SELECT * FROM object_catalogue ORDER BY scope, rowid'
    ):
        evidence = db.execute('SELECT role,label,source_url,image_url,note FROM object_evidence WHERE object_id=?', (code,)).fetchall()
        visual = ''
        sources = []
        for role, title, url, image, locator in evidence:
            entry = link(url, title) + (' · ' + escape(locator) if locator else '')
            if role == 'media':
                thumb = (f'<a href="{escape(url)}" target="_blank" rel="noopener noreferrer">'
                         f'<img src="{escape(image)}" alt="{escape(title)} of {escape(name)}" loading="lazy" '
                         'referrerpolicy="no-referrer"></a>') if image else ''
                visual += thumb + entry + ('' if image else '<small>Thumbnail unavailable</small>')
            else:
                sources.append(entry)
        counts = [f'{row["edition"]} · {row["lines"]} lines · {row["entries"]} entries'
                  for row in coverage if row['object'] == code and int(row['entries'])]
        if code in candidates:
            groups = candidates[code]['groups']
            counts = ['Tentative signs: ' + ' – '.join('·'.join(group) for group in groups)] if groups else []
        facts = lambda values: '<br>'.join(escape(value) for value in values if value) or '—'
        cells = [visual or 'No matched image recorded', facts((name, label, scope, accession)),
                 facts((holder,)), facts((material, size + ' mm' if size else None, condition)),
                 facts((collection, dating)), facts(counts), facts((note,)), '<br>'.join(sources)]
        rows.append(f'<tr data-scope="{escape(scope)}">' + ''.join(f'<td>{cell}</td>' for cell in cells) + '</tr>')
    template = (ROOT / 'catalogue.html').read_text()
    output.write_text(template.replace('<!--OBJECTS-->', '\n'.join(rows)))


if __name__ == '__main__':
    local = ROOT / 'local'
    local.mkdir(exist_ok=True)
    with sqlite3.connect(':memory:') as db:
        db.execute('PRAGMA foreign_keys=ON')
        install(db)
        render(db, local / 'Catalogue.html')
