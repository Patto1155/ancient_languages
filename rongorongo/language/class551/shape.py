import csv
import json
import sys

import numpy as np
from PIL import Image
from scipy.ndimage import find_objects, label

from class551.census import ROOT
from class551.panel import BASE


def hole(mask, threshold):
    labels, _n = label(mask < threshold)
    best = None
    for i, (ys, xs) in enumerate(find_objects(labels), 1):
        if (
            ys.start == 0
            or xs.start == 0
            or ys.stop == mask.shape[0]
            or xs.stop == mask.shape[1]
        ):
            continue
        if ys.start + ys.stop <= mask.shape[0]:
            continue
        a = int(np.count_nonzero(labels[ys, xs] == i))
        if best is None or a > best["area"]:
            best = {
                "area": a,
                "ratio": round((ys.stop - ys.start) / (xs.stop - xs.start), 3),
            }
    return best


def study(dest=None):
    sites = json.loads((ROOT / "sites.json").read_text())
    m = np.memmap(BASE / "alpha.u8", dtype="u1", mode="r").reshape(-1, 192, 192)
    out = {}
    for ed in ("barthel", "fischer"):
        with (BASE / "index.csv").open() as f:
            rows = [
                r
                for r in csv.DictReader(f)
                if r["edition"] == ed and r["code"] == "551"
            ]
        sheet = Image.new("L", (980, 280))
        data = []
        for j, (r, (k, v)) in enumerate(
            zip(
                rows,
                [(k, v) for k, v in sites.items() if v["code"] == 551],
                strict=True,
            )
        ):
            assert r["label"] == k.split("/")[1] and r["raw"] == v["raw"]
            mask = m[int(r["row"])]
            sheet.paste(
                Image.fromarray(mask).resize((140, 140)),
                (140 * (j % 7), 140 * (j // 7)),
            )
            data.append(
                {
                    "id": r["id"],
                    "hash": r["sha256"],
                    "class": v["joint"][1:3],
                    "holes": [hole(mask, t) for t in (64, 128, 192)],
                }
            )
        if dest:
            sheet.save(dest + "/" + ed + ".png")
        out[ed] = data
    return out


if __name__ == "__main__":
    (ROOT / "shape.json").write_text(json.dumps(study(*sys.argv[1:]), indent=2) + "\n")
