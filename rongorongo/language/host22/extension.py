from itertools import groupby
from pathlib import Path
import json
from marks22.study import records, valid


def study(ed):
    out = {}
    rows = records(ed)
    for side in [-1, 1]:
        series = []
        for line, g in groupby(rows, key=lambda r: r["label"]):
            if line.startswith("S"):
                continue
            r = list(g)
            for i, a in enumerate(r):
                if a["code"] != 607 or not valid(a) or not 0 <= i + side < len(r):
                    continue
                b = r[i + side]
                if valid(b) and b["seq"] == a["seq"] + side:
                    series.append((line, a["seq"], b["code"], b["raw"]))
        out["left" if side < 0 else "right"] = dict(
            total=len(series),
            forms=[s for s in series if s[2] in (5, 22)],
            h=[s for s in series if s[3].endswith("h")],
        )
    return out


if __name__ == "__main__":
    Path(__file__).with_name("extension.json").write_text(
        json.dumps(
            {e: study(e) for e in ("barthel", "fischer", "ceipp", "rongopy", "rrtop")},
            indent=2,
        )
        + "\n"
    )
