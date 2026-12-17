"""Exploratory cross-edition checks. Coordinates are local to each witness."""
from collections import defaultdict
from itertools import combinations
import json
import sqlite3
from study import HERE, DB
from extra import PACKET

EXTRA = ['OFJ','OCJ','B??','BCJ','OCJ','?CS']


def streams(edition):
    with sqlite3.connect(f'file:{DB}?mode=ro',uri=True) as db:
        lines=defaultdict(list)
        for l,k,x,s in db.execute("""SELECT label,seq,code,status FROM lines JOIN marks ON line=lines.id
                                     WHERE edition=? AND item!='I' ORDER BY label,seq""",(edition,)):
            lines[l].append((k,x if s=='numbered' and x not in (0,None,999) else None))
    return lines


def search(lines):
    contexts=defaultdict(list)
    series=[]
    repeated=[]
    for l,seq in lines.items():
        codes=[x for _,x in seq]
        for i,(k,x) in enumerate(seq):
            if x==4 and codes[i:i+3]==[4,522,700] and codes[i+3:i+5] in ([400,59],[600,59]):
                series.append([l,k,codes[i:i+13]])
            if l[0] in 'HP' and codes[i:i+4]==[15,22,8,451]:
                repeated.append([l,k,codes[i:i+21]])
            if x in (6,64,4,73):
                for radius in (1,2,3):
                    if i>=radius and i+radius<len(seq):
                        key=tuple(codes[i-radius:i]+codes[i+1:i+1+radius])
                        if None not in key:
                            contexts[key].append((l,k,x))
    matches=[]
    for key,group in contexts.items():
        for a,b in combinations(group,2):
            if a[0][0]!=b[0][0] and {a[2],b[2]} in ({6,64},{4,73}):
                matches.append([key,a,b])
    return dict(formula=series,repeat_control=repeated,switches=matches)


def result():
    return dict(supplement=[dict(line=p[0],prediction=p[-1],observed=x)
                            for p,x in zip(PACKET,EXTRA,strict=True)],
                editions={e:search(streams(e)) for e in ['ceipp','barthel','fischer','rrtop','rongopy']})


if __name__=='__main__':
    (HERE/'recurrence.json').write_text(json.dumps(result(),indent=2)+'\n')
