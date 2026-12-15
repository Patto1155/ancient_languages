"""Compare source occurrences with a read-only atlas, independently of build.py."""
from collections import Counter
from pathlib import Path
import json
import re
import sqlite3
import string
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent
LOCAL = ROOT / 'local'


def read_json(path):
    def unique(pairs):
        obj = dict(pairs)
        if len(obj) != len(pairs):
            raise ValueError(f'duplicate object key in {path}')
        return obj
    return json.loads(path.read_bytes(), object_pairs_hook=unique)


def transcripts(edition, counts, notes):
    if edition == 'ceipp':
        pages = {}
        for item in string.ascii_uppercase:
            file = ('mamari' if item == 'C' else item.lower()) + '.html'
            html = (LOCAL / file).read_text('latin1')
            blocks = re.findall(r'<LI>(.*?)</LI>', html, re.I | re.S)
            assert blocks and len(blocks) == html.count('<LI>') == html.count('</LI>')
            pages[item] = {}
            for block in blocks:
                text = re.sub(r'<[^>]*>|\s', '', block)
                assert re.fullmatch(item + r'[abrv]\d\d[^*]+\*', text)
                assert text[:4] not in pages[item]
                pages[item][text[:4]] = text[4:]
    else:
        pages = read_json(ROOT.parent / 'snapshot/ga_lstm/tablets/tablets.json')
    for item, lines in pages.items():
        for name, text in lines.items():
            text = "".join(text.split())
            if not text.endswith('*'):
                notes.append(f'{name} missing terminator')
            # Protect internal range hyphens before separating units.
            body = re.sub(r'\((\d+)-(\d+)\)', r'(\1~\2)', text.rstrip('*'))
            rows = []
            for pos, unit in enumerate(body.split('-'), 1):
                if not unit:
                    counts['empty_slots'] += 1
                    notes.append(f'{name} empty slot {pos}')
                sep = '-' if pos > 1 else ''
                for part, match in enumerate(re.finditer(r"([^.:;']*)([.:;']|$)", unit), 1):
                    if match.start() == len(unit) and unit:
                        break
                    raw = match[1].replace('~', '-')
                    if raw.startswith('('):
                        counts['ranges'] += 1
                    if re.search(r'[a-zA-Z!?]\d', raw):
                        notes.append(f'{name} slot {pos} ambiguous {raw}')
                    rows.append((pos, part, raw, sep, None, None))
                    sep = match[2]
            yield item, name, rows


def api(counts):
    for page in read_json(LOCAL / 'corpus.json')['tablets']:
        for line in page['lines']:
            item = line['tablet']
            assert item == page['code']
            name = f"{item}{line['side']}{int(line['line']):02}"
            rows = []
            for occ in line['occurrences']:
                parts = occ['ligature_glyphs']
                if not parts:
                    parts = [occ['rendering'] or occ['glyph']]
                else:
                    counts['ligatures'] += 1
                for i, raw in enumerate(parts, 1):
                    rows.append((occ['position'], i, raw or '_', '.' if i > 1 else '', None, occ))
            yield item, name, rows


def drawings(edition, counts, notes):
    for file in sorted(LOCAL.glob(f'*_svg_codes_{edition[0]}.html')):
        counts['files'] += 1
        root = ET.parse(file)
        declared = [int(p.text.split()[-1]) for p in root.findall('.//{*}p')
                    if (p.text or '').startswith('Glyphs:')]
        for svg, size in zip(root.findall('.//{*}svg'), declared, strict=True):
            rows = []
            prev_x = None
            previous = name = None
            for node in svg:
                kind = node.tag.split('}')[-1]
                if kind == 'line':
                    continue
                if kind == 'path':
                    path = node
                elif kind == 'text':
                    assert previous == 'path', (file, previous, path.get('id'), node.text)
                    key = path.attrib['id']
                    tag, pos, suffix = key.removeprefix('glyph').split('-')
                    assert tag[0] == file.name[0] and suffix == edition[0]
                    if rows:
                        assert tag == name
                    name = tag
                    x = float(node.get('x'))
                    if prev_x is not None and x <= prev_x:
                        counts['nonincreasing_x'] += 1
                    prev_x = x
                    meta = dict(native=key, x=node.get('x'), y=node.get('y'))
                    rows.append((int(pos), 1, ''.join(node.itertext()).strip(), '', path.attrib['d'], meta))
                previous = kind
            if len(rows) != size:
                notes.append(f'{file.name[0]} {name} declared {size}, actual {len(rows)}')
            assert len(rows) == len(svg.findall('.//{*}path')) == len(svg.findall('.//{*}text'))
            if rows:
                yield file.name[0], name, rows
            else:
                counts['empty_svg_sections'] += 1


def audit(db, edition):
    counts = Counter()
    notes = []
    if edition in ('ceipp', 'rongopy'):
        source = transcripts(edition, counts, notes)
    elif edition == 'rrtop':
        source = api(counts)
    else:
        source = drawings(edition, counts, notes)
    remaining = set(db.execute('SELECT item,label FROM lines WHERE edition=?', (edition,)))
    for item, name, rows in source:
        remaining.remove((item, name))
        ids = [r[0] for r in rows if r[1] == 1]
        assert ids == sorted(set(ids)), name
        if not ids:
            counts["empty_lines"] += 1
        skipped = max(ids, default=0) - len(ids)
        if skipped:
            counts['lines_with_skipped_ids'] += 1
            counts['skipped_ids_through_last'] += skipped
        counts.update(lines=1, units=len(ids), components=len(rows))
        key = edition + '/' + name
        stored = db.execute('SELECT seq,unit,part,raw,joiner,drawing,metadata FROM marks '
                            'WHERE line=? ORDER BY seq', (key,))
        for seq, (row, saved) in enumerate(zip(rows, stored, strict=True), 1):
            meta = json.loads(saved[-1]) if saved[-1] else None
            if edition == 'rrtop' and 'uncertain' in meta['modifiers']:
                state = db.execute('SELECT status FROM marks WHERE line=? AND seq=?',
                                   (key, seq)).fetchone()[0]
                assert state in ('flagged', 'unknown'), (key, seq, state)
            if (seq, *row) != (*saved[:-1], meta):
                raise ValueError(f'mismatch at {key} seq {seq}')
    assert not remaining, remaining
    if counts['empty_slots']:
        counts['nonempty_units'] = counts['units'] - counts['empty_slots']
        counts['nonempty_components'] = counts['components'] - counts['empty_slots']
    return dict(**counts, notes=notes)


if __name__ == '__main__':
    db = sqlite3.connect((LOCAL / 'atlas.sqlite').as_uri() + '?mode=ro', uri=True)
    assert not db.execute('PRAGMA foreign_key_check').fetchall()
    assert not db.execute('SELECT 1 FROM anchors a JOIN marks m ON m.id=a.target '
                          "WHERE m.status != 'numbered' LIMIT 1").fetchone()
    report = {ed: audit(db, ed) for ed in ('ceipp', 'rongopy', 'rrtop', 'barthel', 'fischer')}
    assert sum(d['components'] for d in report.values()) == db.execute('SELECT count(*) FROM marks').fetchone()[0]
    report['sqlite_comparison'] = 'All ordered slots, raw components, joins, drawings and metadata match. No duplicate unit IDs.'
    output = json.dumps(report, indent=2) + '\n'
    (ROOT / 'audit_counts.json').write_text(output)
    print(output, end='')
