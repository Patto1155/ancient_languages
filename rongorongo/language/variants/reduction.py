"""Cross-tablet search for short spellings of alternating series."""

from collections import defaultdict
import json
from transfer import runs
from variants.object_test import ROOT, family
from variants.series import windows

EXCLUDE = {"Cb02", "Qr08", "Pr08", "Hr08"}


def forms(a, b, c, x):
    return {
        "last": (a, b, c, x),
        "first": (a, x, b, c),
        "middle": (a, b, x, c),
        "none": (a, b, c),
    }


def search(data, fold):
    index = defaultdict(list)
    queries = []
    for t, l, r in data:
        seq = [600 if fold and x == 400 else x for x, _, _ in r]

        def address(i, k):
            return (
                t,
                l,
                r[i][2],
                seq[i - 1] if i else None,
                seq[i + k] if i + k < len(seq) else None,
            )

        for k in [3, 4]:
            for i in range(len(seq) - k + 1):
                index[tuple(seq[i : i + k])].append(address(i, k))
        for row in windows(l, r):
            i = row["start"] - r[0][2]
            a, x, b, _, c, _ = seq[i : i + 6]
            queries.append((address(i, 6), forms(a, b, c, x)))
    out = {}
    for name in forms(1, 2, 3, 4):
        hits = []
        for origin, variants in queries:
            for match in index[variants[name]]:
                if match[0] == origin[0]:
                    continue
                hits.append(
                    dict(
                        source=origin,
                        target=match,
                        related=family(origin[0]) == family(match[0]),
                        anchored=None not in origin[3:] and origin[3:] == match[3:],
                    )
                )
        out[name] = dict(
            n=len(hits),
            anchored=sum(h["anchored"] for h in hits),
            related=sum(h["related"] for h in hits),
            hits=hits,
        )
    return dict(queries=len(queries), results=out)


if __name__ == "__main__":
    data = [r for r in runs() if r[1] not in EXCLUDE]
    (ROOT / "reduction.json").write_text(
        json.dumps(
            {k: search(data, f) for k, f in [("fold", True), ("raw", False)]}, indent=2
        )
        + "\n"
    )


def followup():
    from transfer import ATLAS_DB
    import sqlite3

    result = {}
    for ed in ["ceipp", "barthel", "fischer", "rongopy", "rrtop"]:
        result[ed] = []
        for t, l, r in runs(ed):
            for i in range(len(r) - 2):
                if [a for a, _, _ in r[i : i + 3]] == [306, 3, 1]:
                    result[ed].append(
                        dict(
                            line=l,
                            start=r[i][2],
                            codes=[a for a, _, _ in r[i : i + 9]],
                            units=[u for _, u, _ in r[i : i + 9]],
                        )
                    )
    with sqlite3.connect(f"file:{ATLAS_DB}?mode=ro", uri=True) as db:
        result["Q_end"] = db.execute("""SELECT seq,code,status FROM lines JOIN marks
            ON lines.id=marks.line WHERE edition='ceipp' AND label='Qr01' AND seq>=11
            ORDER BY seq""").fetchall()
    return result


if __name__ == "__main__":
    (ROOT / "followup.json").write_text(json.dumps(followup(), indent=2) + "\n")
