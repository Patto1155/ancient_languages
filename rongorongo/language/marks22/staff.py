"""Condition on the first non-marker code in Staff frames."""

from itertools import combinations, product, groupby
from statistics import mean
import json
from marks22.study import ROOT, records, valid


def lengths(frames):
    strata = []
    for code in sorted({x[0] for x in frames if x[1]}):
        rows = [x for x in frames if x[0] == code]
        m = sum(x[1] for x in rows)
        if not m or m == len(rows):
            continue

        def diff(indices):
            return mean(x[2] for i, x in enumerate(rows) if i in indices) - mean(
                x[2] for i, x in enumerate(rows) if i not in indices
            )

        strata.append(
            dict(
                code=code,
                marked=m,
                n=len(rows),
                observed=diff([i for i, x in enumerate(rows) if x[1]]),
                null=[diff(idx) for idx in combinations(range(len(rows)), m)],
            )
        )
    if not strata:
        return None
    weights = [s["marked"] for s in strata]

    def avg(vals):
        return sum(v * w for v, w in zip(vals, weights)) / sum(weights)

    obs = avg([s["observed"] for s in strata])
    perm = [avg(vals) for vals in product(*(s.pop("null") for s in strata))]
    return dict(
        strata=strata,
        observed=obs,
        assignments=len(perm),
        p=sum(v <= obs + 1e-10 for v in perm) / len(perm),
    )


def study(ed):
    frames = []
    marks = []
    for l, g in groupby(records(ed), key=lambda r: r["label"]):
        if not l.startswith("I"):
            continue
        rows = list(g)
        for i, b in enumerate(rows[1:-1], 1):
            if b["code"] == 22:
                marks.append(
                    [
                        l,
                        b["seq"],
                        b["raw"],
                        b["status"],
                        rows[i - 1]["code"],
                        rows[i + 1]["code"],
                    ]
                )
        positions = [i for i, r in enumerate(rows) if r["code"] == 76]
        for i, j in zip(positions, positions[1:]):
            if not all(map(valid, rows[i : j + 1])):
                continue
            a = rows[i + 1 : j]
            marked = bool(a and a[0]["raw"].lstrip("0") == "22h")
            rest = a[int(marked) :]
            if rest and 530 <= rest[0]["code"] <= 539:
                frames.append(
                    (
                        rest[0]["code"],
                        marked,
                        len(rest),
                        l,
                        rows[i]["seq"],
                        [v["raw"] for v in a],
                    )
                )
    return dict(marks=marks, frames=frames, test=lengths(frames))


if __name__ == "__main__":
    (ROOT / "staff.json").write_text(
        json.dumps(
            {e: study(e) for e in ["ceipp", "barthel", "fischer", "rrtop"]}, indent=2
        )
        + "\n"
    )
