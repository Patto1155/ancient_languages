"""Apply frozen per-print gates to reader calls."""

import json
from pathlib import Path

from print551.panel import SITES, order

ROOT = Path(__file__).parent


def decode(data):
    readers = []
    for seed in (306, 932):
        calls = data[str(seed)].split()
        if any(c not in {"R", "T", "?", "N"} for c in calls):
            raise ValueError("invalid call")
        readers.append(
            {
                site: (i, c)
                for i, (site, c) in enumerate(zip(order(seed), calls, strict=True), 1)
            }
        )
    out = {}
    for site in SITES:
        line, seq, _, _, role, prior = site
        a, b = [r[site] for r in readers]
        out.setdefault(line[0], {"rows": []})["rows"].append(
            {
                "site": f"{line}/{seq}",
                "role": role,
                "prior": prior,
                "a": a,
                "b": b,
                "joint": a[1] if a[1] == b[1] else "?",
            }
        )
    for t, g in out.items():
        g["controls"] = sum(
            r["role"] == "control" and r["joint"] == r["prior"] for r in g["rows"]
        )
        pair = "".join(
            next(r["joint"] for r in g["rows"] if r["role"] == k)
            for k in ("first", "second")
        )
        g["pair"] = pair
        g["supported_order"] = (
            pair if g["controls"] == 2 and set(pair) <= set("RT") and t != "P" else None
        )
    return out


if __name__ == "__main__":
    (ROOT / "results.json").write_text(
        json.dumps(decode(json.loads((ROOT / "calls.json").read_text())), indent=2)
        + "\n"
    )
