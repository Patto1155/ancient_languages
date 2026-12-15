from pathlib import Path
import csv, collections as co

D = Path(__file__).parent
r = {}
for l, i, m, j, e, h, t, p, q, s, n in list(
    csv.reader(open(D / "vertices.tsv"), delimiter="\t")
)[1:]:
    r.setdefault((l, i, m, j, int(p), int(q), int(s)), {})[e] = (int(n) > 0, h, t)
for scope in ("all", "restricted"):
    z = co.Counter()
    examples = []
    for (l, i, m, j, p, q, s), v in r.items():
        if len(v) != 2 or (scope == "restricted" and l[0] in "IHQPGK"):
            continue
        b, f = v["barthel"][0], v["fischer"][0]
        z[p == s, b == p, f == p] += 1
        if p != s and b == p and f == s:
            examples.append((l, i, m, j, p, s, v))
    print(scope, z)
    print(examples[:4])
for direction in [True, False]:
    a = [
        (l, i, m, j, p, s, v)
        for (l, i, m, j, p, q, s), v in r.items()
        if len(v) == 2
        and p != s
        and v["barthel"][0] != v["fischer"][0]
        and (v["barthel"][0] == p) == direction
    ]
    print(direction, co.Counter(x[0][0] for x in a), len(set(x[0] for x in a)), a[-1])
