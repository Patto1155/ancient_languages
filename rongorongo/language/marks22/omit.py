"""Evaluate unmarked contexts without crossing gaps or using discovery lines."""

from collections import Counter, defaultdict
from itertools import groupby
import json
from marks22.study import ROOT, TARGET, records, valid, family

EXCLUDE = TARGET | {"Pv11", "Pb11", "Hv10", "Hb10"}


def study(ed, k):
    runs = []
    for l, g in groupby(records(ed), key=lambda r: r["label"]):
        if l not in EXCLUDE:
            runs.extend(list(v) for ok, v in groupby(g, key=valid) if ok)
    idx = defaultdict(list)
    for r in runs:
        for i in range(len(r) - 2 * k + 1):
            idx[tuple(v["code"] for v in r[i : i + 2 * k])].append(
                (r[i]["label"], r[i]["seq"])
            )
    out = defaultdict(Counter)
    details = []
    for r in runs:
        for i in range(k, len(r) - k):
            row = r[i]
            if row["code"] != 22:
                continue
            small = row["raw"].lstrip("0") == "22h"
            t = row["item"]
            key = tuple(v["code"] for v in r[i - k : i] + r[i + 1 : i + 1 + k])
            hits = idx.get(key, [])
            out[
                ("staff" if t == "I" else "other") + ("_h" if small else "_rest")
            ].update(
                n=1,
                same=int(any(l[0] == t for l, _ in hits)),
                cross=int(any(l[0] != t for l, _ in hits)),
                external=int(any(family(l[0]) != family(t) for l, _ in hits)),
            )
            if small:
                details.append(
                    dict(line=row["label"], seq=row["seq"], context=key, hits=hits)
                )
    return dict(counts=out, details=details)


if __name__ == "__main__":
    (ROOT / "omit.json").write_text(
        json.dumps(
            {
                e: [study(e, k) for k in (1, 2)]
                for e in ["ceipp", "rongopy", "barthel", "fischer", "rrtop"]
            },
            indent=2,
        )
        + "\n"
    )
