"""Verify reported recall and measure precision for balanced synthetic trials."""

from pathlib import Path
import json
import numpy as np


def audit(d):
    out = {}
    for split, x in d["test"].items():
        out[split] = {}
        for count, v in x["scores"].items():
            a = np.array(v["controls"]["full"]["confusion"])
            assert a.shape == (8, 8) and np.all(
                a.sum(axis=1) == len(x["seeds"]) * d["trials_per_seed_per_role"]
            )
            recall = a.diagonal() / a.sum(axis=1)
            assert abs(recall.mean() - v["controls"]["full"]["macro_recall"]) < 0.00001
            precision = a.diagonal() / a.sum(axis=0)
            out[split][count] = {
                r: dict(precision=round(float(p), 5), recall=round(float(t), 5))
                for r, p, t in zip(d["role_order"], precision, recall)
            }
    return out


if __name__ == "__main__":
    root = Path(__file__).parent
    (root / "precision.json").write_text(
        json.dumps(
            audit(json.loads((root.parent / "markbench/results.json").read_text())),
            indent=2,
        )
        + "\n"
    )
