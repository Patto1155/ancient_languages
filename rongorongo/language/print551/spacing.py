"""Within-line comparisons of space around 551 in the vector editions."""

import csv
import json

from class551.panel import BASE
from marks22.staff_geometry import box
from print551.score import ROOT


def measure(left, target, right):
    a, b, c = map(box, (left, target, right))
    height = (a[3] - a[1] + c[3] - c[1]) / 2
    opening = c[0] - a[2]
    return {
        k: round(float(v), 4)
        for k, v in {
            "opening": opening,
            "normalized": opening / height,
            "centers": (c[0] + c[2] - a[0] - a[2]) / (2 * height),
            "aspect": (b[2] - b[0]) / (b[3] - b[1]),
        }.items()
    }


def sample(ed):
    keys = json.loads((ROOT.parent / "class551/shape.json").read_text())[ed]
    with (BASE / "index.csv").open() as f:
        rows = [r for r in csv.DictReader(f) if r["edition"] == ed]
    byid = {r["id"]: i for i, r in enumerate(rows)}
    out = []
    for key in keys:
        i = byid[key["id"]]
        a, b, c = rows[i - 1 : i + 2]
        ok = all(
            r["label"] == b["label"]
            and r["status"] == "numbered"
            and int(r["seq"]) == int(b["seq"]) + j
            for j, r in enumerate([a, b, c], -1)
        )
        out.append(
            {
                "site": key["id"],
                "line": b["label"],
                "points": "T" if key["class"] == "NT" else "R",
                "flanks": [a["raw"], c["raw"]] if ok else None,
                "values": measure(a, b, c) if ok else None,
            }
        )
    wins = {}
    for k in ("normalized", "opening", "centers", "aspect"):
        r, t = [
            [v["values"][k] for v in out if v["points"] == p and v["values"]]
            for p in "RT"
        ]
        wins[k] = [sum(x > y for x in r for y in t), len(r) * len(t)]
    return {"sites": out, "R_greater": wins}


if __name__ == "__main__":
    (ROOT / "spacing.json").write_text(
        json.dumps({ed: sample(ed) for ed in ("barthel", "fischer")}, indent=2) + "\n"
    )
