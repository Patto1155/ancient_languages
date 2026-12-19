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


def sample(z, sigma, offset, dy=0):
    contrast = relief(z, sigma)
    cuts = []
    for h in [90, 30]:
        y = 220 - h + dy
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


def sensitivity(folder):
    out = {}
    for k in SITES:
        z = tile(folder, k)
        d = [
            sample(z, s, o, y)["reduction"]
            for y in (-10, -5, 0, 5, 10)
            for s in (10, 7, 14)
            for o in (-5, 0, 5)
        ]
        out[k] = {
            "min": min(d),
            "max": max(d),
            "narrower": sum(x > 0 for x in d),
            "n": len(d),
        }
    return out


if __name__ == "__main__":
    Path(__file__).with_name("sensitivity.json").write_text(
        json.dumps(sensitivity(Path(sys.argv[1])), indent=2) + "\n"
    )
    Path(__file__).with_name("profiles.json").write_text(
        json.dumps(study(Path(sys.argv[1])), indent=2) + "\n"
    )
