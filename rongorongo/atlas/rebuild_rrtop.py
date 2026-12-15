"""Fallback for fetch.py when https://rongorongo.top/api/v1/corpus is unreachable.

Rebuilds local/corpus.json from the public PostgreSQL dump in lxgf/rongorongo (the code behind
rongorongo.top), reproducing CorpusApiController::corpus and its API resources. The result is
accepted only through fetch.py's existing check: its stable hash (all fields except
``generated_at``) must equal api-content.sha256. Verified 2026-12-15 against commit
1e87ab9102b665ff72049b9e0a0da25cc48b5c7f.

Usage:
    python3 rongorongo/atlas/rebuild_rrtop.py [--repo PATH_TO_LXGF_CLONE]
    python3 rongorongo/atlas/fetch.py
Without --repo it makes a shallow, blob-less clone at the pinned commit in a temp directory.
The dump is read as text; no third-party code is executed.
"""
import argparse, collections, hashlib, json, os, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
COMMIT = '1e87ab9102b665ff72049b9e0a0da25cc48b5c7f'
DUMP_SHA256 = '3bb04e6c5fba48b32df05604f4df70016518dc5c697f9f45b63035c9190e6bd8'
REPO_URL = 'https://github.com/lxgf/rongorongo'
HOST = 'https://rongorongo.top'


