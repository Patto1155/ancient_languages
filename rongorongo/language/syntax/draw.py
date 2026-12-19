import csv
import sys
from random import Random

import numpy as np
from PIL import Image, ImageDraw

from transfer import ATLAS_DB

BASE = ATLAS_DB.parent / "pixels"


def select(ed):
    rows = [
        z
        for z in csv.DictReader((BASE / "index.csv").read_text().splitlines())
        if z["edition"] == ed and z["status"] == "numbered"
    ]
    rng = Random(205215)
    controls = rng.sample(
        [z for z in rows if z["code"] == "205" and z["item"] != "N"], 11
    )
    n = [z for z in rows if z["code"] == "205" and z["label"] == "Na01"]
    target = [z for z in rows if z["code"] == "215"]
    chosen = controls + n + target
    rng.shuffle(chosen)
    return chosen


def render(ed, path):
    m = np.memmap(BASE / "alpha.u8", dtype="u1", mode="r").reshape(-1, 192, 192)
    rows = select(ed)
    im = Image.new("L", (980, 165 * ((len(rows) + 6) // 7)))
    for i, r in enumerate(rows):
        x, y = i % 7 * 140, i // 7 * 165
        im.paste(Image.fromarray(m[int(r["row"])]).resize((132, 132)), (x + 4, y + 22))
        ImageDraw.Draw(im).text((x + 60, y + 5), str(i + 1), 255)
    im.save(path)


if __name__ == "__main__":
    render(*sys.argv[1:])
