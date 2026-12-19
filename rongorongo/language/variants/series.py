"""Exhaustive collisions between six-component alternating windows."""

from itertools import combinations, permutations
from collections import defaultdict, Counter
import json
import sqlite3
from transfer import runs, ATLAS_DB
from variants.object_test import ROOT, SHARED, family
from variants.context_rank import assess, triples, scores


def windows(line, r, reverse=False):
    for i in range(len(r) - 5):
        chunk = r[i : i + 6]
        if reverse:
            chunk = chunk[::-1]
        a, x, b, y, c, z = [v for v, _, _ in chunk]
        if x == y == z and len({a, b, c, x}) == 4:
            yield dict(
                line=line,
                start=r[i][2],
                args=[a, b, c],
                repeat=x,
                units=[u for _, u, _ in chunk],
            )


def collisions(rows):
    pairs = [
        (i, j)
        for (i, a), (j, b) in combinations(enumerate(rows), 2)
        if family(a["line"][0]) != family(b["line"][0]) and a["repeat"] != b["repeat"]
    ]
    unordered = [
        (i, j) for i, j in pairs if sorted(rows[i]["args"]) == sorted(rows[j]["args"])
    ]
    exact = [(i, j) for i, j in unordered if rows[i]["args"] == rows[j]["args"]]
    # Conditional order null, exact because only one unordered match occurs.
    order_null = None
    if len(unordered) == 1:
        i, j = unordered[0]
        order_null = (
            sum(list(p) == rows[j]["args"] for p in permutations(rows[i]["args"])) / 6
        )
    return dict(
        n=len(rows),
        eligible=len(pairs),
        unordered=[[rows[i], rows[j]] for i, j in unordered],
        exact=len(exact),
        order_null=order_null,
    )


def omissions(data, restricted):
    short, long = defaultdict(list), defaultdict(list)
    for t, l, r in data:
        if t not in "HPQ" or l in ("Hr08", "Pr08", "Qr08"):
            continue
        a = [600 if x == 400 else x for x, _, _ in r]
        for i in range(len(a) - 3):
            if restricted and a[i + 1] not in (600, 660):
                continue
            short[t, tuple(a[i : i + 4])].append((l, r[i][2]))
            if i + 4 < len(a):
                long[t, tuple(a[i : i + 2] + a[i + 3 : i + 5])].append(
                    (l, r[i][2], r[i + 2][0])
                )
    hits = [
        (v[0], short[b, k][0])
        for (a, k), v in long.items()
        for b in "HPQ"
        if a != b and len(v) == 1 and len(short[b, k]) == 1
    ]
    return dict(
        insertions=Counter(v[2] for v, w in hits),
        cases=[(v, w) for v, w in hits if v[2] == 22],
    )


def study(ed):
    data = list(runs(ed))
    out = {
        name: collisions([w for _, l, r in data for w in windows(l, r, rev)])
        for rev, name in [(False, "forward"), (True, "reverse")]
    }
    with sqlite3.connect(f"file:{ATLAS_DB}?mode=ro", uri=True) as db:
        out["continuation"] = db.execute(
            """SELECT seq,code,status FROM lines JOIN marks
            ON lines.id=marks.line WHERE edition=? AND label in ('Qr08','Qr8','Qa08') AND seq=32""",
            (ed,),
        ).fetchall()
        out["anchored"] = {}
        for t in "HPQ":
            label = t + {"rrtop": "a08", "rongopy": "r8"}.get(ed, "r08")
            marks = db.execute(
                """SELECT seq,code,status FROM lines JOIN marks
                ON lines.id=marks.line WHERE edition=? AND label=? ORDER BY seq""",
                (ed, label),
            ).fetchall()
            codes = [x for _, x, _ in marks]
            starts = [i for i in range(len(codes)) if codes[i : i + 3] == [711, 300, 5]]
            if len(starts) == 1:
                i = starts[0]
                j = next(
                    (k for k in range(i, len(codes)) if codes[k] in (240, 244, 246)),
                    None,
                )
                out["anchored"][label] = dict(
                    start=marks[i][0],
                    codes=codes[i:j],
                    boundary=marks[j] if j is not None else None,
                    uncertain=[
                        q for q, _, status in marks[i:j] if status != "numbered"
                    ],
                )
    out["copies"] = [
        (l, r[i][2])
        for t, l, r in data
        if t in "HP"
        for i in range(len(r))
        if [x for x, _, _ in r[i : i + 4]] in ([21, 600, 22, 660], [322, 40, 400, 7])
    ]
    train = [row for row in triples(ed) if row[0] in SHARED]
    seen = {row[2] for row in train}
    for excluded in (["Ca10", "Ca11"], ["Ca10", "Ca11", "Cb02"]):
        test = [
            (t, x, (a[0], b[0]), (a[1] == u, b[1] == u))
            for t, l, r in data
            if t == "C" and l not in excluded and not any(v == 522 for v, _, _ in r)
            for a, (x, u, _), b in zip(r, r[1:], r[2:])
            if x in (400, 600) and (a[0], b[0]) not in seen
        ]
        out["omit_" + "_".join(excluded)] = assess(test, scores(train, test, "both"))
    if ed == "ceipp":
        out["restricted"] = omissions(data, True)
        out["all"] = omissions(data, False)
    return out


if __name__ == "__main__":
    (ROOT / "series.json").write_text(
        json.dumps(
            {e: study(e) for e in ("ceipp", "barthel", "fischer", "rongopy", "rrtop")},
            indent=2,
        )
        + "\n"
    )