def checkout(dest):
    run = lambda *a: subprocess.run(['git', *a], cwd=dest, check=True, stdout=subprocess.DEVNULL)
    run('init', '-q'); run('remote', 'add', 'origin', REPO_URL)
    run('fetch', '-q', '--depth', '1', '--filter=blob:none', 'origin', COMMIT)
    run('sparse-checkout', 'set', '--no-cone', 'database/dumps/corpus.sql')
    run('checkout', '-q', 'FETCH_HEAD')
    names = subprocess.run(['git', 'ls-tree', '--name-only', 'FETCH_HEAD', 'public/glyphs/'], cwd=dest,
                           check=True, capture_output=True, text=True).stdout.split()
    return {Path(n).name for n in names}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--repo', type=Path)
    ap.add_argument('--out', type=Path, default=ROOT / 'local' / 'corpus.json')
    args = ap.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        if args.repo:
            repo = args.repo
            svgs = set(os.listdir(repo / 'public' / 'glyphs'))
        else:
            repo = Path(tmp)
            svgs = checkout(repo)
        dump = (repo / 'database' / 'dumps' / 'corpus.sql').read_bytes()
    if hashlib.sha256(dump).hexdigest() != DUMP_SHA256:
        raise SystemExit('corpus.sql digest differs from the pinned dump')
    doc = build(dump.decode('utf-8'), svgs)
    args.out.parent.mkdir(exist_ok=True)
    args.out.write_text(json.dumps(doc, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    d2 = dict(doc); d2.pop('generated_at')
    stable = hashlib.sha256(json.dumps(d2, sort_keys=True).encode()).hexdigest()
    expected = (ROOT / 'api-content.sha256').read_text().strip()
    print('stable hash', stable, 'OK' if stable == expected else 'MISMATCH')
    if stable != expected:
        raise SystemExit(1)

def unesc(v):
    if v == r'\N':
        return None
    res, i = [], 0
    while i < len(v):
        c = v[i]
        if c == '\\' and i + 1 < len(v):
            n = v[i + 1]
            res.append({'t': '\t', 'n': '\n', 'r': '\r', '\\': '\\', 'b': '\b', 'f': '\f', 'v': '\v'}.get(n, n))
            i += 2
        else:
            res.append(c); i += 1
    return ''.join(res)


def build(sql, svgs):
    tables = {}
    cur = None
    for line in sql.splitlines():
        line = line.rstrip('\n')
        if line.startswith('COPY '):
            name = line.split()[1].split('.')[1]
            cols = [c.strip().strip('"') for c in line[line.index('(') + 1:line.index(')')].split(',')]
            cur = tables.setdefault(name, (cols, []))
        elif cur and line == '\\.':
            cur = None
        elif cur:
            cur[1].append(dict(zip(cur[0], map(unesc, line.split('\t')))))
    T = {k: v[1] for k, v in tables.items()}
    I = lambda x: int(x) if x is not None else None
    for rows in T.values():
        for r in rows:
            r['id'] = I(r.get('id'))

    key = lambda s: s.encode()  # PostgreSQL ORDER BY under C collation reproduces the pinned order

    tablets = {r['id']: r for r in T['tablets']}
    glyphs = {r['id']: r for r in T['glyphs']}
    rend = {r['id']: r for r in T['renderings']}
    comp = {r['id']: r for r in T['compound_glyphs']}
    parts = collections.defaultdict(list)
    for p in T['compound_glyph_parts']:
        parts[I(p['compound_glyph_id'])].append(p)
    for v in parts.values():
        v.sort(key=lambda p: (I(p['order']), p['id']))
    images = collections.defaultdict(list)
    for im in T['images']:
        images[(im['imageable_type'].split('\\')[-1], I(im['imageable_id']))].append(im)
    lines = collections.defaultdict(list)
    for l in T['tablet_lines']:
        lines[I(l['tablet_id'])].append(l)
    occ = collections.defaultdict(list)
    for o in T['tablet_renderings']:
        occ[I(o['tablet_line_id'])].append(o)

    asset = lambda p: HOST + '/' + p
    MODS = ['inverted', 'mirrored', 'small', 'enlarged', 'truncated', 'distorted', 'uncertain', 'nonstandard']
    lig_glyphs = lambda cid: [glyphs[I(p['glyph_id'])]['barthel_code'] for p in parts[cid]]

    def occurrence(o):
        cid = I(o['compound_glyph_id'])
        r = rend.get(I(o['rendering_id']))
        ims = sorted(images[('TabletRendering', o['id'])], key=lambda m: (I(m['sort_order']), key(m['path'])))
        return {
            'position': I(o['position']),
            'type': 'ligature' if cid else 'glyph',
            'glyph': glyphs[I(r['glyph_id'])]['barthel_code'] if r else None,
            'rendering': r['code'] if r else None,
            'ligature': comp[cid]['code'] if cid else None,
            'ligature_glyphs': lig_glyphs(cid) if cid else None,
            'modifiers': [m for m in MODS if o['is_' + m] == 't'],
            'svg': [asset(m['path']) for m in ims],
        }

    def line_res(t, l):
        side = I(l['side'])
        letter = chr(ord('a') + side)
        labels = {0: 'recto', 1: 'verso'}
        os_ = sorted(occ[l['id']], key=lambda o: (I(o['tablet_line_id']), I(o['position'])))
        return {
            'tablet': t['code'], 'side': letter, 'side_index': side,
            'side_label': labels.get(side, 'side ' + letter), 'line': I(l['line']),
            'direction': I(l['direction']) if (l['direction'] or '').lstrip('-').isdigit() else l['direction'],
            'url': f"{HOST}/line/{t['code']}/{letter}/{I(l['line'])}",
            'api_url': f"{HOST}/api/v1/tablets/{t['code']}/lines/{letter}/{I(l['line'])}",
            'occurrences': [occurrence(o) for o in os_],
        }

    doc_tablets = []
    for t in sorted(tablets.values(), key=lambda t: key(t['code'])):
        photos = sorted([m for m in images[('Tablet', t['id'])] if m['type'] == 'photo'], key=lambda m: I(m['sort_order']))
        ls = sorted(lines[t['id']], key=lambda l: (I(l['side']), I(l['line'])))
        doc_tablets.append({
            'code': t['code'], 'name': t['name'], 'name_en': t['name_en'], 'name_ru': t['name_ru'],
            'type': t['type'], 'location': t['location'], 'description': t['description'],
            'photos': [asset(m['path']) for m in photos],
            'url': f"{HOST}/tablet/{t['code']}", 'api_url': f"{HOST}/api/v1/tablets/{t['code']}",
            'lines': [line_res(t, l) for l in ls],
        })

    rend_by_glyph = collections.Counter(I(r['glyph_id']) for r in rend.values())
    occ_by_rend = collections.Counter(I(o['rendering_id']) for o in T['tablet_renderings'] if o['rendering_id'])
    occ_by_comp = collections.Counter(I(o['compound_glyph_id']) for o in T['tablet_renderings'] if o['compound_glyph_id'])
    occ_by_glyph = collections.Counter()
    for rid, n in occ_by_rend.items():
        occ_by_glyph[I(rend[rid]['glyph_id'])] += n

    doc_glyphs = []
    for g in sorted(glyphs.values(), key=lambda g: key(g['barthel_code'])):
        c = g['barthel_code']
        img = f'glyphs/{c}.svg' if f'{c}.svg' in svgs else (images[('Glyph', g['id'])][0]['path'] if images[('Glyph', g['id'])] else None)
        doc_glyphs.append({
            'code': c, 'description': g['description'],
            'meaning': {'en': g['meaning'], 'ru': g['meaning_ru'], 'status': g['meaning_status'],
                        'source_en': g['meaning_source'], 'source_ru': g['meaning_source_ru']} if g['meaning'] not in (None, '', '0') else None,
            'image': asset(img) if img else None,
            'renderings_count': rend_by_glyph[g['id']], 'occurrences_count': occ_by_glyph[g['id']],
            'url': f'{HOST}/glyph/{c}', 'api_url': f'{HOST}/api/v1/glyphs/{c}',
        })
    doc_rend = []
    for r in sorted(rend.values(), key=lambda r: key(r['code'])):
        gc = glyphs[I(r['glyph_id'])]['barthel_code']
        doc_rend.append({'code': r['code'], 'glyph': gc, 'description': r['description'],
                         'occurrences_count': occ_by_rend[r['id']], 'url': f'{HOST}/renderings/{gc}',
                         'api_url': f"{HOST}/api/v1/renderings/{r['code']}"})
    doc_lig = []
    for c in sorted(comp.values(), key=lambda c: key(c['code'])):
        doc_lig.append({'code': c['code'], 'glyphs': lig_glyphs(c['id']), 'description': c['description'],
                        'occurrences_count': occ_by_comp[c['id']], 'api_url': f"{HOST}/api/v1/ligatures/{c['code']}"})

    doc = {
        'generated_at': f'reconstructed from lxgf/rongorongo@{COMMIT[:7]} corpus.sql',
        'stats': {'tablets': len(tablets), 'lines': len(T['tablet_lines']), 'glyphs': len(glyphs),
                  'renderings': len(rend), 'ligatures': len(comp), 'occurrences': len(T['tablet_renderings'])},
        'tablets': doc_tablets, 'glyphs': doc_glyphs, 'renderings': doc_rend, 'ligatures': doc_lig,
    }
    return doc


if __name__ == '__main__':
    main()
