"""Addresses are CEIPP component IDs. A unit can span several of them."""

import json
import re
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


sys.path.insert(0, str(ROOT))
from parallels.align import smith_waterman


def targets(db):
    queue = defaultdict(set)
    for (mid,) in db.execute(
        "SELECT DISTINCT ceipp_id FROM discrepancy_queue WHERE kind='disputed'"
    ):
        queue[mid].add("dispute")
    for line in ("Ca06", "Ca07", "Ca08", "Ia01", "Ia04", "Ia14", "Gv06"):
        marks = db.execute(
            "SELECT id,code FROM marks WHERE line=? ORDER BY seq", ("ceipp/" + line,)
        ).fetchall()
        if line.startswith("I"):
            hits = [
                i
                for i in range(len(marks) - 1)
                if (marks[i][1], marks[i + 1][1]) == (11, 76)
            ]
            if len(hits) != 1:
                raise ValueError(line)
            marks = marks[hits[0] - 4 : hits[0] + 6]
        if line == "Gv06":
            marks = marks[2:12]
        for mid, _ in marks:
            queue[mid].add({"I": "staff", "C": "mamari", "G": "gap"}[line[0]])
    alignment = json.loads((ROOT / "parallels/local/alignments.json").read_text())
    for pair in alignment["top_substitutions"]:
        if (pair["code_a"], pair["code_b"]) not in {(44, 739), (600, 606), (10, 540)}:
            continue
        for ex in pair["examples"]:
            a, b, l, x, y, r = re.fullmatch(
                r"(\S+) vs (\S+): (\d+) \[(\d+)/(\d+)\] (\d+)", ex
            ).groups()
            rows = [
                db.execute(
                    """SELECT id,code FROM marks WHERE line=? AND status='numbered'
                       AND code NOT IN (0,999) ORDER BY seq""",
                    (line,),
                ).fetchall()
                for line in (a, b)
            ]
            _, pairs, i, j = smith_waterman(*[[m[1] for m in row] for row in rows])
            found = False
            for idx, (u, v) in enumerate(pairs):
                if 0 < idx < len(pairs) - 1 and pairs[idx - 1 : idx + 2] == [
                    (int(l), int(l)),
                    (int(x), int(y)),
                    (int(r), int(r)),
                ]:
                    queue[rows[0][i][0]].add("parallel")
                    queue[rows[1][j][0]].add("parallel")
                    found = True
                i += u is not None
                j += v is not None
            if not found:
                raise ValueError(ex)
    return {k: sorted(v) for k, v in sorted(queue.items())}
