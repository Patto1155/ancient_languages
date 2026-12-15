import sqlite3, re, csv, random
from collections import Counter, defaultdict
from pathlib import Path

root = Path(__file__).resolve().parents[2]
db = sqlite3.connect(
    (root / "atlas/local/atlas.sqlite").as_uri() + "?mode=ro", uri=True
)
lines = {
    l: re.sub(r"\s", "", s).rstrip("*").split("-")
    for l, s in db.execute("select label,original from lines where edition='ceipp'")
}


def parse(w):
    if not re.fullmatch(r"\d+[a-zA-Z]*(\.\d+[a-zA-Z]*)*", w):
        return ()
    p = tuple(map(int, re.findall(r"\d+", w)))
    return (
        ()
        if 0 in p or 999 in p or (76 in p and (p[-1] != 76 or p.count(76) > 1))
        else p
    )


def get(lines):
    for l, ws in lines.items():
        j = None
        for i, w in enumerate(ws):
            p = parse(w)
            if not p:
                j = None
            elif 76 in p:
                if j != None:
                    yield l, j, i, tuple(map(parse, ws[j : i + 1]))
                j = i


events = list(get(lines))
print(
    len(lines),
    Counter(l[0] for l, j, i, s in events),
    Counter(l[0] for l, j, i, s in events if i - j == 3),
)
I = [e for e in events if e[0][0] == "I" and len(e[3]) == 4]


def score(a, b):
    return (a > b) + 0.5 * (a == b)


def test(l, s):
    h = Counter()
    u = Counter()
    d = Counter()
    for m, ws in lines.items():
        if m[0] != "I" or m == l:
            continue
        for w in ws:
            p = parse(w)
            if p and p[-1] == 76:
                h[p[:-1]] += 1
            elif p:
                u[p] += 1
    for m, j, i, t in I:
        if m != l and t[1:3] != s[1:3] and t[1:3] != s[2:0:-1]:
            d[t[1]] -= 1
            d[t[2]] += 1
    a, b = s[1:3]
    return [
        score(f(b), f(a))
        for f in [
            lambda x: h[x],
            lambda x: u[x],
            lambda x: h[x] / (u[x] + 1),
            lambda x: d[x],
            lambda x: x,
            lambda x: -len(x),
        ]
    ]


old = {
    l: t.split()
    for e, b, o, l, t in csv.reader(open(root / "normalized_lines.tsv"), delimiter="\t")
    if e == "barthel_molecules" and b == "True"
}
out = Path(__file__).parent
with open(out / "slots.tsv", "w") as f:
    print("line start end units host bare ratio role ascending shortLast", file=f)
    for o in "IGT":
        rows = []
        for l, j, i, s in events:
            if l[0] != o or i - j != 3 or s[1] == s[2]:
                continue
            v = test(l, s)
            print(l, j, i, "-".join(lines[l][j : i + 1]), *v, file=f)
            rows.append((s, v, l))
        for name, subset in [
            ("all", rows),
            (
                "attached noncopy",
                [
                    r
                    for r in rows
                    if len(r[0][0]) > 1
                    and len(r[0][-1]) > 1
                    and r[0][0][:-1] != r[0][2]
                ],
            ),
            ("single", [r for r in rows if len(r[0][1]) == len(r[0][2]) == 1]),
        ]:
            groups = defaultdict(list)
            for s, v, l in subset:
                groups[tuple(sorted(s[1:3]))].append(v)
            print(
                o,
                name,
                len(subset),
                list(map(sum, zip(*(v for s, v, l in subset)))),
                len(groups),
                [
                    round(
                        sum(sum(v[k] for v in g) / len(g) for g in groups.values()), 2
                    )
                    for k in range(6)
                ],
            )


def scan(src, d=1):
    for l, ws in src.items():
        for j in range(len(ws)):
            if not 0 <= j + 2 * d < len(ws):
                continue
            a, b, c = [parse(ws[j + k * d]) for k in range(3)]
            if len(a) >= 2 and b and 76 not in b and c and 76 not in c:
                yield l, j, a[-1], a[:-1], b, c


for src in [lines, old]:
    for d in [1, -1]:
        runs = {}
        hits = []
        for l, j, z, a, b, c in scan(src, d):
            if a == c:
                runs[l, j, z] = 1 + runs.get((l, j - 3 * d, z), 0)
            if z == 76:
                hits.append((l, j, a, b, c))
        print("runs", d, [(k, v) for k, v in runs.items() if v >= 2])
        for o in ["I", "G", "other"]:
            h = [r for r in hits if (r[0][0] if r[0][0] in "IG" else "other") == o]
            print(o, len(h), sum(a == c for l, j, a, b, c in h))
random.seed(541)
for strict in [False, True]:
    groups = defaultdict(list)
    for l, j, z, a, b, c in scan(lines):
        if z == 76 and l.startswith("I"):
            groups[l, len(a), len(b), len(c), b if strict else None].append((a, c))
    print(
        "Staff hits",
        [
            (l, j)
            for l, j, z, a, b, c in scan(lines)
            if z == 76 and l.startswith("I") and a == c
        ],
    )
    obs = sum(a == c for g in groups.values() for a, c in g)
    pairs = [tuple(map(list, zip(*g))) for g in groups.values()]
    vals = []
    for _ in range(10000):
        for x, y in pairs:
            random.shuffle(y)
        vals.append(sum(a == c for x, y in pairs for a, c in zip(x, y)))
    print(strict, obs, sum(vals) / len(vals), sum(v >= obs for v in vals))
for r in db.execute(
    "select line,seq,raw,status from marks where line like '%/Gv06' and seq=8"
):
    print(r)
for l, ws in lines.items():
    for j, w in enumerate(ws[:-2]):
        if parse(w)[-1:] == (76,) and len(parse(w)) > 1 and parse(ws[j + 1]) == (200,):
            print(l, j, ws[j : j + 3])
