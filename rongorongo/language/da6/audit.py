"""Decode the two readers and check the alternative of truncated 50."""

import json
import sys
from pathlib import Path

import numpy as np

from da6.panel import SITES, order, read, relief

ROOT = Path(__file__).parent


def score(data):
    out = {k: [] for k in SITES}
    for seed in (1806, 617):
        for i, (k, v) in enumerate(
            zip(order(seed), data[str(seed)].split(), strict=True), 1
        ):
            if len(v) != 3 or any(
                x not in opts for x, opts in zip(v, ["PUFO?", "YN?", "YN?"])
            ):
                raise ValueError(v)
            out[k].append([i, v])

    def both(k, fn):
        return all(fn(v) for _, v in out[k])

    gate = {k: both(k, lambda v: v[:2] == "PN") for k in ("Da6_gap", "Db4_22")}
    for k, c in [("Da6_1", "U"), ("Da6_700a", "F"), ("Da6_700b", "F")]:
        gate[k] = both(k, lambda v, c=c: v[0] == c)
    gate["Da6_50"] = both("Da6_50", lambda v: v[1] == "Y")
    return {"calls": out, "checks": gate, "passed": all(gate.values())}


def peak(surface, start, stop):
    heights = np.arange(start, stop + 1)[:, None, None]
    centers = np.arange(-10, 11)[None, :, None]
    span = np.arange(-7, 8)
    peaks = []
    for bend in [0, 1]:
        values = -surface[270 - heights + bend * abs(span), 80 + centers + span]
        s = np.median(values, axis=2)
        i, j = np.unravel_index(s.argmax(), s.shape)
        peaks.append(
            {
                "chevron": bend,
                "height": start + int(i),
                "offset": int(j) - 10,
                "score": round(float(s[i, j]), 6),
            }
        )
    return max(peaks, key=lambda r: r["score"])


def audit(folder):
    out = score(json.loads((ROOT / "calls.json").read_text()))
    peaks = {}
    for k, (name, x, y) in SITES.items():
        if "700" in k or k.startswith("Db6"):
            continue
        z = relief(read(folder, name)[y - 270 : y + 40, x - 80 : x + 80])
        peaks[k] = {"lower": peak(z, 55, 150)}
        if k.startswith("Db4"):
            peaks[k]["upper"] = peak(z, 151, 230)
    out["interior"] = peaks
    out["separates"] = min(
        r["lower"]["score"] for k, r in peaks.items() if "_50" in k
    ) > max(r["lower"]["score"] for k, r in peaks.items() if k.endswith("_1"))
    return out


if __name__ == "__main__":
    (ROOT / "audit.json").write_text(
        json.dumps(audit(Path(sys.argv[1])), indent=2) + "\n"
    )
