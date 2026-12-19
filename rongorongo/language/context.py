"""Masked 522 construction. See context.md."""

from itertools import groupby
import json, random
from pathlib import Path
from transfer import runs


def find(r, reverse=False):
    c = [a for a, u, k in r]
    anchor = [700, 522, 4] if reverse else [4, 522, 700]
    for i in range(len(c) - 3):
        if c[i : i + 3] != anchor:
            continue
        for j in range(i + 3, min(i + 7, len(c))):
            if c[j] == 59:
                yield i, j


def groups(r):
    return [list(g) for _, g in groupby(r, key=lambda x: x[1])]


def study():
    data = [
        (a, l, r)
        for a, l, r in runs()
        if a != "I" and len(r) >= 4 and {4, 522, 700, 59} <= {x for x, u, k in r}
    ]
    obs = []
    for a, l, r in data:
        for rev in [False, True]:
            for i, j in find(r, rev):
                obs.append(
                    dict(
                        line=l,
                        seq=r[i][2],
                        reverse=rev,
                        slot=[x for x, u, k in r[i + 3 : j]],
                        units=[u for x, u, k in r[i : j + 1]],
                        left=[x for x, u, k in r[max(0, i - 3) : i]],
                        right=[x for x, u, k in r[j + 1 : j + 4]],
                        next_fragment=[x for x, u, k in groups(r[j + 1 :])[0]]
                        if j + 1 < len(r)
                        else [],
                        anchors=sum(
                            r[t][0] == 4 and r[t + 1][0] == 522 and r[t + 2][0] == 700
                            for t in range(len(r) - 2)
                        ),
                    )
                )
    rng = random.Random(522)
    null = []
    for _ in range(999):
        hit = set()
        for a, l, r in data:
            g = groups(r)
            if len(g) > 2:
                g[1:-1] = rng.sample(g[1:-1], len(g) - 2)
            if any(j - i == 4 for i, j in find([x for row in g for x in row])):
                hit.add(a)
        null.append(len(hit))
    return dict(observed=obs, null=sorted(null), seed=522)


if __name__ == "__main__":
    Path("context.json").write_text(json.dumps(study(), indent=1) + "\n")
