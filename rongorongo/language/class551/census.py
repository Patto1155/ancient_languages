"""Count direct attestations and adjacent component candidates by edition."""

import json
import sqlite3
from itertools import groupby
from pathlib import Path

from spellings.compare import expand
from transfer import ATLAS_DB
from variants.object_test import family

ROOT = Path(__file__).parent


def valid(r):
    return r[5] == "numbered" and r[4] not in (None, 0, 999)


def scan(rows):
    out = {}
    for (ed, t, l), g in groupby(rows, key=lambda r: r[:3]):
        d = out.setdefault(ed, {"direct": [], "pairs": [], "X": []})
        line = list(g)
        if t == "X":
            d["X"].append([l, [r[6] for r in line]])
        for i, r in enumerate(line):

            def event(n, t=t, l=l, r=r, line=line, i=i):
                return {
                    "item": t,
                    "family": family(t),
                    "line": l,
                    "seq": r[3],
                    "raw": [s[6] for s in line[i : i + n]],
                    "status": r[5],
                    "left": [s[6] for s in line[max(0, i - 2) : i]],
                    "right": [s[6] for s in line[i + n : i + n + 2]],
                }

            if r[4] == 551 or "551" in r[6]:
                d["direct"].append(event(1))
            if i + 1 == len(line):
                continue
            s = line[i + 1]
            if not (valid(r) and valid(s)) or s[3] != r[3] + 1 or 551 in (r[4], s[4]):
                continue
            a, b = expand(r[4]), expand(s[4])
            for x, y in [("h8", "h381"), ("h381", "h8")]:
                if x in a and y in b:
                    d["pairs"].append(
                        {
                            **event(2),
                            "order": [x, y],
                            "exact": a == [x] and b == [y],
                            "unit": r[7] == s[7],
                        }
                    )
    return out


if __name__ == "__main__":
    with sqlite3.connect(f"file:{ATLAS_DB}?mode=ro", uri=True) as db:
        d = scan(
            db.execute(
                "select edition,item,label,seq,code,status,raw,unit from marks join lines on lines.id=marks.line order by edition,item,label,seq"
            )
        )
    (ROOT / "census.json").write_text(json.dumps(d, indent=2) + "\n")
