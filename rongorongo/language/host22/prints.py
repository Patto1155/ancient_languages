"""Extract Great Washington readers' panels from digitized Thomson plates."""

from pathlib import Path
import sys, subprocess
from hashlib import sha256
from PIL import Image, ImageOps

ID = "annualreportofbo1889smith"
HASHES = {
    "0635": "19fb1616ac5221d4ad525bde4ec0f0e6756ed5e0e8029b0f0800c859df6b665d",
    "0637": "b0ef135f5452e377d08aa6a761841a89726bafbec8057c14b8db416c3941cf29",
}
# Page, rotation CCW, approximate half-open boxes, Barthel component.
BOXES = [
    ("0637", -90, (1118, 957, 1185, 1029), "Sb03/10"),
    ("0635", -90, (873, 844, 945, 907), "Sa05/12"),
    ("0635", 90, (356, 1094, 436, 1172), "Sa06/3"),
    ("0637", -90, (1017, 957, 1084, 1029), "Sb03/8"),
    ("0637", -90, (1341, 954, 1415, 1024), "Sb03/16"),
    ("0635", -90, (974, 844, 1048, 912), "Sa05/15"),
]


def export(cache, out):
    cache.mkdir(exist_ok=True, parents=True)
    out.mkdir(exist_ok=True, parents=True)
    sources = {}
    for page, digest in HASHES.items():
        p = cache / (page + ".jp2")
        if not p.exists():
            url = f"https://archive.org/download/{ID}/{ID}_jp2.zip/{ID}_jp2%2F{ID}_{page}.jp2"
            subprocess.run(
                ["curl", "-fsSL", "--retry", "2", url, "-o", str(p)], check=True
            )
        if sha256(p.read_bytes()).hexdigest() != digest:
            raise ValueError(p)
        sources[page] = Image.open(p).convert("L")
    for i, (page, angle, box, _) in enumerate(BOXES):
        im = ImageOps.autocontrast(
            sources[page].rotate(angle, expand=True).crop(box), cutoff=1
        )
        im.resize((320, 320), Image.Resampling.BICUBIC).save(out / f"{i}.png")


if __name__ == "__main__":
    export(*map(Path, sys.argv[1:]))
