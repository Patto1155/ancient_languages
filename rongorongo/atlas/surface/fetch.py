"""Fetch only pinned assets, respecting provider throttling. Never publish the cache."""

import argparse
import csv
import subprocess
import time

from PIL import Image

from build import HERE, LOCAL, MEDIA, digest

VOLUME = "https://archive.org/download/annualreportofbo1889smith/annualreportofbo1889smith.pdf"
SHA = "8de78c8a5b29ba827a2de91bea52820007a60922ed57e57648f98485818c7669"
PAGES = (615, 617, 625, 627, 633, 635, 639, 641, 643, 645, 647, 649, 651, 653)


def download(url, path, expected):
    if not path.exists():
        tmp = path.with_suffix(".part")
        time.sleep(2)
        subprocess.run(
            ["curl", "-fsSL", "--max-time", "600", url, "-o", tmp], check=True
        )
        if digest(tmp.read_bytes()) != expected:
            raise ValueError(f"Upstream changed: {path.name}")
        tmp.replace(path)
    if digest(path.read_bytes()) != expected:
        raise ValueError(path)


def plates():
    path = LOCAL / "volume.pdf"
    download(VOLUME, path, SHA)
    for page in PAGES:
        output = MEDIA / f"Thomson-{page}"
        if not output.with_suffix(".png").exists():
            subprocess.run(
                [
                    "pdftoppm",
                    "-f",
                    str(page),
                    "-l",
                    str(page),
                    "-singlefile",
                    "-scale-to",
                    "3000",
                    "-gray",
                    "-png",
                    path,
                    output,
                ],
                check=True,
            )
            png = output.with_suffix(".png")
            Image.open(png).transpose(Image.Transpose.ROTATE_270).save(png)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--plates", action="store_true")
    args = p.parse_args()
    MEDIA.mkdir(exist_ok=True, parents=True)
    if args.plates:
        plates()
    else:
        with (HERE / "media.csv").open() as f:
            for row in csv.DictReader(f):
                if row["sha256"] and not row["file"].startswith("Thomson-"):
                    download(row["url"], MEDIA / row["file"], row["sha256"])
