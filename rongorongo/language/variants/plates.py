"""Export shuffled, context-masked plate details locally. Inputs are original JPEGs."""

import hashlib
from pathlib import Path
import subprocess
import sys
from PIL import Image

SOURCES = {
    "K": (
        "0/00/Rongorongo_K-r_Small_London.jpg",
        "3f450e1e3ba3fdca70dbbab5c3c4a97ca5ed379009baae7a57433cd083163aeb",
    ),
    "G": (
        "2/2f/Rongorongo_G-r_Small_Santiago.jpg",
        "16b65f4f9b6bfc1ec0b65a744cd949c5c5cff11da4a3763cc0e1a56eb7ec7666",
    ),
}
# Grid of K original and G scaled then half-turned. Include only upper terminals.
TIPS = [
    ("K16", (562, 170, 597, 211)),
    ("G23", (748, 72, 775, 106)),
    ("G34", (1092, 58, 1119, 95)),
    ("K5", (181, 161, 206, 199)),
]
HEADS = [
    ("G27", (852, 66, 899, 94)),
    ("K13", (451, 175, 506, 205)),
    ("K7", (239, 166, 296, 198)),
    ("G31", (982, 60, 1031, 89)),
    ("G25", (794, 67, 837, 97)),
    ("K9", (311, 169, 369, 203)),
]


def export(inputs, out):
    out.mkdir(parents=True, exist_ok=True)
    plates = {}
    for t, (path, digest) in SOURCES.items():
        src = inputs / Path(path).name
        if hashlib.sha256(src.read_bytes()).hexdigest() != digest:
            raise ValueError(path)
        if t == "G":
            scaled = out / "scaled.png"
            subprocess.run(
                [
                    "ffmpeg",
                    "-loglevel",
                    "error",
                    "-y",
                    "-i",
                    str(src),
                    "-vf",
                    "scale=1360:-1,hflip,vflip",
                    str(scaled),
                ],
                check=True,
            )
            src = scaled
        plates[t] = Image.open(src).convert("L")
    for prefix, group in [("t", TIPS), ("h", HEADS)]:
        for i, (key, box) in enumerate(group):
            im = plates[key[0]].crop(box)
            im.resize((im.width * 6, im.height * 6), Image.Resampling.BICUBIC).save(
                out / f"{prefix}{i}.png"
            )


if __name__ == "__main__":
    export(*map(Path, sys.argv[1:]))
