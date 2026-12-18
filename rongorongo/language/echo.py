"""Catalogue covariation, not a numerical reading."""

import json
from collections import defaultdict
from pathlib import Path
from transfer import runs


def study(ed):
    rows = []
    strict = []
    frames = defaultdict(list)
    for a, l, r in runs(ed):
        if a == "I":
            continue
        c = [x for x, u, k in r]
        for i, (x, u, k) in enumerate(r):
            if x in (400, 600) and a not in "ABEGHKPQR" and i >= 2 and i + 2 < len(r):
                frames[tuple(c[i - 2 : i] + c[i + 1 : i + 3])].append((a, l, k, x))
            if x in (400, 600, 405, 605) and c[i + 1 : i + 2] == [4]:
                rows.append((a, l, k, c[i : i + 3]))
            if c[i : i + 3] == [4, 522, 700] and i >= 3 and i + 3 < len(c):
                strict.append((l, k, c[i - 3 : i + 4]))
    return dict(
        rows=rows,
        strict=strict,
        switches=[
            [key, v]
            for key, v in frames.items()
            if len({p[0] for p in v}) > 1 and len({p[-1] for p in v}) > 1
        ],
    )


if __name__ == "__main__":
    Path("echo.json").write_text(
        json.dumps(
            {e: study(e) for e in ["ceipp", "barthel", "fischer", "rrtop", "rongopy"]},
            indent=1,
        )
        + "\n"
    )
