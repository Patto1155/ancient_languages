"""Post-hoc order test on distinct quantity labels. Python 3.10+."""
from collections import Counter,defaultdict
from itertools import combinations
from pathlib import Path
import json,re
from benchmark.benchmark import fetch
from check import read

def records_b():
    for doc in fetch():
        if doc['support'] != 'tablet' or not doc['content']:
            continue
        for line in doc['content'].splitlines():
            labels = re.findall(r'(?<!\S)([A-Z]{2,})(?:\s+[A-Z])?\s+[1-9]\d*(?=\s|$)',line)
            yield doc['site'],doc['id'],labels

def records_a():
    for doc in read('evidence_results/linear_a_corrected_ownership.json'):
        if doc['support']!='Tablet': continue
        words = [w for w in doc['transliteratedWords'] if w not in ('\n','𐄁')]
        labels = [a for a,b in zip(words,words[1:]) if a in
                  {'GRA','OLE','VIN','NI','CYP','OLIV'} and b.isdecimal()]
        yield doc['site'],re.sub('[ab]$','',doc['name']),labels

def score(records):
    docs=defaultdict(lambda:defaultdict(set))
    for site,doc,seq in records:
        for a,b in combinations(seq,2):
            if a!=b: docs[site,doc][tuple(sorted((a,b)))].add(a<b)
    counts=defaultdict(Counter)
    for (s,d),pairs in docs.items():
        for pair,orders in pairs.items():
            if len(orders)==1: counts[s,pair][next(iter(orders))]+=1
    rows=[]
    for (s,p),c in counts.items():
        train=sum((v for (t,k),v in counts.items() if t!=s and k==p),Counter())
        if train.total()<2 or train[True]==train[False]: continue
        direct=train[True]>train[False]
        rows.append(dict(site=s,order=p if direct else p[::-1],train=train.total(),
                         train_hits=train[direct],test=c.total(),hits=c[direct]))
    return dict(tests=sum(r['test'] for r in rows),hits=sum(r['hits'] for r in rows),rows=rows)
if __name__=='__main__':
    out={'B':score(records_b()),'A':score(records_a())}
    Path(__file__).with_suffix('.json').write_text(json.dumps(out,indent=2)+'\n')
    for key,v in out.items():print(key,v['hits'],v['tests'],len(v['rows']),v['rows'][:6])
