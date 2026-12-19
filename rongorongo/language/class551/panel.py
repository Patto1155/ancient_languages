import csv
import sys
from pathlib import Path
from random import Random

import numpy as np
from PIL import Image, ImageDraw

from transfer import ATLAS_DB
from variants.object_test import family

BASE = ATLAS_DB.parent / "pixels"


def select():
    with (BASE / "index.csv").open() as f:
        rows = [
            r
            for r in csv.DictReader(f)
            if r["edition"] == "barthel" and r["status"] == "numbered"
        ]
    first = {}
    for r in rows:
        if family(r["item"]) != "shared":
            first.setdefault((r["item"], r["code"]), r)
    refs = [
        v
        for (t, c), v in first.items()
        if c in ("381", "380", "8") and (t, "381") in first and (t, "8") in first
    ]
    return refs + [
        r for r in rows if r["code"] in {"550", "551", "552", "553", "554", "555"}
    ]


def order(seed):
    rows = select()
    Random(seed).shuffle(rows)
    return rows


def export(dest):
    dest.mkdir(exist_ok=True, parents=True)
    m = np.memmap(BASE / "alpha.u8", dtype="u1", mode="r").reshape(-1, 192, 192)
    for seed in (818, 339):
        rows = order(seed)
        panel = Image.new("L", (7 * 150, 170 * ((len(rows) + 6) // 7)))
        for i, r in enumerate(rows):
            x, y = i % 7 * 150, i // 7 * 170
            panel.paste(
                Image.fromarray(m[int(r["row"])]).resize((140, 140)), (x + 5, y + 23)
            )
            ImageDraw.Draw(panel).text((x + 65, y + 4), str(i + 1), 255)
        panel.save(dest / f"{seed}.png")


if __name__ == "__main__":
    export(Path(sys.argv[1]))
