from study import *


def index(ed, obj, w):
    D = co.defaultdict(list)
    for l, us in lines(ed, obj).items():
        z = [m + (u,) for u, a in us.items() for m in a]
        for i in range(w, len(z) - w):
            a = z[i - w : i + w + 1]
            if all(m[4] == "numbered" for m in a):
                D[tuple(m[2] for m in a)].append(
                    (l, z[i][0], tuple(int(m[5] == n[5]) for m, n in zip(a, a[1:])))
                )
    return D


def matches(obj, w=3):
    a, b = [index(e, obj, w) for e in ["ceipp", "rrtop"]]
    for key, x in a.items():
        if len(x) == len(b[key]) == 1:
            (l, i, p), (m, j, q) = x[0], b[key][0]
            yield l, i, m, j, key, p[w - 1], q


def report(data, w=3):
    data = list(data)
    print(len(data), sum(r[-2] for r in data), end=" ")
    for k in range(-2, 3):
        a, b, c = [
            sum(r[-2] == x and r[-1][w - 1 + k] == y for r in data)
            for x, y in [(1, 1), (1, 0), (0, 1)]
        ]
        print(round(2 * a / max(1, 2 * a + b + c), 3), end=" ")
    print()


if __name__ == "__main__":
    for o in "ABCDEFGHIJKLMNOPQRSTUVWXYZ":
        z = list(matches(o))
        if z:
            print(o, end=" ")
            report(z)
        if o == "I":
            for l in lines():
                print(l, end=" ")
                report(x for x in z if x[0] == l)
            print("no76")
            report(x for x in z if 76 not in x[4])
