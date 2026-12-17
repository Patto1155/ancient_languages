"""Geometry of adjacent paths and exact conditional co-selection test."""
import csv
import json
from collections import Counter, defaultdict
from math import comb
import numpy as np
from transfer import ATLAS_DB, LANG_DIR, runs


def probabilities(a,b,c,d):
    # P(top-left=k) under uniform reassignment within a fixed-margin table.
    return [comb(a+c,k)*comb(b+d,a+b-k)/comb(a+b+c+d,a+b)
            for k in range(min(a+b,a+c)+1)]


def tables(exclude='I'):
    counts = defaultdict(Counter)
    for t,l,r in runs():
        if t in exclude:
            continue
        for (a,u,_),(b,v,_) in zip(r,r[1:]):
            if u==v and a in (4,73) and b in (6,64):
                counts[t][a,b]+=1
    dist = [1.]
    observed = 0
    cells = {}
    for t,s in counts.items():
        cells[t] = [s[a,b] for a in (4,73) for b in (64,6)]
        observed += cells[t][0]
        dist = np.convolve(dist, probabilities(*cells[t]))
    return dict(cells=cells,total=np.sum(list(cells.values()),axis=0).tolist(),
                upper=float(sum(dist[observed:])))


def overlap(a,b):
    return min(float(a['right']),float(b['right'])) > max(float(a['left']),float(b['left']))


def geometry(rows):
    groups = defaultdict(list)
    for a,b in zip(rows,rows[1:]):
        if (a['item']=='I' or a['label']!=b['label'] or a['edition']!=b['edition']
                or int(b['seq'])!=int(a['seq'])+1 or a['status']!='numbered' or b['status']!='numbered'):
            continue
        x,y = int(a['code']),int(b['code'])
        if (x,y) in [(4,64),(73,6),(4,6),(73,64)]:
            name = f'{x}.{y}'
        elif x in (6,64) and y in (4,73):
            name = 'reverse'
        else:
            continue
        groups[a['edition']+' '+name].append((a['item'],a['id'],overlap(a,b)))
    result = {}
    for key,group in groups.items():
        items = defaultdict(list)
        for item,addr,hit in group:
            items[item].append(hit)
        result[key] = dict(n=len(group),overlap=sum(h for _,_,h in group),
                           objects={k:[sum(v),len(v)] for k,v in items.items()},
                           exceptions=[i for _,i,h in group if h==key.endswith('reverse')])
    return result


if __name__=='__main__':
    with (ATLAS_DB.parent/'pixels/index.csv').open() as f:
        data = geometry(list(csv.DictReader(f)))
    shared = json.loads((LANG_DIR/'transfer.json').read_text())['train']
    output = dict(paths=data,joined=tables(),isolated=tables(['I',*shared]))
    (LANG_DIR/'geometry.json').write_text(json.dumps(output,indent=2)+'\n')
