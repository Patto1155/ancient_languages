"""Check local alternatives, independent opportunities and a conditional shuffle."""

import json
from collections import Counter, defaultdict
from itertools import combinations
from random import Random

from spellings.compare import expand
from syntax.draw import select
from syntax.edges import ROOT
from syntax.slots import event
from transfer import runs
from variants.object_test import family


def overlap(a, b):
    x, y = sorted((expand(a), expand(b)), key=len)
    return bool(set(x) & set(y)), bool(
        x
        and len(x) < len(y)
        and any(y[j : j + len(x)] == x for j in range(len(y) - len(x) + 1))
    )


def simulate(data, draws=9999):
    bank = defaultdict(list)
    keys = defaultdict(list)
    for t, l, r in data:
        codes = [a for a, u, i in r]
        for i in range(2, len(r) - 2):
            k = tuple(codes[i - 2 : i] + codes[i + 1 : i + 3])
            keys[k].append((t, len(bank[t])))
            bank[t].append(codes[i])
    groups = [
        [p for p in combinations(sites, 2) if family(p[0][0]) != family(p[1][0])]
        for sites in keys.values()
    ]
    groups = [g for g in groups if g]

    def count(table):
        total = [0, 0]
        for group in groups:
            z = [
                overlap(table[a][i], table[b][j])
                for (a, i), (b, j) in group
                if table[a][i] != table[b][j]
            ]
            for m in (0, 1):
                total[m] += any(p[m] for p in z)
        return total

    rng = Random(215)
    observed = count(bank)
    counts = [Counter(), Counter()]
    # Only draw assignments for positions used by the statistic.
    indices = defaultdict(set)
    for group in groups:
        for pair in group:
            for t, i in pair:
                indices[t].add(i)
    for _ in range(draws):
        table = {
            t: dict(zip(sorted(idx), rng.sample(bank[t], len(idx))))
            for t, idx in indices.items()
        }
        for m, n in enumerate(count(table)):
            counts[m][n] += 1
    return {"keys": len(groups), "observed": observed, "draws": draws, "null": counts}


def audit(data):
    held = {x: Counter() for x in (205, 215)}
    alternatives = []
    units = []
    for t, l, r in data:
        v = [x for x, u, q in r]
        for i, (x, u, q) in enumerate(r):
            if x == 22 and (
                v[max(0, i - 2) : i] == [4, 64]
                or v[max(0, i - 1) : i] == [670]
                or v[i + 3 : i + 4] == [9]
            ):
                alternatives.append(event(t, l, r, i))
            if i and x == 205 and v[i - 1] == 10:
                units.append([l, q, r[i - 1][1] == u])
            if x in held and l not in ("Bv09", "Na01") and 0 < i < len(r) - 1:
                a, b = v[i - 1], v[i + 1]
                held[x].update(
                    n=1,
                    left=int(a == 22),
                    right=int(b == 381),
                    both=int((a, b) == (22, 381)),
                )
    return {"held": held, "alternatives": alternatives, "units": units}


if __name__ == "__main__":
    data = list(runs())
    calls = json.loads((ROOT / "arms.json").read_text()).split()
    rows = [
        [r["id"], r["raw"], c] for r, c in zip(select("barthel"), calls, strict=True)
    ]
    d = {"arms": rows, "shuffle": simulate(data), **audit(data)}
    (ROOT / "check.json").write_text(json.dumps(d, indent=2) + "\n")
