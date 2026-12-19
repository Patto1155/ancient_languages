"""Consensus by registered site and separate calibration for each print."""

import json
from pathlib import Path

from relief8.panel import order

ROOT = Path(__file__).parent


def decode(seed, answers):
    rows = order(seed)
    if len(rows) != len(answers) or any(
        len(a) != 3 or any(c not in ("N", "?", y) for c, y in zip(a, "RSJ"))
        for a in answers
    ):
        raise ValueError("Invalid reader sheet")
    return {row: (i, a) for i, (row, a) in enumerate(zip(rows, answers), 1)}


def summarize(data):
    readers = [decode(seed, data[str(seed)]) for seed in (173, 421)]
    results = {}
    for row in sorted(readers[0], key=lambda r: (r[0], int(r[1].split("-")[0]))):
        line, seq, role, _x, _y = row
        a, b = [r[row] for r in readers]
        consensus = "".join(u if u == v else "?" for u, v in zip(a[1], b[1]))
        group = results.setdefault(line, {"sites": []})
        group["sites"].append(
            {"seq": seq, "role": role, "calls": [a, b], "consensus": consensus}
        )
    for line, g in results.items():
        minimum = 3 if line == "Pr05" else 2
        for i, feature in enumerate("RS"):
            pos = sum(
                r["consensus"][i] == feature
                for r in g["sites"]
                if r["role"] == "positive"
            )
            neg = sum(
                r["consensus"][i] == "N" for r in g["sites"] if r["role"] == "negative"
            )
            g[feature] = {
                "detected": pos,
                "rejected": neg,
                "pass": min(pos, neg) >= minimum,
            }
    return results


if __name__ == "__main__":
    (ROOT / "results.json").write_text(
        json.dumps(summarize(json.loads((ROOT / "calls.json").read_text())), indent=2)
        + "\n"
    )
