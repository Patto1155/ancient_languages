"""Exploratory comparisons. Run with python3 followup/check.py from the clone."""
import collections
import json
import re
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from sigla_access.decode_sigla import load_serialized, treeitems


def read(path):
    return json.loads((ROOT / path).read_text())


def save(name, data):
    Path(__file__).with_name(name).write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n')


def catalogue(doc):
    # Only extract direct AB21/22 annotations, never infer components of ligatures.
    result = []
    for row in doc['fields'][0]['fields'][4]['fields']:
        ref = row['fields'][1]
        if isinstance(ref, int) or isinstance(ref['fields'][0], int):
            continue
        sign, variant, *_ = ref['fields'][0]['fields']
        if not sign:
            continue
        prefix, number = sign['fields'][:2]
        if prefix == 'AB' and number in (21, 22):
            suffix = variant['fields'][0].upper() if variant else ''
            result.append(str(number) + suffix)
    return result


def linear():
    _, root = load_serialized(ROOT / 'sigla_access/snapshot_serialized.json')['data']
    docs = {k.replace(' ', ''): v for k, v in treeitems(root['fields'][0])}
    codes = {chr(i): unicodedata.name(chr(i)).split('AB0')[-1] for i in range(0x1060f, 0x10615)}
    rows, patches = [], []
    for r in read('evidence_results/linear_a_corrected_ownership.json'):
        name = r['name']
        w = [(i, j, codes[c]) for i, word in enumerate(r['words'])
             for j, c in enumerate(word) if c in codes]
        t = [codes[c] for c in r['transcription'] if c in codes]
        if not w and not t:
            continue
        key = name.replace('(?)', '')
        s = catalogue(docs[key]) if key in docs else None
        a = [x[2] for x in w]
        rows.append(dict(name=name, words=a, transcription=t, sigla=s))
        if a == t or len(a) != len(t) or t != s:
            continue
        for (i, j, old), new in zip(w, t):
            if old == new:
                continue
            word, label = r['words'][i], r['transliteratedWords'][i]
            assert old[2:] == new[2:] and label.count('*' + old) == 1
            glyph = unicodedata.lookup('LINEAR A SIGN AB0' + new)
            patches.append(dict(name=name, index=i, before=[word, label],
                                after=[word[:j] + glyph + word[j+1:], label.replace('*'+old, '*'+new)]))
    save('signs.json', rows)
    save('proposals.json', patches)
    print('Records, discrepant records, proposed edits:', len(rows),
          sum(r['words'] != r['transcription'] for r in rows), len(patches))
    for r in rows:
        if r['sigla'] != r['transcription']:
            print(r)


def parse(token):
    # Numeric skeleton only. Damage, nonstandard delimiters and zero block matching.
    if re.fullmatch(r'\d+[a-zA-Z]*(?:[.:]\d+[a-zA-Z]*)*', token):
        ids = tuple(map(int, re.findall(r'\d+', token)))
        if all(ids):
            return ids
    return ()


def family(line):
    return next((f for f in ('HPQ', 'GK') if line[0] in f), line[0])


def masks(exclude_family):
    tablets = read('rongorongo/snapshot/ga_lstm/tablets/tablets.json')
    out = {}
    for width in range(1, 6):
        groups = collections.defaultdict(list)
        for lines in tablets.values():
            for line, string in lines.items():
                raw = string.split('-')
                signs = list(map(parse, raw))
                for i in range(width, len(raw)-width):
                    ctx = signs[i-width:i] + signs[i+1:i+1+width]
                    if all(ctx):
                        groups[tuple(ctx)].append((line, i, raw[i]))
        trials = []
        for ctx, group in groups.items():
            for line, i, token in group:
                witnesses = [(l, j, x) for l, j, x in group if l != line and parse(x)
                             and (not exclude_family or family(l) != family(line))]
                preds = {parse(x) for _, _, x in witnesses}
                if len(preds) != 1:
                    continue
                target = parse(token)
                if not target and '?' not in token and '!' not in token:
                    continue
                pred = preds.pop()
                trials.append(dict(line=line, index=i, raw=token, prediction=pred,
                                   witnesses=witnesses, correct=target == pred if target else None))
        known = [t for t in trials if t['correct'] is not None]
        print('Width, hits, eligible, uncertain:', width, sum(t['correct'] for t in known),
              len(known), len(trials)-len(known))
        out[width] = trials
    save('outside.json' if exclude_family else 'masks.json', out)



def layout():
    data = read('evidence_results/linear_a_corrected_ownership.json')
    reversed_records = []
    for r in data:
        def signs(text):
            return ''.join(c for c in text if 0x10600 <= ord(c) < 0x10740)
        w, t = signs(''.join(r['words'])), signs(r['transcription'])
        if w != t and w == t[::-1]:
            reversed_records.append(r['name'])
        if r['name'] == 'HT10a':
            # Compare signs and integers, suppress damage, divider and whitespace.
            def stream(text):
                return ''.join(c for c in text if 0x10107 <= ord(c) <= 0x10133
                               or 0x10600 <= ord(c) <= 0x1075f)
            a, b = stream(''.join(r['words'])), stream(r['transcription'])
            entry = '𐘉𐙱𐘍𐄊'
            assert b.count(entry) == 1
            rest = b.replace(entry, '')
            slots = [i for i in range(len(rest)+1) if rest[:i]+entry+rest[i:] == a]
            assert len(slots) == 1
            print('HT10a insertion offsets:', b.index(entry), slots)
    print('Exact nontrivial base-sign reversals:', reversed_records)

if __name__ == '__main__':
    layout()
    linear()
    masks(False)
    masks(True)


def passage():
    from rongorongo.snapshot.horley_encoding import horley_encoding as mapping
    rows = []
    for lines in read('rongorongo/snapshot/ga_lstm/tablets/tablets.json').values():
        for line, string in lines.items():
            raw = string.split('-')
            for i in range(1, len(raw)):
                if list(map(parse, raw[i-1:i+1])) != [(4,), (522,)]:
                    continue
                window = raw[i+1:i+5]
                flat = [n for w in window for n in parse(w)]
                assert all(map(parse, window)) and all(':' not in w for w in window)
                rows.append(dict(line=line, index522=i, next_four=window,
                                 first_three=flat[:3], mapped=[mapping[str(n)] for n in flat[:3]]))
    save('passage.json', rows)


if __name__ == '__main__':
    passage()
