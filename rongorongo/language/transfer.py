"""Retrospective transfer. See DESIGN.md."""
import json
import math
import sqlite3
from collections import Counter, defaultdict
from statistics import mean

from scipy.stats import binomtest
from phrase_grammar import ATLAS_DB, GRAPHEME_MAP, LANG_DIR


def runs(edition="ceipp"):
    with sqlite3.connect(f"file:{ATLAS_DB}?mode=ro", uri=True) as db:
        rows = db.execute("""SELECT item,label,seq,unit,code,status FROM lines
            JOIN marks ON lines.id=marks.line WHERE edition=? ORDER BY item,label,seq""", (edition,))
        prev = None
        run = []
        for item, label, seq, unit, code, status in rows:
            good = status == "numbered" and code not in (None, 0, 999)
            if not good or prev != (item, label):
                if run:
                    yield prev[0], prev[1], run
                run = []
            if good:
                run.append((code, unit, seq))
            prev = item, label
        if run:
            yield item, label, run


def summary(values):
    wins = sum(x > 0 for x in values.values())
    n = sum(x != 0 for x in values.values())
    p = binomtest(wins, n, alternative="greater").pvalue if n else 1
    return dict(objects=values, wins=wins, nonzero=n, mean=mean(values.values()) if values else None,
                p=p, adjusted=min(1, 2*p))


def predict(data, train, novel=True, separate=False):
    freq = Counter()
    pairs = Counter()
    triples = defaultdict(set)
    for item, _, r in data:
        if item == "I":
            continue
        if item in train:
            freq.update(x for x, _, _ in r)
            pairs.update((a[0], b[0]) for a,b in zip(r,r[1:]) if not separate or a[1]!=b[1])
        triples[item].update((a[0],x[0],b[0]) for a,x,b in zip(r,r[1:],r[2:])
                             if not separate or len({a[1],x[1],b[1]})==3)
    seen = set().union(*(triples[t] for t in train))
    pool = {t: s-seen if novel else s for t,s in triples.items() if t not in train}
    result = {"n": {t:len(s) for t,s in pool.items()}}
    for i, name in enumerate(("left","right")):
        total = Counter()
        for pair,n in pairs.items():
            total[pair[i]] += n

        def gain(triple):
            base = (freq[triple[1]]+1)/(freq.total()+1001)
            count = pairs[triple[i:i+2]]
            return math.log2((count+10*base)/((total[triple[2*i]]+10)*base))

        result[name] = summary({t:mean(map(gain,sorted(s))) for t,s in pool.items() if s})
    return result


def prefixes(data, train):
    mapping = {e["code"]:e["graphemes"] for e in json.loads(GRAPHEME_MAP.read_text())["tier1"]}
    out = {}
    for target in ("h200","h4"):
        counts = defaultdict(Counter)
        for item, _, r in data:
            if item == "I":
                continue
            s = [(g,u,k) for c,u,k in r for g in mapping.get(c,[f"b{c}"])]
            for (a,u,k),(b,v,j) in zip(s,s[1:]):
                if {a,b} == {target,"h6"}:
                    kind = "internal" if k==j else "joined" if u==v else "across"
                    counts[item][kind+("+" if a==target else "-")] += 1
        out[target] = dict(counts=counts, test=summary({
            t:c["across+"]-c["across-"] for t,c in counts.items() if t not in train}))
    return out


def main():
    with sqlite3.connect(f"file:{ATLAS_DB}?mode=ro",uri=True) as db:
        train = {r[0] for r in db.execute("SELECT item FROM parallel_families WHERE split_role='shared_parallel_cluster'")}
    data = list(runs())
    result = dict(train=sorted(train), novel=predict(data,train), repeats=predict(data,train,False),
                  separate=predict(data,train,separate=True), barthel=predict(list(runs("barthel")),train),
                  prefixes=prefixes(data,train))
    (LANG_DIR/"transfer.json").write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")


if __name__ == "__main__":
    main()
