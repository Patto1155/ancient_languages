"""Masked readers, intact-unit context matching, and attachment counts."""
from collections import Counter, defaultdict
from itertools import groupby
import json
import sqlite3
from scipy.stats import binomtest
from crops import HERE, ORDERS, WINDOWS

DB = HERE.parents[1]/'atlas/local/atlas.sqlite'
READERS = ['??? OCJ OFJ B?S ??? ??? ?C? OC? ??? OFJ',
           'O?? ??? ?F? OC? OFJ B?? ??? OCJ BCS O?J']
PAIRS = {(4,64),(4,6),(73,6),(73,64)}


def visual():
    scores = [dict(zip(order,r.split(),strict=True)) for order,r in zip(ORDERS,READERS)]
    out = []
    for j,(label,pair,src,*_) in enumerate(WINDOWS):
        left,right = [s[j] for s in scores]
        call = ''.join(a if a==b else '?' for a,b in zip(left,right))
        expected = {7364:'OF',736:'OC',464:'BF',46:'BC'}[pair]
        out.append(dict(label=label,src=src,expected=expected,readers=[left,right],agreement=call,
                        resolved='?' not in call[:2],repeat=j>=8))
    return out


def load():
    with sqlite3.connect(f'file:{DB}?mode=ro',uri=True) as db:
        shared = {r[0] for r in db.execute("SELECT item FROM parallel_families WHERE split_role='shared_parallel_cluster'")}
        rows = db.execute("""SELECT label,unit,code,status FROM lines JOIN marks ON line=lines.id
                           WHERE edition='ceipp' ORDER BY label,seq""")
        lines = defaultdict(list)
        for (line,u),g in groupby(rows,lambda r:r[:2]):
            marks = list(g)
            value = tuple(x for _,_,x,_ in marks) if all(s=='numbered' for _,_,_,s in marks) else None
            lines[line].append((u,value))
    return lines,shared


def parallels(lines,shared,k):
    contexts = defaultdict(list)
    for line,units in lines.items():
        if line.startswith('I'):
            continue
        for i in range(k,len(units)-k):
            span = [v for _,v in units[i-k:i+k+1]]
            if all(span):
                contexts[tuple(span[:k]+span[k+1:])].append((line,units[i][0],span[k]))
    hits = []
    eligible = Counter()
    for key,group in contexts.items():
        for a in group:
            if a[2] not in PAIRS:
                continue
            eligible[str(a[2])]+=1
            for b in group:
                if a[0][0]!=b[0][0]:
                    hits.append(dict(target=a,other=b,context=key,
                                     shared={a[0][0],b[0][0]}<=shared))
    return dict(eligible=eligible,hits=hits)


def selection(lines,exclude,dedup):
    counts = defaultdict(Counter)
    seen = set()
    for l,units in lines.items():
        if l[0] in exclude:
            continue
        for _,v in units:
            if not v or len(v)<2 or v[0] not in (4,73):
                continue
            if dedup and (l,v[:2]) in seen:
                continue
            seen.add((l,v[:2]))
            counts[l[0]][v[0],v[1] in (6,64)]+=1
    cells = {t:[c[a,b] for a in (73,4) for b in (True,False)] for t,c in counts.items()}
    diffs = [a*d-b*c for a,b,c,d in cells.values() if a*d!=b*c]
    wins = sum(x>0 for x in diffs)
    return dict(cells=cells,total=list(map(sum,zip(*cells.values()))),wins=wins,n=len(diffs),
                p=binomtest(wins,len(diffs),alternative='greater').pvalue if diffs else None)


def study():
    lines,shared=load()
    staff = [(l,u,v) for l,units in lines.items() if l.startswith('I')
             for u,v in units if v and v[:2] in PAIRS]
    return dict(visual=visual(),strict=parallels(lines,shared,2),relaxed=parallels(lines,shared,1),
                selection=selection(lines,{'I'},False),distinct=selection(lines,{'I'},True),
                isolated=selection(lines,shared|{'I'},True),staff=staff)


if __name__=='__main__':
    (HERE/'results.json').write_text(json.dumps(study(),indent=2)+'\n')
