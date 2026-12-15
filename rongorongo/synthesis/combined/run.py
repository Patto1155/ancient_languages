import csv, sys, re, json, collections as co, itertools
from pathlib import Path

D = Path(__file__).resolve().parent
M = D.parent / "joins"
L = M.parent / "echo"
sys.path.insert(0, str(M))
from study import lines, rows, intervals, db, clean


def writer(name, header):
    w = csv.writer(open(D / (name + ".tsv"), "w"), delimiter="\t")
    w.writerow(header.split())
    return w


def read(p):
    return list(csv.reader(open(p), delimiter="\t"))[1:]


for l, skip in [
    ("Aa01", [18, 34, 52, 74, 89, 105]),
    ("Aa02", [16, 33, 51, 67, 83, 101]),
]:
    s = db.execute(
        "select original from lines where edition='ceipp' and label=?", (l,)
    ).fetchone()[0]
    a = list(
        itertools.accumulate(len(re.findall(r"\d+", chunk)) for chunk in s.split()[:-1])
    )
    print(l, "wraps", a, "match", sorted(set(a) & set(skip)))
data = {o: list(intervals(item=o)) for o in "IGT"}
pairs = [x for t in data.values() for x in t if len(x[3]) == 2]
six = {(j,) for j in [11, 71, 70, 530, 532, 90]}
low = {
    (s[0], int(s[1]) + 1): float(s[7])
    for s in [x.split() for x in (L / "slots.tsv").read_text().splitlines()[1:]]
}
med = {(l, int(i)): int(z) for l, i, h, b, e, z in read(M / "staff.tsv") if z}


def vote(v):
    return 0.5 + 0.5 * ((v > 0) - (v < 0))


def test(l, h, b, c):
    a, d, f = co.Counter(), co.Counter(), co.Counter()
    for m, j, _, (p, q), e in pairs:
        if m[0] != "I" or m == l or {p, q} == {b, c}:
            continue
        d[q] += 1
        d[p] -= 1
        if e != (999,):
            a[q] += 1
            a[p] -= 1
    for m, u in staff.items():
        if m != l:
            f.update(z for z in u if z and z[-1] not in [76, 999])
    x, y = vote(a[c] - a[b]), vote(d[c] - d[b])
    asc = 1.0 * (c > b) + 0.5 * (c == b)
    echo = vote(int(c == h[:-1]) - int(b == h[:-1]))
    return [
        x,
        y,
        asc,
        vote(f[b] - f[c]),
        echo,
        x if echo == 0.5 else echo,
        x if {b, c} & six else asc,
        asc if x == 0.5 else x,
    ]


staff = {l: list(map(clean, u.values())) for l, u in lines().items()}
names = "low medium ascending frequent echo overlay sixElseAsc breakTie"
w = writer("pairs", "line unit host B C close six " + names)
res = []
for l, i, h, (b, c), e in pairs:
    v = test(l, h, b, c)
    assert vote(med[l, i]) == v[1]
    if e != (999,) and b != c:
        assert low[l, i] == v[0]
    hot = bool({b, c} & six)
    w.writerow([l, i, h, b, c, e, hot, *v])
    if b != c:
        res.append((l, i, h, b, c, e, hot, v))


def report(n, r):
    r = list(r)
    print(n, len(r), [round(sum(t), 3) for t in zip(*r)])


print(names)
for o in ["I", "G", "T", "Gv06", "Grest", "GT", "GTrest"]:
    for mode in (
        ["common", "cold", "hot", "999", "all", "allcold", "types", "linewins"]
        if o == "I"
        else ["common"]
    ):
        sub = [
            r
            for r in res
            if (
                r[0].startswith(o)
                or o == "Grest"
                and r[0][0] == "G"
                and r[0] != "Gv06"
                or o.startswith("GT")
                and r[0][0] in "GT"
                and (o == "GT" or r[0] != "Gv06")
            )
            and (mode.startswith("all") or (r[5] == (999,)) == (mode == "999"))
            and ("cold" not in mode or not r[6])
            and (mode != "hot" or r[6])
        ]
        if mode in ["types", "linewins"]:
            g = co.defaultdict(list)
            for r in sub:
                g[tuple(sorted(r[3:5])) if mode == "types" else r[0]].append(r[-1])
            v = [[sum(c) / len(c) for c in zip(*rs)] for rs in g.values()]
            if mode == "linewins":
                v = [[vote(t - x[2]) for t in x] for x in v]
        else:
            v = [r[-1] for r in sub]
        report(o + mode, v)
