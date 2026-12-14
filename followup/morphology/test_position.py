"""Predict whether another sign group intervenes before an amount."""
import json, re, sys
from pathlib import Path
from collections import Counter

ROOT = Path(__file__).resolve().parents[2]
sign = r'(?:[A-Z]+[₀-₉]*|\*[0-9]+[FM]?)'
word = re.compile(sign + '(?:-' + sign + ')+')
skip = {'KU-RO','PO-TO-KU-RO','KI-RO'}

def examples(record):
    tokens = [s for s in record['transliteratedWords'] if s not in ('𐄁','\n','')]
    def amount(t):
        return t.isdecimal() or '⁄' in t
    if sum(map(amount, tokens)) < 2:
        return
    for i, w in enumerate(tokens[:-1]):
        if not word.fullmatch(w) or w in skip:
            continue
        nxt = tokens[i+1]
        if amount(nxt):
            yield w, nxt, False
        elif re.fullmatch(r"[A-Z₀-₉0-9*+']+(?:-[A-Z₀-₉0-9*+']+)*", nxt) and any(map(amount,tokens[i+2:])):
            yield w, nxt, True

def sample(reserve=False):
    seen = set()
    records = json.loads((ROOT/'evidence_results/linear_a_corrected_ownership.json').read_text())
    for r in sorted(records, key=lambda r: r['name'].startswith('ZA')):
        name = r['name']
        if name.startswith('ZA') and not reserve:
            continue
        if r['support']!='Tablet':
            continue
        key = tuple(t for t in r['transliteratedWords'] if t not in ('𐄁','\n'))
        if key in seen:
            continue
        seen.add(key)
        m = re.match(r'HT(\d+)', name)
        split = 'train' if m and int(m[1])<=84 else 'ZA' if name.startswith('ZA') else 'test'
        for w,nxt,y in examples(r):
            stem, ending = w.rsplit('-',1)
            yield split, name, stem, ending, nxt, y

def score(data, split):
    train = [t for t in data if t[0]=='train']
    stems = {t[2] for t in train}
    n = Counter(t[3] for t in train)
    pos = Counter(t[3] for t in train if t[-1])
    predict = {e for e in n if n[e]>=4 and pos[e]*2>n[e]}
    rows = [t for t in data if t[0]==split and (split=='train' or t[2] not in stems)]
    def stats(a):
        groups = {}
        for t in a:
            groups.setdefault(t[2], []).append(t)
        def macro(rule):
            if groups:
                return round(sum(sum(rule(t)==t[-1] for t in g)/len(g)
                                 for g in groups.values())/len(groups),4)
        return dict(baseline_stem_accuracy=macro(lambda t: False),
                    model_stem_accuracy=macro(lambda t: t[3] in predict), total=len(a), intervening=sum(t[-1] for t in a),
                    baseline_correct=sum(not t[-1] for t in a),
                    model_correct=sum((t[3] in predict)==t[-1] for t in a),
                    stems=len({t[2] for t in a}),
                    tablets=len({re.sub('[a-z.]+$', '', t[1]).replace('HT100','HT94') for t in a}))
    return dict(all=stats(rows), by_ending={e:stats([t for t in rows if t[3]==e])
                 for e in sorted(predict)}, examples=[f'{name} {stem}-{e} {nxt}'
                 for _,name,stem,e,nxt,y in rows if e in predict])

if __name__=='__main__':
    reserve = '--za' in sys.argv
    data = list(sample(reserve))
    print(json.dumps({s:score(data,s) for s in (['ZA'] if reserve else ['train','test'])},
                     ensure_ascii=False,indent=2))
