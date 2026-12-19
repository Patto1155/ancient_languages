"""Upper-right slot geometry and H/P/Q context transfer."""

import csv, json
from itertools import groupby
from pathlib import Path
from marks22.study import ATLAS_DB, records, valid


def measure(a, b):
    x, y, u, v = (float(a[k]) for k in ("left", "top", "right", "bottom"))
    l, t, r, d = (float(b[k]) for k in ("left", "top", "right", "bottom"))
    cx = ((l + r) / 2 - x) / (u - x)
    cy = ((t + d) / 2 - y) / (v - y)
    h = (d - t) / (v - y)
    return dict(
        site=a["id"],
        host=a["raw"],
        next=b["raw"],
        x=round(cx, 3),
        y=round(cy, 3),
        height=round(h, 3),
        hit=0.7 < cx <= 1.3 and cy < 0.5,
        small=h < 0.6,
    )


def geometry(ed):
    with (ATLAS_DB.parent / "pixels/index.csv").open() as f:
        rows = [r for r in csv.DictReader(f) if r["edition"] == ed]
    data = [
        measure(a, b)
        for a, b in zip(rows, rows[1:])
        if a["code"] == "607"
        and a["label"] == b["label"]
        and int(b["seq"]) == int(a["seq"]) + 1
        and all(
            r["status"] == "numbered" and r["code"] not in ("", "0", "999")
            for r in (a, b)
        )
    ]
    return {
        key: [r for r in data if ("/S" in r["site"]) == s]
        for key, s in [("other", False), ("S", True)]
    }


def anchors(ed):
    lines = {
        l: list(g)
        for l, g in groupby(records(ed), key=lambda r: r["label"])
        if l[0] in "HPQ"
    }
    output = {}
    for source, flanks in [
        ("H", [(90, 16, 70), (522, 2, 53)]),
        ("P", [(78, 308, 34), (78, 57, 34)]),
    ]:
        for j, flank in enumerate(flanks):
            hits = []
            for l, r in lines.items():
                for i in range(len(r) - 2):
                    if tuple(x["code"] for x in r[i : i + 3]) != flank or not all(
                        map(valid, r[i : i + 3])
                    ):
                        continue
                    window = r[i + 3 : i + 9] if j == 0 else r[max(i - 6, 0) : i]
                    hits.append([l, r[i]["seq"], [x["raw"] for x in window]])
            output[source + str(j)] = hits
    return output


if __name__ == "__main__":
    out = {
        e: dict(
            anchors=anchors(e),
            geometry=geometry(e) if e in ("barthel", "fischer") else None,
        )
        for e in ("barthel", "fischer", "ceipp")
    }
    Path(__file__).with_name("slot.json").write_text(json.dumps(out, indent=2) + "\n")
