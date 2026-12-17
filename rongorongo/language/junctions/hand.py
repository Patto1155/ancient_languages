"""Cross-boundary hand test with conditional run margins and explicit exposure."""
from collections import defaultdict
from itertools import groupby
import json
import numpy as np
from scipy.stats import hypergeom
from study import HERE, load

TARGET = {30,59,56}


def edges(lines,mode):
    for l,seq in lines.items():
        for ok,g in groupby(seq,key=lambda z:z[1] is not None):
            if not ok:
                continue
            units = list(g)
            if mode=='component':
                units = [(u,(x,)) for u,v in units for x in v]
            if mode=='reverse':
                units = [(u,v[::-1]) for u,v in reversed(units)]
            pairs = [(u,v,a,b) for (u,v),(a,b) in zip(units,units[1:])
                     if mode!='single' or len(v)==len(b)==1]
            if mode=='distinct':
                unique = {}
                for p in pairs:
                    unique.setdefault((p[1],p[3]),p)
                pairs = list(unique.values())
            if pairs:
                yield l,pairs


def test(lines,source,mode):
    dist = np.array([1.])
    rows = defaultdict(lambda:[0,0,0,0])
    hits = []
    expected = 0.
    for l,pairs in edges(lines,mode):
        n = len(pairs)
        left = sum(v[-1] in source for _,v,_,_ in pairs)
        right = sum(b[0] in TARGET for _,_,_,b in pairs)
        for u,v,a,b in pairs:
            i = 2*int(v[-1] not in source)+int(b[0] not in TARGET)
            rows[l[0]][i]+=1
            if i==0:
                hits.append([l,u,v,a,b])
        expected += left*right/n
        if left and right:
            dist=np.convolve(dist,hypergeom.pmf(np.arange(min(left,right)+1),n,right,left))
    p = min(1.,float(dist[len(hits):].sum()))
    return dict(cells=list(map(sum,zip(*rows.values()))),expected=expected,
                p=p,adjusted=min(1.,2*p),objects=rows,hits=hits)


def run():
    lines,shared=load()
    result={}
    for name,exclude in [('isolated',shared|{'C','I'}),('pooled',{'I'}),('calendar_object',set(lines_key[0] for lines_key in lines)-{'C'})]:
        subset={l:v for l,v in lines.items() if l[0] not in exclude}
        result[name]={label:{mode:test(subset,s,mode) for mode in
                             ['unit','component','reverse','distinct','single']}
                      for label,s in [('hand',{6,132}),('fork',{64}),('six',{6}),('132',{132})]}
    return result


if __name__=='__main__':
    (HERE/'hand.json').write_text(json.dumps(run(),separators=(',',':'))+'\n')