print(
    "changed",
    co.Counter(
        (r[-1][0], r[-1][1])
        for r in res
        if r[0][0] == "I" and r[5] != (999,) and r[-1][0] != r[-1][1]
    ),
)
w = writer(
    "long",
    "line unit host inside close prefix double strippedLow strippedMedium asc firstLastLow firstLastMedium firstLastAsc",
)
for o, t in data.items():
    z = co.Counter()
    v = []
    for l, i, h, b, e in t:
        if len(b) < 2:
            continue
        p = b[0] in [(21,), (22,)]
        q = b[-1] == b[-2]
        z[len(b), p, q] += 1
        a = []
        if len(b) == 3 and p != q:
            a = test(l, h, *b[1:] if p else b[:2])[:3] + test(l, h, b[0], b[-1])[:3]
            v.append(a)
        w.writerow([l, i, h, b, e, p, q, *a])
    print(o, z)
    report("extension", v)


def flat(ed, o):
    return {
        l: [(s, c, u, t) for u, a in us.items() for s, r, c, j, t in a]
        for l, us in lines(ed, o).items()
    }


def bits(a):
    return "".join("1" if x[2] == y[2] else "0" for x, y in zip(a, a[1:]))


def match(a, key):
    n = len(key)
    for l, z in a.items():
        for i in range(len(z) - n + 1):
            if z[i][1] != key[0]:
                continue
            if tuple(x[1] if x[3] == "numbered" else None for x in z[i : i + n]) == key:
                yield l, i + 1, z[i : i + n + 1]


w = writer(
    "recovery",
    "line unit startComponent sequence API startComponent gold raw shifted attach outcome",
)
for o in "IGT":
    ce = flat("ceipp", o)
    api = flat("rrtop", o)
    counts = co.Counter()
    sc = []
    for l, i, h, b, c, e, hot, v in res:
        if l[0] != o or e == (999,):
            continue
        key = h + b + c + e
        a = [x for x in ce[l] if i <= x[2] <= i + 3]
        assert tuple(x[1] for x in a) == key
        r = list(match(api, key))
        why = "ok"
        if len(r) != 1:
            why = "absent" if not r else "multiple"
        elif len(r[0][2]) == len(key) or r[0][2][-1][3] != "numbered":
            why = "endOrUnclear"
        counts[why] += 1
        fields = [""] * 6
        if why == "ok":
            m, j, z = r[0]
            g = bits(a)
            t = bits(z)
            b0 = "".join(str(int(x == 76)) for x in key[1:])
            fields = [m, j, g, t[:-1], t[1:], b0]
            sc.append(
                [int(g == y) for y in fields[3:]]
                + [v[0], v[5], v[2]]
                + [v[k] * (g == y) for y in fields[3:] for k in [0, 5, 2]]
            )
        w.writerow([l, i, a[0][0], key, *fields, why])
    print(o, counts)
    report("exact and joint", sc)
    for k in [
        (28, 76, 11, 76),
        (27, 76, 664, 76, 90, 76),
        (27, 76, 664, 720, 90, 76),
        (4, 522, 700, 600, 59),
    ]:
        for ed in ["ceipp", "rrtop"]:
            for l, j, z in match(flat(ed, o), k):
                print(k, ed, l, j, bits(z), [x[3] for x in z])
C = flat("ceipp", "C")
segments = [
    [(l, x) for l, a, b in span for x in C[l][a - 1 : b]]
    for span in [
        [("Ca06", 33, 36)],
        [("Ca07", 1, 6)],
        [("Ca07", 15, 19)],
        [("Ca07", 28, 33)],
        [("Ca07", 42, 43), ("Ca08", 1, 3)],
        [("Ca08", 12, 15)],
        [("Ca08", 24, 29)],
    ]
]
profiles = {}
for name, fn in [
    ("40", lambda a: sum(x[1] == 40 for l, x in a)),
    ("plus", lambda a: sum(x[1] in (40, 143, 152) for l, x in a)),
    ("units", lambda a: len({(l, x[2]) for l, x in a})),
    ("all", len),
]:
    a = list(map(fn, segments))
    profiles[name] = [a[0], a[1], sum(a[2:4]), a[4], sum(a[5:])]
    print(name, a, profiles[name])
w = writer("oral", "list mask profile " + " ".join(profiles))
for l, s in json.load(open("rongorongo/mamari/kore.json")).items():
    m = re.fullmatch("(0*)(1+)(0+)(1+)(0*)", s)
    p = list(map(len, m.groups())) if m else []
    d = [sum(abs(a - b) for a, b in zip(p, t)) if p else "" for t in profiles.values()]
    if l.startswith("RPN"):
        print(l, p, d)
    w.writerow([l, s, p, *d])


