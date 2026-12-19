"""Reconstruct neighboring ink extents in the common atlas drawing grid."""

import csv, json
from collections import defaultdict
from statistics import median
import numpy as np
from marks22.study import ROOT, ATLAS_DB, TARGET
from marks22.staff_geometry import ink_points


def edge(row, side, lo, hi, masks):
    points = ink_points(row, masks)
    yy = points[:, 1]
    xx = points[(lo <= yy) & (yy < hi), 0]
    return float(side(xx)) if len(xx) else None


def profile(a, c, masks):
    def gap(lo, hi):
        left = edge(a, max, lo, hi, masks)
        right = edge(c, min, lo, hi, masks)
        return None if left is None or right is None else right - left

    up, down = gap(15, 45), gap(60, 90)
    return dict(
        width=round((float(c["left"]) - float(a["right"])) / 84, 3),
        advantage=None if up is None or down is None else round((up - down) / 84, 3),
    )


def study():
    base = ATLAS_DB.parent / "pixels"
    with (base / "index.csv").open() as f:
        rows = list(csv.DictReader(f))
    masks = np.memmap(base / "alpha.u8", dtype="uint8", mode="r").reshape(-1, 192, 192)
    groups = defaultdict(list)
    for a, b, c in zip(rows, rows[1:], rows[2:]):
        if b["code"] not in ("64", "22") or not all(
            r["status"] == "numbered"
            and r["code"] not in ("", "0", "999")
            and r["label"] == b["label"]
            and r["edition"] == b["edition"]
            for r in (a, b, c)
        ):
            continue
        if int(c["seq"]) - int(a["seq"]) != 2:
            continue
        groups[b["edition"], b["item"], b["code"]].append(
            dict(
                label=b["label"],
                seq=b["seq"],
                raw=b["raw"],
                h=b["raw"] in ("064h", "022h"),
                **profile(a, c, masks),
            )
        )
    out = {}
    for tag, skip in [
        ("all", set()),
        ("reduced", TARGET | {"Pv11", "Hv10", "Cb02", "Cb04", "Ra02"}),
    ]:
        out[tag] = {}
        for key, records in groups.items():
            r = [v for v in records if v["label"] not in skip]
            if not any(v["h"] for v in r):
                continue
            summary = {}
            for name in ["width", "advantage"]:
                values = [
                    [v[name] for v in r if v["h"] == h and v[name] is not None]
                    for h in [True, False]
                ]
                summary[name] = [[len(x), median(x) if x else None] for x in values]
            out[tag]["/".join(key)] = dict(
                summary=summary, targets=[v for v in r if v["h"]]
            )
    return out


if __name__ == "__main__":
    (ROOT / "layout.json").write_text(json.dumps(study(), indent=2) + "\n")
