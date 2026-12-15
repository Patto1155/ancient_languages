from study import *
from pathlib import Path

D = Path(__file__).parent
r = list(rows())


def pair(x):
    return tuple(sorted((x[4], x[5])))


def score(x):
    d = co.Counter()
    for y in r:
        if x[0] != y[0] and pair(x) != pair(y):
            d[y[5]] += 1
            d[y[4]] -= 1
    return d[x[5]] - d[x[4]]


def sign(v):
    return int(v > 0) - int(v < 0)


def test(t):
    print(
        len(t),
        co.Counter(sign(score(x)) for x in t),
        co.Counter(sign(x[5][0] - x[4][0]) for x in t),
    )


with (D / "staff.tsv").open("w") as f:
    print("line\tstart_unit\topening\tinside\tstop\torder_score", file=f)
    for o in "ITG":
        for l, u, a, b, e in intervals(item=o):
            print(
                l,
                u,
                a,
                b,
                e,
                score((l, u, None, a, b[0], b[-1])) if len(b) >= 2 else "",
                sep="\t",
                file=f,
            )
        print(o)
        test(list(rows(item=o)))
test([x for x in r if sum(pair(x) == pair(y) for y in r) == 1])
test([x for x in r if not x[6]])
test([x for x in r if x[6]])
test([x for x in r if not {x[4], x[5]} & {(11,), (71,), (70,), (530,), (532,), (90,)}])
t = [(l, u, None, a, b[0], b[-1]) for l, u, a, b, e in intervals() if len(b) == 3]
test(t)
for n in [2, 3]:
    a = [b for l, u, x, b, e in intervals() if len(b) == n]
    print(
        n,
        len(a),
        sum(b[0] in [(21,), (22,)] for b in a),
        sum(b[-2] == b[-1] for b in a),
        sum(b[0] == b[1] for b in a),
    )
