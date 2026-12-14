"""Independent S scoring, applying the same compound model to adjacent singletons."""
import json
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean
from check import parse, read

base = Path(__file__).parent
excluded = {tuple(p) for p in json.loads((base/'grammar/results.json').read_text())['excluded']}
train = defaultdict(Counter)
targets = {'joined': defaultdict(Counter), 'separate': defaultdict(Counter)}
drop = 'Bv12 Gr2 Kr3 Ra5 Ev6 Hv12 Pr1 Hr1 Qr1'.split()
for tablet, lines in read('rongorongo/snapshot/ga_lstm/tablets/tablets.json').items():
    for line, raw in lines.items():
        if line in drop:
            continue
        units = [parse(w) if ':' not in w else () for w in raw.split('-')]
        for i, x in enumerate(units):
            if len(x) == 2:
                pair, kind = x, 'joined'
            elif len(x) == 1 and i+1 < len(units) and len(units[i+1]) == 1:
                pair, kind = x + units[i+1], 'separate'
            else:
                continue
            key = tuple(sorted(pair))
            if key in excluded or key[0] == key[1]:
                continue
            if tablet == 'S':
                targets[kind][key][pair] += 1
            elif kind == 'joined':
                train[key][pair] += 1


def preference(x, omit):
    margins = []
    for key, counts in train.items():
        if x in key and key != omit:
            first = sum(n for pair,n in counts.items() if pair[0] == x)
            margins.append(2*first/counts.total()-1)
    return sum(margins)/(len(margins)+2)


def score(data):
    rows = []
    for key, counts in data.items():
        a,b = key
        diff = preference(a,key)-preference(b,key)
        up = counts[key]/counts.total()
        prediction = .5 if abs(diff)<1e-10 else up if diff>0 else 1-up
        rows.append((prediction,1-up,key in train))
    return {name:dict(types=len(group),model=round(mean(x for x,_,_ in group),4),
                      descending=round(mean(y for _,y,_ in group),4),
                      wins=sum(x>y for x,y,_ in group), losses=sum(x<y for x,y,_ in group))
            for name,group in [('all',rows),('never_seen',[r for r in rows if not r[2]])] if group}


out = {kind:score(data) for kind,data in targets.items()}
assert out['joined']['all']['model'] == json.loads((base/'grammar/reserve.json').read_text())['all']['score']
print(json.dumps(out,indent=2))
(base/'adjudication.json').write_text(json.dumps(out,indent=2)+'\n')
