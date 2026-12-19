"""Diagnostic alignment to the halftone P reproduction, using flanks only."""

import json, sys
import numpy as np
from scipy.ndimage import gaussian_filter, zoom
from PIL import Image
from junctions.surface.sources import CACHE, FILES, check
from junctions.surface.filters import descreen, local_contrast
from junctions.surface.register import ncc, read
from marks22.study import ROOT


def match(scene, ref, left, right, trim):
    p = ref[501:546, 140:410]
    if trim:
        p = p[:26]
    mask = np.ones_like(p)
    mask[:, left - 140 : right - 140] = 0
    results = []
    for s in (1.35, 1.4, 1.45, 1.5, 1.55, 1.6):
        m = zoom(mask, s, order=1) > 0.999999
        a = ncc(scene, zoom(p, s, order=1), m.astype(float))
        y, x = np.unravel_index(a.argmin(), a.shape)
        results.append(dict(x=int(x), y=int(y), scale=s, r=round(float(a.min()), 6)))
    return min(results, key=lambda d: d["r"])


if __name__ == "__main__":
    check(CACHE / "p-r.jpg", FILES["p-r.jpg"][1])
    scene = local_contrast(gaussian_filter(descreen(read(CACHE / "p-r.jpg")), 0.7))[
        ::-1, ::-1
    ]
    ref = read(CACHE / "plate-000.jpg").T[::-1]
    d = [
        match(scene, ref, *b, trim)
        for trim in (True, False)
        for b in [(215, 333), (200, 350)]
    ]
    (ROOT / "second.json").write_text(json.dumps(d, indent=2) + "\n")
    x, y = d[0]["x"], d[0]["y"]
    img = Image.fromarray(
        np.clip(128 - 60 * scene[y : y + 80, x : x + 410], 0, 255).astype("uint8")
    )
    img.resize((1230, 240)).save(sys.argv[1])
