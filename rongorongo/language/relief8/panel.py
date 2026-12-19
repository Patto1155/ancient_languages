"""Create local reader sheets from pinned prints. Coordinates in rotated pixels."""

import sys
from pathlib import Path
from random import Random

from PIL import Image, ImageDraw, ImageOps

from junctions.surface.sources import CACHE, FILES, check

# Barthel seq, group, x, y
P = [
    ("52", "negative", 561, 183),
    ("55", "target81", 589, 184),
    ("57", "negative", 608, 183),
    ("60", "target81", 639, 183),
    ("61", "rival", 651, 183),
    ("65", "positive", 694, 184),
    ("67", "negative", 718, 183),
    ("70", "positive", 749, 183),
    ("71", "negative", 764, 183),
    ("74-75", "stack", 793, 184),
    ("78", "positive", 822, 184),
    ("82", "positive", 861, 184),
    ("87", "target553", 907, 185),
]
H = [
    ("2", "negative", 368, 1081),
    ("5", "positive", 448, 1092),
    ("6", "negative", 486, 1095),
    ("9-10", "target82", 574, 1107),
    ("13", "positive", 670, 1117),
]


def order(seed):
    sites = [(line, *r) for line, rows in [("Pr05", P), ("Hr06", H)] for r in rows]
    Random(seed).shuffle(sites)
    return sites


def export(folder):
    folder.mkdir(parents=True, exist_ok=True)
    p, h = CACHE / "plate-000.jpg", CACHE / "0651.jp2"
    check(p, "861f48bd22691d9a403fc3d6058e9851a70c79f9b367c96e5f195009ce1195e7")
    check(h, FILES[h.name][1])
    sources = {
        "Pr05": Image.open(p).convert("L").rotate(-90, expand=True),
        "Hr06": Image.open(h).convert("L").rotate(90, expand=True),
    }
    for seed in (173, 421):
        panel = Image.new("L", (1080, 660))
        for i, (line, _, _, x, y) in enumerate(order(seed)):
            w, h = (10, 12) if line == "Pr05" else (25, 30)
            im = ImageOps.autocontrast(
                sources[line].crop((x - w, y - h, x + w, y + h)), cutoff=1
            )
            if line == "Hr06":
                im = ImageOps.invert(im)
            a, b = i % 6 * 180, i // 6 * 220
            panel.paste(
                im.resize((160, 192), Image.Resampling.BICUBIC), (a + 10, b + 20)
            )
            ImageDraw.Draw(panel).text((a + 80, b + 3), str(i + 1), 255)
        panel.save(folder / f"{seed}.png")


if __name__ == "__main__":
    export(Path(sys.argv[1]))
