"""Randomize whole units within runs. Count distinct eligible frames."""
from collections import defaultdict
from itertools import groupby
import json
import random
import sqlite3
import numpy as np
from transfer import ATLAS_DB, LANG_DIR, GRAPHEME_MAP, runs


def blocks():
    mapping = {e['code']:e['graphemes'] for e in json.loads(GRAPHEME_MAP.read_text())['tier1']}
    with sqlite3.connect(f'file:{ATLAS_DB}?mode=ro',uri=True) as db:
        incomplete = set(db.execute("""SELECT label,unit FROM marks JOIN lines ON line=lines.id
            WHERE edition='ceipp' AND status!='numbered'"""))
    for t,l,r in runs():
        if t=='I':
            continue
        block = []
        for u,group in groupby(r,key=lambda a:a[1]):
            raw = tuple(x for x,_,_ in group)
            tier = tuple(g for x in raw for g in mapping.get(x,[f'b{x}']))
            block.append((tier,raw,(raw,) if (l,u) not in incomplete else ()))
        yield t,block,[j for j,b in enumerate(block) if b[2]]


def count(data,rng=None):
    frames = [defaultdict(list) for _ in range(3)]
    for t,block,ids in data:
        if rng:
            temp = block.copy()
            for i,j in zip(ids,rng.sample(ids,len(ids))):
                temp[i] = block[j]
            block = temp
        for i,index in enumerate(frames):
            s = [x for b in block for x in b[i]]
            for a,b,x,c in zip(s,s[1:],s[2:],s[3:]):
                index[a,b,c].append((t,x))
    return [sum(len(v)>=5 and len({x for t,x in v})>=5 and len({t for t,x in v})>=3
                and len({t for t,x in v}-set('HPQ'))>=2 for v in index.values())
            for index in frames]


if __name__=='__main__':
    data = list(blocks())
    obs = count(data)
    rng = random.Random(821)
    null = np.array([count(data,rng) for _ in range(999)])
    out = {}
    for label,x,col in zip(['tier','raw','complete'],obs,null.T):
        p = float((1+sum(col>=x))/1000)
        out[label] = dict(observed=x,null_mean=float(col.mean()),interval=np.quantile(col,[.025,.975]).tolist(),
                          p=p,adjusted=min(1,3*p),draws=col.tolist())
    (LANG_DIR/'order_null.json').write_text(json.dumps(out)+'\n')
