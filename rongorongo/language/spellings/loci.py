"""Reproduce exposed candidates, including repeated and incomplete anchors."""

import json
from itertools import groupby

from marks22.study import records, valid
from spellings.compare import ROOT, expand
from transfer import runs


def census(ed):
    out = {k: [] for k in ("560", "100", "450", "15", "frames", "other")}
    for l, g in groupby(records(ed), key=lambda r: r["label"]):
        r = list(g)
        x = [v["code"] for v in r]
        for i, b in enumerate(x):
            keys = []
            if (
                b == 560
                or x[i : i + 2] == [600, 69]
                or (l[0] == "Q" and x[i : i + 3] in ([209, 600, 200], [200, 560, 1]))
            ):
                keys.append("560")
            if (
                b == 100
                or x[i : i + 2] == [22, 22]
                or (l[0] == "Q" and x[i : i + 2] in ([1, 66], [66, 9]))
            ):
                keys.append("100")
            if x[i : i + 2] == [450, 52]:
                keys.append("450")
            if (
                l[0] == "Q"
                and x[i : i + 3] == [305, 45, 52]
                or (l, i + 1) in [("Hr07", 48), ("Pr07", 10), ("Ca03", 4)]
            ):
                keys.append("other")
            for key in keys:
                out[key].append(
                    [
                        l,
                        r[i]["seq"],
                        [v["raw"] for v in r[max(i - 4, 0) : i]],
                        [v["raw"] for v in r[i : i + 10]],
                    ]
                )
            if x[i : i + 2] != [15, 22] or not all(map(valid, r[i : i + 2])):
                continue
            for j in range(i + 3, min(i + 6, len(r))):
                gap = r[i + 2 : j]
                if not all(map(valid, r[i + 2 : j + 1])):
                    continue
                row = {
                    "line": l,
                    "start": r[i]["seq"],
                    "gap": [v["raw"] for v in gap],
                    "expanded": [expand(v["code"]) for v in gap],
                    "end": x[j],
                }
                if x[j] in (110, 13, 200):
                    out["15"].append(row)
                if x[j : j + 2] == [15, 22] and valid(r[j + 1]):
                    out["frames"].append(row)
    return out


def other(ed):
    data = list(runs(ed))
    table = {}
    for t, l, r in data:
        x = [v for v, _, _ in r]
        for i in range(2, len(r) - 2):
            if x[i] != 551 or x[i - 2 : i] in ([450, 52], [15, 22]):
                continue
            key = tuple(x[i - 2 : i] + x[i + 1 : i + 3])
            table.setdefault(key, []).append((l, r[i][2]))
    hits = []
    for t, l, r in data:
        x = [v for v, _, _ in r]
        for i in range(2, len(r) - 2):
            for j in range(i + 1, min(i + 4, len(r) - 1)):
                key = tuple(x[i - 2 : i] + x[j : j + 2])
                for line, q in table.get(key, []):
                    if line[0] != t and 551 not in x[i:j]:
                        hits.append([line, q, l, r[i][2], x[i:j]])
    return {"opportunities": sum(map(len, table.values())), "hits": hits}


if __name__ == "__main__":
    (ROOT / "loci.json").write_text(
        json.dumps(
            {
                e: {**census(e), "transfer": other(e)}
                for e in ["ceipp", "barthel", "fischer", "rrtop", "rongopy"]
            },
            indent=2,
        )
        + "\n"
    )
