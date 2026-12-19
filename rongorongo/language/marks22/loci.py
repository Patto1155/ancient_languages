"""Addresses for the local readings and their counters."""

from itertools import groupby
import json
from marks22.study import ROOT, records


def extract(ed):
    result = {}
    for line, group in groupby(records(ed), key=lambda r: r["label"]):
        rows = list(group)
        if line in ("Cb02", "Cb04"):
            result[line] = [
                (r["seq"], r["raw"], r["unit"]) for r in rows if 17 <= r["seq"] <= 30
            ]
        if line in ("Pv11", "Hv10", "Pb11", "Hb10"):
            result[line] = [
                [r["raw"] for r in rows[i - 3 : i + 6]]
                for i, v in enumerate(rows)
                if v["code"] == 224
            ]
        if line in ("Qr08", "Hr08", "Pr08", "Qa08", "Ha08", "Pa08"):
            for i in range(len(rows) - 2):
                if [v["code"] for v in rows[i : i + 3]] == [711, 300, 5]:
                    result[line] = [
                        (r["seq"], r["raw"], r["unit"]) for r in rows[i : i + 17]
                    ]
    return result


if __name__ == "__main__":
    (ROOT / "loci.json").write_text(
        json.dumps(
            {ed: extract(ed) for ed in ["ceipp", "barthel", "fischer", "rrtop"]},
            indent=2,
        )
        + "\n"
    )
