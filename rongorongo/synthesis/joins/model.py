from study import *

r = list(rows())


def fit(r):
    a, b, c = [
        co.Counter(x[i][:-1] if i == 3 else x[i] for x in r) for i in range(3, 6)
    ]
    return [
        lambda u: a[u],
        lambda u: c[u] - b[u],
        lambda u: c[u],
        lambda u: -b[u],
        lambda u: u[0],
        lambda u: len(u),
    ]


def test(r, t):
    for k in range(6):
        hits = co.Counter()
        for x in t:
            f = fit([y for y in r if y[0] != x[0]])[k]
            v = f(x[5]) - f(x[4])
            hits[(v > 0) - (v < 0)] += 1
        print(k, hits)


test(r, r)
for ed in ["ceipp", "rrtop"]:
    t = list(rows(ed, "T"))
    print(t)
    test(r, t)
for i in range(3, 6):
    print(co.Counter(x[i] for x in r).most_common(24))
