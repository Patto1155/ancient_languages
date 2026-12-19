"""Audit a selected family-spanning 243 frame and long unequal gaps."""

import json
import sqlite3
from collections import defaultdict

from spellings.compare import expand
from syntax.edges import ROOT
from transfer import ATLAS_DB, runs
from variants.object_test import family


def scan(data):
    left = defaultdict(list)
    tail = []
    windows = [defaultdict(list) for _ in range(2)]
    for t, l, r in data:
        x = [a for a, u, q in r]
        for i, (a, u, q) in enumerate(r):
            if i and expand(a):
                left[a].append((family(t), x[i - 1]))
            if x[i : i + 4] == [77, 34, 522, 11]:
                tail.append([l, q, r[max(0, i - 6) : i + 7]])
            for j in (1, 2):
                if i >= 2 and i + j + 4 <= len(r):
                    windows[j - 1][tuple(x[i - 2 : i] + x[i + j : i + j + 4])].append(
                        (t, l, q, x[i : i + j])
                    )
    pool = {
        k: v for k, v in left.items() if len(v) >= 10 and len({g for g, p in v}) >= 3
    }
    hits = []
    for k, v in windows[0].items():
        for a in v:
            for b in windows[1].get(k, []):
                if family(a[0]) != family(b[0]) and a[-1][0] not in b[-1]:
                    hits.append([k, a, b])
    return {
        "eligible": len(pool),
        "fixed": {
            k: [len(v), v[0][1]] for k, v in pool.items() if len({p for g, p in v}) == 1
        },
        "tail": tail,
        "gaps": hits,
    }


def audit(ed):
    d = scan(runs(ed))
    with sqlite3.connect(f"file:{ATLAS_DB}?mode=ro", uri=True) as db:
        d["raw"] = db.execute(
            """SELECT label,m.seq,m.raw,m.status,p.raw,p.status,p.unit=m.unit FROM marks m JOIN lines ON lines.id=m.line LEFT JOIN marks p ON p.line=m.line AND p.seq=m.seq-1 WHERE edition=? AND m.code=243 ORDER BY label,m.seq""",
            (ed,),
        ).fetchall()
    return d


if __name__ == "__main__":
    (ROOT / "frame243.json").write_text(
        json.dumps(
            {e: audit(e) for e in ("ceipp", "barthel", "fischer", "rongopy", "rrtop")},
            indent=2,
        )
        + "\n"
    )
