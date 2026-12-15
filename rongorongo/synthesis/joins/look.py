from study import *

r = list(rows())
for i, j in itertools.product(range(3, 6), repeat=2):
    print(i, j)
    for k in range(-5, 6):
        if i == j and k <= 0:
            continue
        hits = [
            (x[0], x[1], y[1], x[i])
            for t, x in enumerate(r)
            if 0 <= t + k < len(r)
            and (y := r[t + k])[0] == x[0]
            and x[i][:1] == y[j][:1]
            and x[i] != (76,)
        ]
        print(k, len(hits), end=" / ")
        if len(hits) > 10:
            print(hits)
    print()
