"""Exploratory, after observing 28.76. Shuffle whole continuations within lines."""
import random
from staff_test import load, valid, intervals, here, json, Counter, defaultdict

def examples(lines):
    for line,words in lines.items():
        for i,x in enumerate(words[:-1]):
            k=valid(x)
            if len(k)!=2 or k[-1]!=76 or k[0]==76:
                continue
            y=valid(words[i+1])
            n=1
            if len(y)==1 and i+2<len(words):
                y+=valid(words[i+2])
                n=2
            if len(y)>=2:
                yield line,i,k,y[:2],'-'.join(words[i:i+n+1])

staff=load('i')
rows=list(examples(staff))
groups=defaultdict(list)
byline=defaultdict(list)
for j,(line,i,k,y,s) in enumerate(rows):
    groups[k].append(j)
    byline[line].append(j)
eligible=[ids for ids in groups.values() if len({rows[j][0] for j in ids})>=3]
targets=[r[3] for r in rows]

def matches(data):
    return [ids for ids in eligible if len({data[j] for j in ids})==1]

# Hold out one line. Count predictions even when their targets disagree.
trials=[]
for j,(line,i,k,y,s) in enumerate(rows):
    other=[u for u in groups[k] if rows[u][0]!=line]
    if len({rows[u][0] for u in other})>=2 and len({targets[u] for u in other})==1:
        trials.append(dict(line=line,index=i,raw=s,expected=targets[other[0]],correct=y==targets[other[0]]))
rng=random.Random(7611)
reps=20000
hist=Counter()
for _ in range(reps):
    a=targets.copy()
    for ids in byline.values():
        vals=[a[i] for i in ids]
        rng.shuffle(vals)
        for i,y in zip(ids,vals):
            a[i]=y
    hist[len(matches(a))]+=1
t=load('t')
assert t['Ta7'][3]=='076'
original=intervals(t)['all']
t['Ta7'][3]='720'
changed=intervals(t)['all']
out=dict(windows=len(rows),eligible_prefixes=len(eligible),families=[[rows[j] for j in ids] for ids in matches(targets)],
         trials=trials,histogram=hist,reps=reps,seed=7611,
         ta7_before=original,ta7_after=changed,
         candidate_contexts=[(l,i,w[i-1:i+3]) for l,w in staff.items() for i,x in enumerate(w)
                         if i and valid(x)==(670,) and valid(w[i-1])[-1:]==(76,)])

# Stronger null. Fix each continuation's 76 positions, linkage, and line.
# Permute only the first numeric component among comparable slots.
strata=defaultdict(list)
for j,(line,i,k,y,s) in enumerate(rows):
    strata[line,tuple(x==76 for x in y),len(valid(staff[line][i+1]))].append(j)
rng=random.Random(7628)
blocks=[ids for ids in strata.values() if len(ids)>1]
fixed_hist=Counter()
for _ in range(reps):
    data=targets.copy()
    for ids in blocks:
        first=[targets[i][0] for i in ids]
        rng.shuffle(first)
        for i,v in zip(ids,first):
            data[i]=(v,targets[i][1])
    fixed_hist[len(matches(data))]+=1
out['conditional']=dict(seed=7628,histogram=fixed_hist,slots=[[rows[i][0],len(ids)] for ids in strata.values() for i in ids if rows[i][2]==(28,76)])
print(out['conditional'])
(here/'recurring.json').write_text(json.dumps(out,indent=2)+'\n')
