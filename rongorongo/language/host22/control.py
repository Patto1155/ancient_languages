"""Conditional placement comparison against 400/600 on the same objects."""

from collections import defaultdict
from math import comb
from pathlib import Path
import csv, json
from fractions import Fraction
from marks22.study import ATLAS_DB
from host22.slot import measure


def exact(rows):
    pmf = {0: Fraction(1)}
    observed = 0
    for a, n, b, m in rows:
        observed += a
        hits = a + b
        nxt = defaultdict(Fraction)
        for k in range(max(0, hits - m), min(hits, n) + 1):
            p = Fraction(comb(n, k) * comb(m, hits - k), comb(n + m, hits))
            for i, v in pmf.items():
                nxt[i + k] += p * v
        pmf = nxt
    return float(sum(p for k, p in pmf.items() if k >= observed))


def compare(cases, exclude, mode):
    totals = defaultdict(lambda: [0] * 4)
    for a, d in cases:
        if a["item"] in exclude or a["label"] in exclude:
            continue
        j = 0 if a["code"] in ("407", "607") else 2
        hit = d["small"] and d["hit"]
        if mode == "strict":
            hit = hit and d["x"] < 1
        if mode == "other":
            hit = d["small"] and not d["hit"]
        totals[a["item"]][j] += int(hit)
        totals[a["item"]][j + 1] += 1
    used = {k: v for k, v in totals.items() if v[1] and v[3]}
    return dict(
        items=used, total=list(map(sum, zip(*used.values()))), tail=exact(used.values())
    )


def study(ed):
    with (ATLAS_DB.parent / "pixels/index.csv").open() as f:
        rows = [r for r in csv.DictReader(f) if r["edition"] == ed]
    cases = [
        (a, measure(a, b))
        for a, b in zip(rows, rows[1:])
        if a["code"] in ("400", "600", "407", "607")
        and a["label"] == b["label"]
        and int(b["seq"]) == int(a["seq"]) + 1
        and float(a["bottom"]) - float(a["top"]) >= 60
        and all(
            r["status"] == "numbered" and r["code"] not in ("", "0", "999")
            for r in (a, b)
        )
    ]
    return {
        name: {m: compare(cases, ex, m) for m in ("slot", "strict", "other")}
        for name, ex in [
            ("all", []),
            ("no_S", ["S"]),
            ("reduced", ["S", "Hr08", "Pr07"]),
        ]
    }


if __name__ == "__main__":
    Path(__file__).with_name("control.json").write_text(
        json.dumps({e: study(e) for e in ["barthel", "fischer"]}, indent=2) + "\n"
    )
