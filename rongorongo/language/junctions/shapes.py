"""Test whether normalized tracing geometry encodes the disputed distinction."""
import csv
from collections import Counter, defaultdict
from itertools import combinations
import json
import numpy as np
from recurrence import streams
from study import HERE, DB, load


def normalize(arr):
    return arr / np.maximum(np.linalg.norm(arr,axis=1,keepdims=True),1e-12)


def classify(edition,height,shared):
    directory=DB.parent/'pixels'
    with (directory/'index.csv').open() as f:
        rows=[r for r in csv.DictReader(f) if r['edition']==edition and r['status']=='numbered'
              and r['code'] in ('6','64') and r['item']!='I']
    masks=np.memmap(directory/'alpha.u8','u1','r').reshape(-1,192,192)
    x=normalize(masks[[int(r['row']) for r in rows],:height].reshape(len(rows),-1).astype(float))
    y=np.array([int(r['code']) for r in rows])
    train=np.array([r['item'] not in shared for r in rows])
    classes=np.array([6,64])
    means=normalize(np.array([x[(y==label)&train].mean(axis=0) for label in classes]))
    scores=x@means.T
    controls=Counter()
    focal={}
    for r,label,score in zip(rows,y,scores):
        if r['item'] not in shared:
            continue
        pred=int(classes[np.argmax(score)])
        if (r['label'],int(r['seq'])) in [('Gr02',34),('Kr03',16 if edition=='barthel' else 17),
                                          ('Hr05',19),('Pr04',86)]:
            focal[r['id']]=dict(code=int(label),pred=pred,cosine=score.tolist())
        else:
            controls[f'{label}->{pred}']+=1
    return dict(train=Counter(map(str,y[train])),controls=controls,focal=focal)


def audit(edition):
    rows=streams(edition)
    groups=defaultdict(list)
    for l,r in rows.items():
        for i in range(2,len(r)-2):
            a,b,x,c,d=[z for _,z in r[i-2:i+3]]
            if None not in (a,b,x,c,d):
                groups[a,b,c,d].append((l,i,x))
    counts=Counter()
    differences=[]
    for group in groups.values():
        for (l,i,x),(m,j,y) in combinations(group,2):
            if l[0]==m[0] or not {x,y}&{6,64}:
                continue
            counts[str(sorted([x,y]))]+=1
            if x==y:
                continue
            a,b=rows[l],rows[m]
            lengths=[]
            for step in (-1,1):
                k=step
                while (0<=i+k<len(a) and 0<=j+k<len(b) and a[i+k][1] is not None
                       and a[i+k][1]==b[j+k][1]):
                    k+=step
                lengths.append(abs(k)-1)
            differences.append([[l,a[i][0],x],[m,b[j][0],y],lengths])
    return dict(pairs=counts,changes=differences)


def run():
    _,shared=load()
    return dict(shape={e:{h:classify(e,h,shared) for h in (64,192)}
                       for e in ('barthel','fischer')},
                audit={e:audit(e) for e in ('ceipp','barthel','fischer','rrtop','rongopy')})


if __name__=='__main__':
    (HERE/'shapes.json').write_text(json.dumps(run(),indent=2)+'\n')
