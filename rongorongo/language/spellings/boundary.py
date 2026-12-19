"""Independent CEIPP enumeration including uncertain marks and line joins."""

import json
import re
import sqlite3

from spellings.compare import ROOT
from spellings.cover import covers, hits
from transfer import ATLAS_DB


def adjacent(a, b):
    if a[0] == b[0]:
        return b[1] == a[1] + 1
    m, n = [re.fullmatch(r"(.+?)([0-9]+)", x[0]) for x in (a, b)]
    return bool(m and n and m[1] == n[1] and int(n[2]) == int(m[2]) + 1 and b[1] == 1)


def audit(rows, flags=False, join=False):
    run = []
    last = None
    out = []
    for r in rows:
        if run and (not adjacent(run[-1], r) or (not join and run[-1][0] != r[0])):
            run = []
            last = None
        if r[2] in (None, 0, 999) or not (
            r[3] == "numbered" or flags and r[3] == "flagged"
        ):
            run = []
            last = None
            continue
        run.append(r)
        if len(run) < 2 or (run[-2][2], run[-1][2]) != (15, 22):
            continue
        if last is not None:
            part = run[last:]
            out.append(
                {
                    "start": part[0][:2],
                    "end": part[-2][:2],
                    "gap": [z[2] for z in part[2:-2]],
                    "flagged": [z[:2] for z in part if z[3] == "flagged"],
                }
            )
        last = len(run) - 2
    gaps = [o["gap"] for o in out]
    models = list(covers(gaps))
    return {
        "n": len(out),
        "distinct": len(set(map(tuple, gaps))),
        "matches": hits(gaps, {8, 81, 82, 551, 553}),
        "shortest": [m for m in models if len(m) == min(map(len, models))],
        "intervals": out,
    }


if __name__ == "__main__":
    with sqlite3.connect(f"file:{ATLAS_DB}?mode=ro", uri=True) as db:
        rows = db.execute(
            "select label,seq,code,status from marks join lines on lines.id=marks.line where edition='ceipp' order by item,label,seq"
        ).fetchall()
    results = {
        f"flags={f},join={j}": audit(rows, f, j)
        for f in (False, True)
        for j in (False, True)
    }
    (ROOT / "boundary.json").write_text(json.dumps(results, indent=2) + "\n")
