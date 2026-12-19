import sys
from pathlib import Path
from random import Random

from PIL import Image, ImageDraw, ImageOps

from junctions.surface.sources import CACHE, FILES, check
from marks22.plates import export

# line, Barthel seq, center, role, prior
SITES = [
    ("Hr03", 67, 2468, 1074, "first", "R"),
    ("Hr03", 76, 2822, 1090, "second", "T"),
    ("Pr03", 59, 620, 232, "first", "T"),
    ("Pr03", 68, 718, 230, "second", "R"),
    ("Qr03", 47, 634, 614, "first", "T"),
    ("Qr03", 56, 788, 594, "second", "R"),
    ("Hr05", 79, 2903, 985, "control", "R"),
    ("Hr05", 84, 3009, 993, "control", "T"),
    ("Pr05", 60, 639, 183, "control", "R"),
    ("Pr05", 47, 510, 192, "control", "T"),
    ("Qr06", 3, 1055, 478, "control", "R"),
    ("Qr05", 64, 956, 514, "control", "T"),
    ("Qr05", 60, 897, 521, "extra", "T"),
    ("Qr05", 68, 1020, 510, "extra", "T"),
    ("Pr05", 87, 907, 185, "extra", "R"),
    ("Hr06", 5, 448, 1092, "extra", "R"),
    ("Pr05", 57, 608, 183, "extra", "N"),
    ("Qr03", 60, 853, 584, "extra", "N"),
]


def order(seed):
    rows = SITES.copy()
    Random(seed).shuffle(rows)
    return rows


def generate(dest):
    export(dest)
    check(CACHE / "0651.jp2", FILES["0651.jp2"][1])
    sources = {
        t: Image.open(path).convert("L").rotate(a, expand=True)
        for t, path, a in [
            ("H", CACHE / "0651.jp2", -90),
            ("P", CACHE / "plate-000.jpg", -90),
            ("Q", dest / "page-000.jpg", 90),
            ("Hr06", CACHE / "0651.jp2", 90),
        ]
    }
    # Wider contexts for checking registration, never supplied to readers.
    for t, bounds, zoom in [
        ("H", (2330, 1015, 2930, 1125), 2),
        ("P", (555, 208, 770, 245), 6),
        ("Q", (580, 550, 875, 630), 4),
    ]:
        strip = ImageOps.autocontrast(sources[t].crop(bounds), cutoff=1)
        if t == "H":
            strip = ImageOps.invert(strip)
        strip = strip.resize((strip.width * zoom, strip.height * zoom))
        draw = ImageDraw.Draw(strip)
        for line, seq, x, y, role, _ in SITES:
            if line == t + "r03" and role in ("first", "second"):
                u = (x - bounds[0]) * zoom
                draw.text((u - 5, 0), str(seq), 255)
                draw.line((u, 13, u, 20), 255)
        strip.save(dest / f"context-{t}.png")
    for seed in (306, 932):
        panel = Image.new("L", (1080, 540))
        for i, (line, _, x, y, _, _) in enumerate(order(seed)):
            t = line[0]
            w = {"H": 29, "P": 9, "Q": 13}[t]
            h = {"H": 21, "P": 7, "Q": 10}[t]
            im = sources.get(line, sources[t]).crop((x - w, y - h, x + w, y + h))
            im = ImageOps.autocontrast(im, cutoff=1)
            if t == "H":
                im = ImageOps.invert(im)
            a, b = i % 6 * 180, i // 6 * 180
            panel.paste(
                im.resize((168, 128), Image.Resampling.BICUBIC), (a + 6, b + 28)
            )
            ImageDraw.Draw(panel).text((a + 78, b + 6), str(i + 1), 255)
        panel.save(dest / f"{seed}.png")


if __name__ == "__main__":
    generate(Path(sys.argv[1]))