def profile(d):
    pts = []
    for cmd, s in re.findall("([MLC])([^MLCzZ]*)", d):
        a = list(
            map(float, re.findall(r"[-+]?(?:\d*\.\d+|\d+\.?\d*)(?:[Ee][+-]?\d+)?", s))
        )
        k = 6 if cmd == "C" else 2
        assert len(a) % k == 0
        for i in range(0, len(a), k):
            p = [tuple(a[j : j + 2]) for j in range(i, i + k, 2)]
            if cmd != "M" or i:
                for t in range(101):
                    r = t / 100
                    vs = [last] + p
                    while len(vs) > 1:
                        vs = [
                            tuple(x * (1 - r) + y * r for x, y in zip(left, right))
                            for left, right in zip(vs, vs[1:])
                        ]
                    pts.append(vs[0])
            last = p[-1]
            pts.append(last)
    lo = min(y for x, y in pts)
    hi = max(y for x, y in pts)
    bins = [[] for i in range(20)]
    for x, y in pts:
        bins[min(19, int(20 * (y - lo) / (hi - lo)))].append(x)
    widths = [max(b) - min(b) if b else 0 for b in bins]
    return [v / max(widths) for v in widths]


def sq(a, b):
    return sum((x - y) ** 2 for x, y in zip(a, b))


def sse(p):
    return sum(sq(a, b) for a, b in itertools.combinations(p, 2)) / len(p)


w = writer("shapes", "edition code line component nearestIndex meanDistance widths")
for ed in ["barthel", "fischer"]:
    for c in [711, 8, 78, 40]:
        z = list(
            db.execute(
                "select line,seq,drawing from marks where line in (?,?,?) and code=? order by line,seq",
                tuple(ed + "/Ca0" + str(i) for i in [6, 7, 8]) + (c,),
            )
        )
        if c in [8, 78]:
            z = [
                (l, i, d)
                for l, i, d in z
                if db.execute(
                    "select code from marks where line=? and seq=?",
                    (l, i + (2 if c == 8 else 1)),
                ).fetchone()
                == (711,)
            ]
        p = [profile(d) for l, i, d in z]
        nn = []
        md = []
        for j, (l, i, d) in enumerate(z):
            near = min((sq(p[j], a), t) for t, a in enumerate(p) if t != j)[1]
            nn.append(near)
            md.append(sum(sq(p[j], a) for a in p) / (len(p) - 1))
            w.writerow([ed, c, l, i, near + 1, md[-1], p[j]])
        if c == 40:
            print(
                ed,
                c,
                len(p),
                "outlier rank 11th",
                sorted(md, reverse=True).index(md[10]) + 1,
                z[10][:2],
                z[md.index(max(md))][:2],
            )
            continue
        print(
            ed,
            c,
            len(p),
            [round(sse(p[:j]) + sse(p[j:]), 3) for j in range(2, len(p) - 1)],
            sum((j < 3) == (v < 3) for j, v in enumerate(nn)),
            nn,
        )
# post hoc sensitivity
w = None
shape = read(D / "shapes.tsv")
for ed in ["barthel", "fischer"]:

    def by(c):
        return [json.loads(r[-1]) for r in shape if r[:2] == [ed, str(c)]]

    p = by(711)
    for c in [711, 8, 78]:
        p = by(c)
        print(
            ed,
            c,
            "between direct and reflected",
            *[
                round(sum(sq(a, b[::step]) for a in p[:3] for b in p[3:]) / 12, 3)
                for step in [1, -1]
            ],
        )
    p = by(40)
    for metric in [lambda x, y: sum(abs(a - b) for a, b in zip(x, y)), sq]:
        means = [sum(metric(a, b) for b in p) / 25 for a in p]
        print(
            ed,
            "40 mean at 11, next highest",
            means[10],
            max(means[:10] + means[11:]),
            "nearest",
            min((metric(p[10], a), i + 1) for i, a in enumerate(p) if i != 10),
        )
    print(
        ed,
        "context",
        list(
            db.execute(
                "select seq,raw,status from marks where line=? and seq between ? and ?",
                (
                    ed + "/Ca07",
                    17 if ed == "barthel" else 19,
                    22 if ed == "barthel" else 24,
                ),
            )
        ),
    )
# cluster frequent signals
for key in sorted(six):
    subset = [r[-1] for r in res if r[0][0] == "I" and r[5] != (999,) and key in r[3:5]]
    report(key, subset)
