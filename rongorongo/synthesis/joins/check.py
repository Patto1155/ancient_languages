from model import *

for n in range(0, 6):
    t = [x for x in intervals() if len(x[3]) == n]
    print(n, len(t))
    for j in range(n):
        vals = [fit([y for y in r if y[0] != x[0]])[1](x[3][j]) for x in t]
        print(
            j,
            co.Counter((v > 0) - (v < 0) for v in vals),
            sum(vals),
            co.Counter(x[3][j] for x in t).most_common(6),
        )
for obj in "ABCDEFGHIKLMNOPQRSTUVWXYZ":
    print(obj, len(list(rows(item=obj))), end=" ")
print()
print(
    list(lines("rrtop", "T").items())[0][0],
    list(list(lines("rrtop", "T").values())[0].items())[:5],
)
