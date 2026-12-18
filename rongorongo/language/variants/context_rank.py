"""Can immediate neighbors distinguish 400 and 600 outside the training family?"""

from collections import Counter
import json
import math
import numpy as np
from scipy.stats import rankdata
from transfer import runs
from variants.object_test import ROOT, SHARED


def triples(ed):
    lines = list(runs(ed))
    excluded = {line for _, line, r in lines if any(x == 522 for x, _, _ in r)}
    for t, line, r in lines:
        if line in excluded:
            continue
        for a, (x, u, _), b in zip(r, r[1:], r[2:]):
            if x in (400, 600):
                yield t, x, (a[0], b[0]), (a[1] == u, b[1] == u)


def scores(train, test, mode):
    n = Counter(x for _, x, _, _ in train)
    counts = Counter((j, v, x) for _, x, p, _ in train for j, v in enumerate(p))
    vocab = len({v for _, _, p, _ in train for v in p}) + 1

    def weight(j, v):
        return math.log((counts[j, v, 400] + 1) / (n[400] + vocab)) - math.log(
            (counts[j, v, 600] + 1) / (n[600] + vocab)
        )

    return [
        sum(
            weight(j, v)
            for j, v in enumerate(p)
            if mode in ("both", ("left", "right")[j], ("across", "inside")[u[j]])
        )
        for _, _, p, u in test
    ]


def assess(test, values, draws=9999):
    rng = np.random.default_rng(4600)
    objects = {}
    null = []
    for t in sorted({a for a, *_ in test}):
        idx = [i for i, row in enumerate(test) if row[0] == t]
        pos = np.array([test[i][1] == 400 for i in idx])
        m = int(pos.sum())
        n = len(idx) - m
        if not m * n:
            continue
        ranks = rankdata([values[i] for i in idx])

        def auc(total):
            return (total - m * (m + 1) / 2) / (m * n)

        objects[t] = dict(counts=[m, n], auc=float(auc(ranks[pos].sum())))
        order = rng.random((draws, len(idx))).argsort(axis=1)[:, :m]
        null.append(auc(ranks[order].sum(axis=1)))
    mean = float(np.mean([v["auc"] for v in objects.values()])) if objects else None
    p = (
        (1 + int((np.mean(null, axis=0) >= mean - 1e-12).sum())) / (draws + 1)
        if null
        else None
    )
    return dict(objects=objects, mean=mean, p=p)


def study(ed):
    data = list(triples(ed))
    train = [r for r in data if r[0] in SHARED]
    seen = {r[2] for r in train}
    result = dict(train=Counter(r[1] for r in train))
    for name, staff in [("isolated", False), ("staff", True)]:
        pool = [r for r in data if r[0] not in SHARED and (r[0] == "I") == staff]
        test = [r for r in pool if r[2] not in seen]
        result[name] = dict(
            pool=len(pool), kept=len(test), counts=Counter(r[0] for r in test)
        )
        for mode in ("both", "left", "right", "across", "inside"):
            result[name][mode] = assess(test, scores(train, test, mode))
    return result


if __name__ == "__main__":
    (ROOT / "rank.json").write_text(
        json.dumps({e: study(e) for e in ("ceipp", "barthel", "fischer")}, indent=2)
        + "\n"
    )
