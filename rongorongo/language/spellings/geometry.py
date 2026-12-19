"""Recovery of the candidate drawing windows, without modifying atlas sources."""

import csv
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

from marks22.staff_geometry import ink_points
from spellings.compare import ROOT
from transfer import ATLAS_DB


def extract(ed, out=None):
    base = ATLAS_DB.parent / "pixels"
    masks = np.memmap(base / "alpha.u8", dtype="u1", mode="r").reshape(-1, 192, 192)
    with (base / "index.csv").open() as f:
        rows = [r for r in csv.DictReader(f) if r["edition"] == ed]
    results = []
    for i, b in enumerate(rows):
        if b["raw"] != "069h" and b["code"] != "560":
            continue
        a = rows[i - 1]
        if a["label"] != b["label"]:
            continue
        dist = float(b["left"]) - float(a["right"])
        mid = (float(b["top"]) + float(b["bottom"])) / 2
        results.append(
            {
                "site": b["id"],
                "raw": b["raw"],
                "prev": a["raw"],
                "gap": round(dist, 2),
                "center_y": round(
                    (mid - float(a["top"])) / (float(a["bottom"]) - float(a["top"])), 3
                ),
            }
        )
    if out:
        canvas = Image.new("L", (1000, 320))
        for j, (line, start, stop) in enumerate([("Hv04", 4, 12), ("Pv06", 1, 12)]):
            group = [
                r for r in rows if r["label"] == line and start <= int(r["seq"]) <= stop
            ]
            for r in group:
                xy = ink_points(r, masks)
                for x, y in np.rint(
                    xy - [float(group[0]["left"]) - 5, -j * 150]
                ).astype(int):
                    if 0 <= x < 1000 and 0 <= y < 320:
                        canvas.putpixel((int(x), int(y)), 255)
        canvas.crop(canvas.getbbox()).save(out / (ed + ".png"))
    return results


if __name__ == "__main__":
    dest = Path(sys.argv[1]) if len(sys.argv) > 1 else None
    if dest:
        dest.mkdir(parents=True, exist_ok=True)
    (ROOT / "geometry.json").write_text(
        json.dumps({e: extract(e, dest) for e in ["barthel", "fischer"]}, indent=2)
        + "\n"
    )
