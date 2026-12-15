from align import *
import string


def slots(x, w):
    l, i, m, j = x[:4]
    return {
        (e, a, b)
        for e, a, t in [("C", l, i), ("R", m, j)]
        for b in range(t - w, t + w + 1)
    }


used = set()
a = []
for o in string.ascii_uppercase:
    for x in matches(o):
        used.update(slots(x, 3))
    a.extend(matches(o, 2))
freq = co.Counter(x[4] for x in a)
t = []
for x in a:
    if (
        x[0][0] in "IHPQGK"
        or x[0] in ["Aa01", "Aa02"]
        or {76, 522, 59} & set(x[4])
        or freq[x[4]] > 1
        or slots(x, 2) & used
    ):
        continue
    t.append(x)
    used.update(slots(x, 2))
for o in sorted({x[0][0] for x in t}) + ["all"]:
    z = [x for x in t if o == "all" or x[0][0] == o]
    print(o, len(z), end=" ")
    for k in [1, 2]:
        p = sum(x[5] for x in z)
        q = sum(x[6][k] for x in z)
        h = sum(x[5] * x[6][k] for x in z)
        print(h, p - h, q - h, round(2 * h / max(1, p + q), 4), end=" / ")
    print()
for x in t:
    print(*x)
