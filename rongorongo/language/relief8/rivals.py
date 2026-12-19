"""Post-hoc test of the one-class, one-visible-motif assumption."""

import csv
import json
from pathlib import Path

from spellings.cover import covers
from transfer import ATLAS_DB

ROOT = Path(__file__).parent


def compare(models, votes):
    return [
        {
            "model": m,
            "conflicts": [
                site for site, code, present in votes if (code in m) != present
            ],
        }
        for m in models
    ]


def study():
    with (ATLAS_DB.parent / "pixels/index.csv").open() as f:
        codes = {
            (r["label"], r["seq"]): int(r["code"])
            for r in csv.DictReader(f)
            if r["edition"] == "barthel"
            and r["label"] in ("Hr06", "Pr05")
            and r["code"].isdigit()
        }
    calls = json.loads((ROOT / "results.json").read_text())
    votes = []
    for line, group in calls.items():
        if not group["S"]["pass"]:
            continue
        for r in group["sites"]:
            if r["role"] in ("negative", "positive") or "-" in r["seq"]:
                continue
            s = r["consensus"][1]
            if s != "?":
                votes.append((line + "/" + r["seq"], codes[line, r["seq"]], s == "S"))
    rows = json.loads((ROOT.parent / "spellings/frame.json").read_text())["ceipp"][
        "forward"
    ]["frames"]
    out = {}
    for i in [None, *range(len(rows))]:
        models = sorted(
            covers([r["gap"] for j, r in enumerate(rows) if i != j]),
            key=lambda m: (len(m), m),
        )
        key = "full" if i is None else rows[i]["line"] + "/" + str(rows[i]["seq"])
        out[key] = compare(
            [m for m in models if i is None or len(m) == len(models[0])], votes
        )
    return {"votes": votes, "models": out}


if __name__ == "__main__":
    (ROOT / "rivals.json").write_text(json.dumps(study(), indent=2) + "\n")
