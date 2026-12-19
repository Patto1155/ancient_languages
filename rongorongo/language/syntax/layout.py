"""Does the mandatory predecessor overlap its host in the drawings?"""

import csv
import itertools
import json
from collections import Counter

from syntax.draw import BASE
from syntax.edges import ROOT


def inspect(ed):
    with (BASE / "index.csv").open() as f:
        rows = [r for r in csv.DictReader(f) if r["edition"] == ed]
    counts = Counter()
    cases = []
    for a, b in itertools.pairwise(rows):
        if (
            a["label"] != b["label"]
            or a["code"] != "22"
            or a["status"] != "numbered"
            or b["status"] != "numbered"
        ):
            continue
        dist = float(b["left"]) - float(a["right"])
        counts["total"] += 1
        counts["overlap"] += int(dist < 0)
        if b["code"] in ("243", "253", "343"):
            cases.append([b["id"], a["raw"], b["raw"], round(dist, 3)])
    return {"counts": counts, "cases": cases}


if __name__ == "__main__":
    (ROOT / "layout.json").write_text(
        json.dumps({ed: inspect(ed) for ed in ["barthel", "fischer"]}, indent=2) + "\n"
    )
