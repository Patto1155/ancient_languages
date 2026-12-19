"""Conditional census of small 22 neighbors. Run from language."""

from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations, product, groupby
from math import comb
from pathlib import Path
import json
from marks22.study import records, valid
from variants.object_test import MAP, family


def candidates(ed, mode):
    by = defaultdict(list)
    for l, group in groupby(records(ed), key=lambda r: r["label"]):
        g = list(group)
        for a, b, c in zip(g, g[1:], g[2:]):
            if not (
                b["code"] == 22
                and all(map(valid, (a, b, c)))
                and c["seq"] == a["seq"] + 2
            ):
                continue
            x, y = a["code"], c["code"]
            if mode != "number":
                x = MAP.get(x, [f"b{x}"])[0 if mode == "first" else -1]
                y = MAP.get(y, [f"b{y}"])[0]
                if mode == "known" and "h999" in (x, y):
                    continue
            by[b["item"]].append((l, b["seq"], x, y, b["raw"].lstrip("0") == "22h"))
    return by


def similarity(rows, j):
    return Fraction(
        sum(comb(v, 2) for v in Counter(r[j] for r in rows).values()),
        comb(len(rows), 2),
    )


def score(rows):
    return similarity(rows, 2) - similarity(rows, 3)


def distribution(rows, line):
    strata = [list(g) for _, g in groupby(rows, key=lambda r: r[0])] if line else [rows]
    options = [combinations(s, sum(r[4] for r in s)) for s in strata]
    return Counter(score(sum(p, ())) for p in product(*options))


def combine(groups):
    counts = Counter({Fraction(): 1})
    target = Fraction()
    for observed, dist in groups:
        target += observed
        nxt = Counter()
        for u, n in counts.items():
            for v, m in dist.items():
                nxt[u + v] += n * m
        counts = nxt
    if not groups:
        return None
    total = sum(counts.values())
    return dict(
        effect=float(target / len(groups)),
        assignments=total,
        varying=sum(len(d) > 1 for _, d in groups),
        tail=sum(n for v, n in counts.items() if v >= target) / total,
    )


def study(ed, mode):
    cases = candidates(ed, mode)
    out = {}
    dists = {}
    for item, rows in cases.items():
        obs = [r for r in rows if r[4]]
        if not obs:
            continue
        out[item] = dict(
            pool=len(rows),
            marks=obs,
            lines=len(set(r[0] for r in obs)),
            contexts=len(set(r[2:4] for r in obs)),
        )
        if len(obs) < 2:
            continue
        dists[item] = []
        for line in [False, True]:
            d = distribution(rows, line)
            dists[item].append((score(obs), d))
        out[item].update(
            left=float(similarity(obs, 2)), right=float(similarity(obs, 3))
        )
    tests = {}
    for exclude in ("", "I", "Q", "IQ"):
        tests["exclude_" + exclude] = [
            combine([d[j] for t, d in dists.items() if t not in exclude])
            for j in (0, 1)
        ]
    shared = [
        (
            t,
            u,
            sorted(
                set(a[2] for a in out[t]["marks"]) & set(a[2] for a in out[u]["marks"])
            ),
        )
        for t, u in combinations(out, 2)
        if family(t) != family(u)
    ]
    return dict(objects=out, tests=tests, cross_family_left=[p for p in shared if p[2]])


if __name__ == "__main__":
    results = {
        e: {m: study(e, m) for m in ("number", "nearest", "first", "known")}
        for e in ("barthel", "fischer", "ceipp")
    }
    Path(__file__).with_name("results.json").write_text(
        json.dumps(results, indent=2) + "\n"
    )
