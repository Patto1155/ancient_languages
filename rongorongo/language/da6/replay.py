"""Fetch pinned public viewer assets and render both faces locally."""

import hashlib
import subprocess
import sys
from pathlib import Path

from da6.panel import generate

FILES = {
    "d.nxz": (
        "models/echancree.nxz",
        "95449a2a7e861ee68eaf46a3deded6c51650fdbf7734da80cb0980b385838188",
    ),
    "em.js": (
        "js/corto.em.js",
        "04b54942c91c510e882664ebccea4797f778651ac752a96a215fb7f66219c87f",
    ),
}


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def replay(folder):
    folder.mkdir(exist_ok=True, parents=True)
    for name, (url, h) in FILES.items():
        p = folder / name
        if not p.exists():
            tmp = folder / (name + ".part")
            subprocess.run(
                [
                    "curl",
                    "-fsSL",
                    "--retry",
                    "2",
                    "https://www.inscribercproject.com/" + url,
                    "-o",
                    str(tmp),
                ],
                check=True,
            )
            if digest(tmp) != h:
                raise ValueError(url)
            tmp.rename(p)
        if digest(p) != h:
            raise ValueError(p)
    for face in ("front", "back"):
        subprocess.run(
            ["node", str(Path(__file__).with_name("project.cjs")), str(folder), face],
            check=True,
        )
    generate(folder)


if __name__ == "__main__":
    replay(Path(sys.argv[1]))
