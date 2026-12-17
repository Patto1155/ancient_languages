"""Context contrast of two joined forms. See DESIGN.md."""
from collections import Counter, defaultdict
import json
import math
import random
from statistics import mean
from transfer import runs, LANG_DIR

SHARED = set(json.loads((LANG_DIR/'transfer.json').read_text())['train'])


def sample():
    rows = []
    for t,l,r in runs():
        if t == 'I':
            continue
        for a,b,c,d in zip(r,r[1:],r[2:],r[3:]):
            pair = b[0],c[0]
            if b[1]==c[1] and pair in [(4,64),(73,6)]:
                rows.append((t,l,b[2],a[0],d[0],int(pair==(73,6)),a[1]!=b[1] and c[1]!=d[1]))
    return rows


def score(rows,side,labels):
    total = Counter()
    for (t,*_),r,y in zip(rows,rows,labels):
        group = '*' if t in SHARED else t
        for g in (None,group):
            for x in (None,r[side]):
                total[g,x,y]+=1
    gains = defaultdict(list)
    for r,y in zip(rows,labels):
        t = r[0]
        g = '*' if t in SHARED else t
        def counts(x,k):
            return total[None,x,k]-total[g,x,k]
        p = (counts(None,y)+1)/(counts(None,0)+counts(None,1)+2)
        x = r[side]
        q = (counts(x,y)+5*p)/(counts(x,0)+counts(x,1)+5)
        gains[g].append(math.log2(q/p))
    return {g:mean(v) for g,v in gains.items()}


def evaluate(rows, draws=1999):
    rng = random.Random(433)
    by = defaultdict(list)
    for i,r in enumerate(rows):
        by[r[0]].append(i)
    y = [r[5] for r in rows]
    out = {'n':len(rows),'n73':sum(y)}
    for side,name in [(3,'left'),(4,'right')]:
        gains = score(rows,side,y)
        observed = mean(gains.values())
        null = []
        for _ in range(draws):
            z = y.copy()
            for ids in by.values():
                for i,j in zip(ids,rng.sample(ids,len(ids))):
                    z[i]=y[j]
            null.append(mean(score(rows,side,z).values()))
        p = (1+sum(x>=observed for x in null))/(1+draws)
        out[name] = dict(bits=observed,folds=gains,null=mean(null),p=p,adjusted=min(1,2*p))
    return out


def main():
    rows = sample()
    unique = {}
    matches = defaultdict(list)
    for r in rows:
        unique.setdefault((r[0],r[3],r[4]),r)
        matches[r[3:5]].append(r)
    result = dict(rows=rows, all=evaluate(rows), distinct=evaluate(list(unique.values())),
                  isolated=evaluate([r for r in rows if r[0] not in SHARED]),
                  external=evaluate([r for r in rows if r[-1]]),
                  contrasts=[rs for rs in matches.values() if any(
                      a[5]!=b[5] and a[0]!=b[0] and {a[0],b[0]}-SHARED for a in rs for b in rs)])
    (LANG_DIR/'joined.json').write_text(json.dumps(result,indent=2)+'\n')


if __name__=='__main__':
    main()
