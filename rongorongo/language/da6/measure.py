"""Detrended groove-to-groove distances at fixed cross sections."""

import json
import sys
from pathlib import Path

from da6.panel import SITES, relief, tile


def valley(profile, center):
    return [
        lo + int(profile[lo:hi].argmin())
        for lo, hi in [(center - 55, center - 5), (center + 6, center + 56)]
    ]


def sample(z, sigma, offset):
    contrast = relief(z, sigma)
    cuts = []
    for h in [90, 30]:
        y = 220 - h
        p = contrast[y - 5 : y + 6].mean(axis=0)
        a, b = valley(p, 130 + offset)
        cuts.append(
            {
                "x": [a - 130, b - 130],
                "width": b - a,
                "contrast": [round(float(p[i]), 5) for i in [a, b]],
            }
        )
    return {
        "sigma": sigma,
        "offset": offset,
        "cuts": cuts,
        "reduction": cuts[0]["width"] - cuts[1]["width"],
    }


def study(folder):
    return {
        k: [sample(tile(folder, k), s, o) for s in (10, 7, 14) for o in (0, -5, 5)]
        for k in SITES
    }


if __name__ == "__main__":
    Path(__file__).with_name("profiles.json").write_text(
        json.dumps(study(Path(sys.argv[1])), indent=2) + "\n"
    )
