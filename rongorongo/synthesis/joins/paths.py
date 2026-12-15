from align import *
import re, string
from pathlib import Path


def points(d):
    # Absolute SVG M, L, C only. Extract terminal coordinates, excluding controls.
    p = set()
    for cmd, s in re.findall("([MLC])([^MLCzZ]*)", d):
        a = list(
            map(float, re.findall(r"[-+]?(?:\d*\.\d+|\d+\.?\d*)(?:[Ee][+-]?\d+)?", s))
        )
        k = 6 if cmd == "C" else 2
        assert len(a) % k == 0
        for i in range(k, len(a) + 1, k):
            p.add(tuple(round(v, 2) for v in a[i - 2 : i]))
    return p


with (Path(__file__).parent / "vertices.tsv").open("w") as f:
    print(
        "ceipp\tcenter\tapi\tcenter\tedition\tvector_line\tcenter\tceipp_join\tapi_join\tapi_next\tshared_vertices",
        file=f,
    )
    for ed in ["barthel", "fischer"]:
        ds = {
            (l, i): d
            for l, i, d in db.execute(
                "select label,seq,drawing from marks join lines on line=lines.id where edition=?",
                (ed,),
            )
        }
        tally = co.Counter()
        for o in string.ascii_uppercase:
            idx = index(ed, o, 3)
            for l, i, m, j, k, p, q in matches(o):
                if len(idx[k]) != 1:
                    continue
                h, t, _ = idx[k][0]
                n = len(points(ds[h, t - 1]) & points(ds[h, t]))
                print(l, i, m, j, ed, h, t, p, q[2], q[3], n, sep="\t", file=f)
                tally[p, q[2], q[3], n > 0] += 1
        print(ed)
        for a, b, c in itertools.product(range(2), repeat=3):
            print(a, b, c, tally[a, b, c, True], tally[a, b, c, False])
