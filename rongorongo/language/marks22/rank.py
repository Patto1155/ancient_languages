"""Exploratory exact reassignments, conditioning on following raw sign."""

import json
from itertools import combinations, product
from marks22.study import ROOT
from marks22.staff_geometry import record, consecutive, is_53x, PIXELS, SIZE
import numpy as np
import csv


def compare(marked, controls, key):
    strata = []
    for raw in sorted({r["raw"][-1] for r in marked}):
        a = [r[key] for r in marked if r["raw"][-1] == raw]
        b = [r[key] for r in controls if r["raw"][-1] == raw]
        if not b:
            continue
        strata.append((sum(a), [sum(p) for p in combinations(a + b, len(a))]))
    if not strata:
        return None
    obs = sum(x for x, _ in strata)
    null = [sum(t) for t in product(*(p for _, p in strata))]
    return dict(
        observed=obs, n=len(null), p=sum(x >= obs - 1e-7 for x in null) / len(null)
    )


def study(ed):
    with (PIXELS / "index.csv").open() as f:
        rows = [r for r in csv.DictReader(f) if r["edition"] == ed and r["item"] == "I"]
    masks = np.memmap(PIXELS / "alpha.u8", dtype="u1", mode="r").reshape(-1, SIZE, SIZE)
    a = [
        record((x, y, z), masks)
        for x, y, z in zip(rows, rows[1:], rows[2:])
        if x["raw"] == "076"
        and y["raw"] == "022h"
        and is_53x(z)
        and consecutive((x, y, z))
    ]
    b = [
        record((x, y), masks)
        for x, y in zip(rows, rows[1:])
        if x["raw"] == "076" and is_53x(y) and consecutive((x, y))
    ]
    out = dict(marked=len(a), controls=len(b))
    for key in ("flank_x_gap", "flank_ink_distance", "left_top_minus_right_top"):
        out[key] = compare(a, b, key)
    return out


if __name__ == "__main__":
    (ROOT / "rank.json").write_text(
        json.dumps({e: study(e) for e in ("barthel", "fischer")}, indent=2) + "\n"
    )
