"""Predict two-component dot order. Pass --reserve to evaluate S alone."""
import argparse
import json
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean, stdev

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from check import family, parse, read

DROP = set('Bv12 Gr2 Kr3 Ra5 Ev6 Hv12 Pr1 Hr1 Qr1'.split())


def collect(reserve):
    seen = defaultdict(set)
    rows = defaultdict(Counter)
    sample = {}
    for lines in read('rongorongo/snapshot/ga_lstm/tablets/tablets.json').values():
        for line, s in lines.items():
            if line in DROP or (line.startswith('S') and not reserve):
                continue
            raw = s.split('-')
            tokens = [parse(x) if ':' not in x else () for x in raw]
            for i, p in enumerate(tokens):
                joined = len(p) == 2
                end = i + (1 if joined else 2)
                if not joined:
                    if len(p) != 1 or end > len(raw) or len(tokens[i+1]) != 1:
                        continue
                    p += tokens[i+1]
                key = tuple(sorted(p))
                if key[0] == key[1]:
                    continue
                if (not line.startswith('S') and i and end < len(raw)
                        and tokens[i-1] and tokens[end]):
                    seen[key, tokens[i-1][-1], tokens[end][0]].add(joined)
                if joined:
                    f = family(line)
                    rows[f, key][p == key] += 1
                    sample.setdefault((f, key, p == key), (line, i, raw[i]))
    excluded = {(1,9), (5,9), (1,5), (600,700), (400,700)}
    excluded.update(k for (k, _, _), modes in seen.items() if len(modes) == 2)
    return {k:c for k,c in rows.items() if k[1] not in excluded}, sample, excluded


def prepare(rows, reserve):
    tests = []
    for f in sorted({f for f,k in rows}):
        if (f == 'S') != reserve:
            continue
        train = defaultdict(Counter)
        for (g,k), c in rows.items():
            if f != g:
                train[k].update(c)
        partners = defaultdict(dict)
        counts = Counter()
        for k,c in train.items():
            a,b = k
            counts[a] += sum(c.values())
            counts[b] += sum(c.values())
            d = (c[True]-c[False])/sum(c.values())
            partners[a][k] = d
            partners[b][k] = -d
        for (g,k), c in rows.items():
            if f != g:
                continue
            sides = [{p:v for p,v in partners[x].items() if p != k} for x in k]
            y = (c[True]-c[False])/sum(c.values())
            tests.append((f,k,y,*sides,counts[k[0]]-counts[k[1]]))
    return tests


def sign(v):
    return int(v > 1e-10) - int(v < -1e-10)


def evaluate(tests, sample, flips=None):
    scores = []
    for f,k,y,a,b,delta in tests:
        def preference(side):
            total = sum(side.values()) if flips is None else sum(v*flips[p] for p,v in side.items())
            return total/(2+len(side))
        u,v = preference(a), preference(b)
        pred = sign(u-v)
        if flips is not None:
            y *= flips[k]
        hit = (1+pred*y)/2
        if flips is not None:
            scores.append(hit)
            continue
        freq = (1+sign(len(a)-len(b))*y)/2
        scores.append(dict(family=f, pair=k, n=[len(a),len(b)], bias=[round(u,3),round(v,3)],
                           predicted=pred, score=hit, rare_first=1-freq, rare_token_first=(1-sign(delta)*y)/2, ascending=(1+y)/2,
                           example=sample[f,k,y>=0]))
    return scores


def summary(rows):
    if not rows:
        return dict(n=0)
    return dict(n=len(rows), **{k:round(mean(r[k] for r in rows),4)
                                for k in ('score','rare_first','rare_token_first','ascending')})


def run(reserve, reps):
    rows,sample,excluded = collect(reserve)
    tests = prepare(rows,reserve)
    scores = evaluate(tests,sample)
    called = [r for r in scores if r['predicted']]
    supported = [r for r in scores if min(r['n'])>=3]
    rng = random.Random(522)
    keys = sorted({k for f,k in rows})
    null = [sum(evaluate(tests,sample,{k:rng.choice((-1,1)) for k in keys}))/len(tests)
            for _ in range(reps)]
    observed = mean(r['score'] for r in scores)
    result = dict(all=summary(scores), called=summary(called), both_three=summary(supported),
                  families={f:summary([r for r in scores if r['family']==f])
                            for f in sorted({r['family'] for r in scores})},
                  null=dict(reps=reps, mean=mean(null),sd=stdev(null),
                            ge=sum(x>=observed-1e-10 for x in null)),
                  excluded=sorted(excluded))
    for label,value in [('exceptions',0),('hits',1)]:
        result[label] = sorted([r for r in supported if r['score']==value],
                               key=lambda r:-abs(r['bias'][0]-r['bias'][1]))[:5]
    print(json.dumps(result))
    Path(__file__).with_name('reserve.json' if reserve else 'results.json').write_text(
        json.dumps(result,indent=1)+'\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--reserve',action='store_true')
    parser.add_argument('--reps',type=int,default=999)
    args = parser.parse_args()
    run(args.reserve,args.reps)
