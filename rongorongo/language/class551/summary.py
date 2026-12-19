"""Aggregate at observed sites. Repeated copies are dependent."""

import json
from collections import Counter

from class551.census import ROOT


def load(name):
    return json.loads((ROOT / (name + ".json")).read_text())


def report():
    sites = load("sites")

    def counts(code):
        return Counter(r["joint"] for r in sites.values() if r["code"] == code)

    summary = {
        "controls": {c: counts(c) for c in [381, 8, 380, 550, 552, 553, 554, 555]},
        "targets": counts(551),
    }
    summary["calibration"] = {}
    for i, c, d, f in [(0, 381, 8, "H"), (1, 8, 381, "R")]:
        a, b = [
            sum(r["joint"][i] == v for r in sites.values() if r["code"] == code)
            for code, v in [(c, f), (d, "N")]
        ]
        summary["calibration"][f] = {
            "positive": a,
            "negative": b,
            "pass": a >= 3 and b >= 3,
        }
    summary["sequence"] = {}
    for k, r in sites.items():
        if r["code"] == 551:
            summary["sequence"].setdefault(k.split("/")[1], []).append(r["joint"][1:3])
    summary["geometry"] = {}
    for ed, rows in load("shape").items():
        ranks = []
        for i in range(3):
            a, b = [
                [
                    r["holes"][i]["ratio"]
                    for r in rows
                    if r["class"] == k and r["holes"][i]
                ]
                for k in ("NT", "RN")
            ]
            ranks.append(
                [
                    sum(x > y for x in a for y in b),
                    sum(x == y for x in a for y in b),
                    len(a) * len(b),
                ]
            )
        d = load("retrieval")[ed]
        summary["geometry"][ed] = {
            "ratio_wins_ties_total": ranks,
            "beat_external": sum(r["score"] > d["top"][0]["score"] for r in d["held"]),
        }
    return summary


if __name__ == "__main__":
    (ROOT / "summary.json").write_text(json.dumps(report(), indent=2) + "\n")