for l, i, h, b, e in data["I"]:
    if len(b) == 2 and b[0] == b[1]:
        print("repeat", l, i, h, b, e)
early = {(530,), (532,)}


def simple(b, c):
    return vote(int(b in early) - int(c in early) + int(c == (90,)) - int(b == (90,)))


for o in "IGT":
    for scope in ["76", "999", "extended", "other"]:
        group = co.defaultdict(list)
        for l, i, h, b, e in data[o]:
            if len(b) < 2:
                continue
            s = (
                ("76" if e != (999,) else "999")
                if len(b) == 2
                else "extended"
                if len(b) == 3 and (b[0] in [(21,), (22,)]) != (b[-1] == b[-2])
                else "other"
            )
            if scope != s:
                continue
            a, c = b[int(s == "extended" and b[0] in [(21,), (22,)])], b[-1]
            if a == c:
                continue
            t = simple(a, c)
            if t == 0.5:
                continue
            group[tuple(sorted((a, c)))].append((t, float(c > a)))
            if scope != "76":
                print("simple", l, i, a, c, t)
        report(o + scope + " simple", [v for vs in group.values() for v in vs])
        report(
            "distinct", [[sum(t) / len(t) for t in zip(*vs)] for vs in group.values()]
        )
print("passage")
for e, s, o, l, body in csv.reader(
    open("rongorongo/normalized_lines.tsv"), delimiter="\t"
):
    if e != "barthel_molecules" or s != "True":
        continue
    seq = [
        (
            i + 1,
            int(re.match(r"\d+", x)[0])
            if re.match(r"\d+", x) and ":" not in u
            else None,
        )
        for i, u in enumerate(body.split())
        for x in u.split(".")
    ]
    for j in range(len(seq) - 4):
        k = tuple(c for i, c in seq[j : j + 5])
        if k[:2] == (4, 522):
            print(l, seq[j : j + 5])
            for ed in ["ceipp", "rrtop"]:
                for m, i, z in match(flat(ed, o), k):
                    print(ed, m, i, bits(z))
w = writer(
    "direction",
    "line unit sign previous next left76 right76or999 expected observed covered",
)
for o in "IGT":
    groups = co.Counter()
    inside = {
        (l, i + j + 1)
        for l, i, h, b, e in data[o]
        if len(b) >= 2
        for j in range(len(b))
    }
    for l, us in lines(item=o).items():
        a = [()] + list(map(clean, us.values())) + [()]
        for i, x in enumerate(a):
            if x not in early | {(90,)}:
                continue
            p, q = a[i - 1], a[i + 1]
            lef = p[-1:] == (76,) or p in [(21,), (22,)] and a[i - 2][-1:] == (76,)
            right = q[-1:] in [(76,), (999,)]
            known = bool(p and q and not (p in [(21,), (22,)] and not a[i - 2]))
            covered = (l, i) in inside
            status = (
                "unknown"
                if not known
                else "both"
                if lef and right
                else "neither"
                if not lef and not right
                else "hit"
                if lef == (x in early)
                else "miss"
            )
            groups[covered, status] += 1
            w.writerow(
                [
                    l,
                    i,
                    x,
                    p,
                    q,
                    lef,
                    right,
                    "left" if x in early else "right",
                    status,
                    covered,
                ]
            )
    print("direction", o, groups)
for l, i, m, j, e, h, t, p, q, s, n in read(M / "vertices.tsv"):
    if (l, int(i)) in [
        ("Ev06", 17),
        ("Bv12", 19),
        ("Gr02", 31),
        ("Ra05", 14),
        ("Hv12", 49),
        ("Kr03", 13),
    ]:
        print("join", l, i, m, j, e, h, t, p, q, s, n)
for scope in ["common", "cold", "long"]:
    rr = []
    seen = {tuple(sorted(r[3:5])) for r in res if r[0][0] == "I" and r[5] != (999,)}
    for l, i, h, b, e in data["I"]:
        if scope == "long":
            if len(b) != 3 or (b[0] in [(21,), (22,)]) == (b[-1] == b[-2]):
                continue
            a, c = b[1:] if b[0] in [(21,), (22,)] else b[:2]
            if tuple(sorted((a, c))) in seen:
                continue
        else:
            if len(b) != 2 or b[0] == b[1] or e == (999,):
                continue
            a, c = b
            if scope == "cold" and simple(a, c) != 0.5:
                continue
        t = test(l, h, a, c)
        s = simple(a, c)
        rr.append(t[:4] + [s, t[2] if s == 0.5 else s])
    report("three " + scope, rr)
