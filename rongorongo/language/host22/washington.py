"""Contrasts around 607 on Great Washington, and a print sensitivity check."""

import json, sys
from itertools import groupby
from pathlib import Path
from PIL import Image
import numpy as np
from scipy.ndimage import gaussian_filter, label
from marks22.study import records
from host22.prints import HASHES, sha256


def sites(ed):
    rows = records(ed)
    out = []
    for l, g in groupby(rows, key=lambda v: v["label"]):
        if l[0] != "S":
            continue
        r = list(g)
        for i, x in enumerate(r):
            if x["code"] == 607:
                out.append(
                    dict(
                        line=l,
                        seq=x["seq"],
                        context=[
                            (v["raw"], v["unit"]) for v in r[max(0, i - 1) : i + 4]
                        ],
                    )
                )
    return dict(sites=out, short_fives=sum(v["raw"].lstrip("0") == "5h" for v in rows))


def holes(ink):
    components, n = label(~ink)
    border = set(
        np.r_[components[0], components[-1], components[:, 0], components[:, -1]]
    )
    return sum(
        k not in border and np.count_nonzero(components == k) >= 3
        for k in range(1, n + 1)
    )


def probe(im, angle, box):
    a = np.array(im.rotate(angle, expand=True).crop(box), float)
    lo, hi = np.percentile(a, [5, 95])
    return [
        [
            int(holes(gaussian_filter(a, s) < lo + f * (hi - lo)))
            for f in (0.25, 0.35, 0.45, 0.55, 0.65, 0.75)
        ]
        for s in (0, 0.65, 1)
    ]


def study(path):
    if sha256(path.read_bytes()).hexdigest() != HASHES["0635"]:
        raise ValueError(path)
    im = Image.open(path).convert("L")
    windows = [
        (-90, (920, 843, 950, 875)),
        (-90, (1025, 848, 1055, 880)),
        (90, (406, 1096, 437, 1144)),
    ]
    return dict(
        editions={
            e: sites(e) for e in ("ceipp", "barthel", "fischer", "rrtop", "rongopy")
        },
        probes=[dict(angle=a, box=b, holes=probe(im, a, b)) for a, b in windows],
    )


if __name__ == "__main__":
    Path(__file__).with_name("washington.json").write_text(
        json.dumps(study(Path(sys.argv[1])), indent=2) + "\n"
    )
