"""Masked side-A and side-B relief panels from the local depth buffers."""

import sys
from pathlib import Path
from random import Random

import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter

SITES = {
    "Da6_gap": ("depth", 3550, 1944),
    "Da6_1": ("depth", 1795, 1970),
    "Da6_50": ("depth", 2882, 1950),
    "Da6_700a": ("depth", 3016, 1971),
    "Da6_700b": ("depth", 3438, 1959),
    "Db4_22": ("back", 3560, 1630),
    "Db4_1": ("back", 1440, 1570),
    "Db4_50a": ("back", 1162, 1545),
    "Db4_50b": ("back", 1294, 1559),
    "Db6_22f": ("back", 4470, 2070),
}


def order(seed):
    keys = list(SITES)
    Random(seed).shuffle(keys)
    return keys


def read(folder, name):
    return np.memmap(
        folder / (name + ".f32"), dtype="<f4", mode="r", shape=(2800, 5000)
    )


def tile(folder, key):
    name, x, y = SITES[key]
    a = read(folder, name)
    s = -1 if key == "Db6_22f" else 1
    return a[y - 220 * s : y + 80 * s : s, x - 130 * s : x + 130 * s : s].copy()


def relief(a, sigma=10):
    return gaussian_filter(a, 2) - gaussian_filter(a, sigma)


def generate(folder):
    # Wider registration views for audit, not part of the reader sheets.
    for face, y, x, width in [("depth", 1630, 2600, 1600), ("back", 1200, 2800, 1300)]:
        strip = read(folder, face)[y : y + 460, x : x + width]
        context = Image.fromarray(
            np.clip(145 + relief(strip) * 650, 0, 255).astype("uint8")
        )
        draw = ImageDraw.Draw(context)
        for key, (src, u, v) in SITES.items():
            if src == face and x <= u < x + width and y <= v < y + 460:
                draw.text((u - x - 24, 430), key, 255)
                draw.line((u - x, 409, u - x, 425), 255)
        context.save(folder / f"context-{face}.png")
    for seed in (1806, 617):
        im = Image.new("L", (1300, 690), 20)
        for i, k in enumerate(order(seed)):
            z = tile(folder, k)
            img = Image.fromarray(
                np.clip(145 + relief(z)[50:250, 50:210] * 650, 0, 255).astype("uint8")
            )
            a, b = i % 5 * 260, i // 5 * 345
            im.paste(img.resize((248, 310)), (a + 6, b + 26))
            ImageDraw.Draw(im).text((a + 120, b + 6), str(i + 1), 255)
        im.save(folder / f"{seed}.png")


if __name__ == "__main__":
    generate(Path(sys.argv[1]))
