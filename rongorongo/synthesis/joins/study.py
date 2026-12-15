from pathlib import Path
import sqlite3, collections as co, csv, itertools, random, math

db = sqlite3.connect(
    (Path(__file__).resolve().parents[2] / "atlas/local/atlas.sqlite").as_uri()
    + "?mode=ro",
    uri=True,
)


def lines(ed="ceipp", item="I"):
    out = {}
    for l, s, u, p, r, c, j, t in db.execute(
        "select label,seq,unit,part,raw,code,joiner,status from lines join marks on lines.id=marks.line where edition=? and item=? order by label,seq",
        (ed, item),
    ):
        out.setdefault(l, {}).setdefault(u, []).append((s, r, c, j, t))
    return out


def clean(a):
    if a[-1][-1] == "divider":
        return (999,)
    if any(m[-1] != "numbered" or m[3] == ":" for m in a):
        return ()
    x = tuple(m[2] for m in a)
    return () if 76 in x[:-1] else x


def rows(ed="ceipp", item="I"):
    for l, us in lines(ed, item).items():
        z = list(map(clean, us.values()))
        for i, a in enumerate(z[:-3]):
            b, c, e = z[i + 1 : i + 4]
            if (
                a
                and a[-1] == 76
                and b
                and c
                and b[-1] not in (76, 999)
                and c[-1] not in (76, 999)
                and e
                and e[-1] in (76, 999)
            ):
                yield l, i + 1, z[i - 1] == (999,) if i else False, a, b, c, e == (999,)


def intervals(ed="ceipp", item="I"):
    for l, us in lines(ed, item).items():
        z = list(map(clean, us.values()))
        k = None
        for i, a in enumerate(z):
            if not a:
                k = None
            elif a[-1] in (76, 999):
                if k != None:
                    yield l, k + 1, z[k], z[k + 1 : i], a
                k = i if a[-1] == 76 else None
