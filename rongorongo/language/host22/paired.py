"""Related-base transfer and outer-anchor audit."""

from collections import Counter
import csv, json
from itertools import groupby
from pathlib import Path
from marks22.study import ATLAS_DB, records, valid
from host22.slot import measure


def anchored(ed):
    hits = []
    for l, g in groupby(records(ed), key=lambda r: r["label"]):
        rows = list(g)
        x = [r["code"] for r in rows]
        for i in range(len(rows) - 2):
            if x[i : i + 3] != [90, 16, 70]:
                continue
            for j in range(i + 3, min(i + 28, len(x) - 2)):
                if x[j : j + 3] != [50, 10, 9] or 522 not in x[i + 3 : j]:
                    continue
                if not all(map(valid, rows[i : j + 3])):
                    continue
                interior = rows[i + 3 : j]
                hosts = [
                    (a["seq"], a["raw"], b["raw"])
                    for a, b in zip(interior, interior[1:])
                    if a["code"] in (407, 607)
                ]
                hits.append(
                    dict(
                        line=l,
                        start=rows[i]["seq"],
                        hosts=hosts,
                        interior=[r["raw"] for r in interior],
                    )
                )
    return hits


def geometry(ed):
    with (ATLAS_DB.parent / "pixels/index.csv").open() as f:
        rows = [r for r in csv.DictReader(f) if r["edition"] == ed]
    cases = []
    counts = {k: Counter() for k in ["407", "607", "other"]}
    for a, b in zip(rows, rows[1:]):
        if a["label"] != b["label"] or int(a["seq"]) + 1 != int(b["seq"]):
            continue
        if not all(
            r["status"] == "numbered" and r["code"] not in ("", "0", "999")
            for r in (a, b)
        ):
            continue
        d = measure(a, b)
        key = a["code"] if a["code"] in counts else "other"
        if key == "407":
            cases.append(d)
        if float(a["bottom"]) - float(a["top"]) < 60:
            continue
        h = b["raw"].endswith("h")
        counts[key].update(
            n=1,
            h=int(h),
            h_slot=int(h and d["hit"] and d["small"]),
            small=int(d["small"]),
            small_slot=int(d["small"] and d["hit"]),
        )
    return dict(cases=cases, counts=counts)


if __name__ == "__main__":
    d = {
        e: dict(
            anchors=anchored(e),
            geometry=geometry(e) if e in ("barthel", "fischer") else None,
        )
        for e in ("barthel", "fischer", "ceipp", "rongopy", "rrtop")
    }
    Path(__file__).with_name("paired.json").write_text(json.dumps(d, indent=2) + "\n")
