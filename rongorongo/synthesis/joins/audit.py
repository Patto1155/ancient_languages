from align import *
from pathlib import Path
import json, hashlib, re, string

D = Path(__file__).parent
base = Path("rongorongo/atlas/local")
raw = (base / "corpus.json").read_bytes()
assert (
    hashlib.sha256(raw).hexdigest()
    == "69ae8b0de9c75dce2ffab4b32de20dcccc243099ebea9b8bfc51c8552cd2a8b3"
)
for t in json.loads(raw)["tablets"]:
    us = lines("rrtop", t["code"])
    for l in t["lines"]:
        key = t["code"] + l["side"] + str(l["line"]).zfill(2)
        assert [[m[1] for m in a] for a in us.get(key, {}).values()] == [
            x["ligature_glyphs"] or [x["rendering"] or x["glyph"] or "_"]
            for x in l["occurrences"]
        ]


def stats(data, w=3):
    data = list(data)
    print(len(data), end=" ")
    for k in range(-2, 3):
        a, b, c = [
            sum(r[-2] == x and r[-1][w - 1 + k] == y for r in data)
            for x, y in [(1, 1), (1, 0), (0, 1)]
        ]
        print((a, b, c, round(2 * a / max(1, 2 * a + b + c), 4)), end=" ")
    print()


def uniq(z):
    f = co.Counter(x[4] for x in z)
    return [x for x in z if f[x[4]] == 1]


z = [x for o in string.ascii_uppercase for x in matches(o)]
with (D / "joins.tsv").open("w") as f:
    print(
        "CEIPP\tcomponent\tAPI\tcomponent\twindow\tCEIPP_before_center\tAPI_six_edges",
        file=f,
    )
    for l, i, m, j, k, p, q in z:
        print(
            l,
            i,
            m,
            j,
            *[" ".join(map(str, k)), p, "".join(map(str, q))],
            sep="\t",
            file=f,
        )
print("all")
stats(z)
print("Staff")
stats(x for x in z if x[0][0] == "I")


def keep(x):
    return (
        x[0][0] not in "IH PQGK".replace(" ", "")
        and x[0] not in ["Aa01", "Aa02"]
        and 76 not in x[4]
        and not set(x[4]) & {522, 59}
    )


v = [x for x in uniq(z) if keep(x)]
print("restricted")
stats(v)


# greedy nonoverlap in both witnesses
def thin(v):
    used = set()
    for x in v:
        l, i, m, j = x[:4]
        slots = {
            (ed, line, p)
            for ed, line, pos in [("C", l, i), ("R", m, j)]
            for p in range(pos - 3, pos + 4)
        }
        if not slots & used:
            yield x
            used.update(slots)


print("thin")
stats(thin(v))
print("residual", [(x[0], x[1], x[2], x[3]) for x in v if x[5] != x[6][3]][:6])
for ed in ["ceipp", "rrtop", "rongopy"]:
    a = [
        (l, list(u.values()))
        for o in string.ascii_uppercase
        for l, u in lines(ed, o).items()
        if len(u) > 5
    ]
    print(
        ed, len(a), [sum(len(z[i]) > 1 for l, z in a) for i in [0, 1, 2, 3, -3, -2, -1]]
    )
    if ed == "rrtop":
        print([l for l, z in a if len(z[0]) > 1])


# independent code path. Strict rongopy whole molecules with dot only. Numerical regex, blocked units occupy one sentinel.
def windows(stream):
    d = co.defaultdict(list)
    for name, units in stream:
        a = [(v, j > 0) for u in units for j, v in enumerate(u)]
        for i in range(3, len(a) - 3):
            k = tuple(x for x, b in a[i - 3 : i + 4])
            if all(k):
                d[k].append((name, i + 1, tuple(int(b) for x, b in a[i - 2 : i + 4])))
    return d


def num(s):
    return int(re.match("[0-9]+", s)[0]) if re.match("[0-9]+", s) else 0


def normalized():
    for e, s, o, l, body in list(
        csv.reader(open("rongorongo/normalized_lines.tsv"), delimiter="\t")
    )[1:]:
        if e == "barthel_molecules" and s == "True":
            yield (
                l,
                [
                    list(map(num, u.split(".")))
                    if re.fullmatch(r"[0-9a-zA-Z.]+", u)
                    else [0]
                    for u in body.split()
                ],
            )


def api():
    for t in json.loads(raw)["tablets"]:
        for l in t["lines"]:
            yield (
                t["code"] + l["side"] + str(l["line"]),
                [
                    [0]
                    if "uncertain" in x["modifiers"]
                    else [
                        num(g or "")
                        for g in x["ligature_glyphs"] or [x["rendering"] or x["glyph"]]
                    ]
                    for x in l["occurrences"]
                ],
            )


a, b = windows(normalized()), windows(api())
u = [
    (l, i, m, j, k, p[2], q)
    for k in a.keys() & b.keys()
    if len(a[k]) == len(b[k]) == 1
    for l, i, p in a[k]
    for m, j, q in b[k]
    if l[0] == m[0]
]
print("direct")
stats(u)
print(
    "exact five recoverable edges",
    sum(
        all(p[t] == b[k][0][2][t + 1] for t in range(5))
        for l, i, m, j, k, _, q in u
        for p in [a[k][0][2]]
    ),
)
