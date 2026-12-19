"""Scan conditional on every current-code position and line predecessor counts."""

import itertools
import json
from collections import Counter, defaultdict

import numpy as np

from spellings.compare import expand
from syntax.edges import ROOT
from transfer import runs
from variants.object_test import family


def test(data, split, draws=9999):
    positions = defaultdict(list)
    families = defaultdict(set)
    groups = defaultdict(list)
    prev = []
    for t, l, r in data:
        for (a, u, _), (b, v, _) in itertools.pairwise(r):
            groups[l, split and u == v].append(len(prev))
            prev.append(a)
            if expand(b):
                positions[b].append(len(prev) - 1)
                families[b].add(family(t))
    eligible = {
        k: v for k, v in positions.items() if len(v) >= 10 and len(families[k]) >= 3
    }
    values = np.array(prev, dtype=np.int32)
    rng = np.random.default_rng(243)
    dist = Counter()
    for j in range(0, draws, 250):
        n = min(draws - j, 250)
        table = np.tile(values, (n, 1))
        for idx in groups.values():
            table[:, idx] = rng.permuted(table[:, idx], axis=1)
        fixed = np.zeros(n, dtype=int)
        for idx in eligible.values():
            fixed += np.all(table[:, idx] == table[:, idx[:1]], axis=1)
        dist.update(fixed.tolist())
    return {"eligible": len(eligible), "fixed_count_distribution": dist}


if __name__ == "__main__":
    data = list(runs())
    same = [
        (l, i, x, r[j - 1][0])
        for t, l, r in data
        for j, (x, u, i) in enumerate(r)
        if j and expand(x) == expand(243)
    ]
    d = {
        "same_expansion": same,
        "line": test(data, False),
        "line_unit": test(data, True),
    }
    (ROOT / "null243.json").write_text(json.dumps(d, indent=2) + "\n")
