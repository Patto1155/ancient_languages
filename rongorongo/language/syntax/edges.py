"""Score ordered and single-label edge predictions in held families."""

import json
from collections import Counter, defaultdict
from math import log2
from pathlib import Path

import numpy as np

from spellings.compare import expand
from transfer import runs
from variants.object_test import family

ROOT = Path(__file__).parent


def windows(data, cross=False):
    training = []
    tests = []
    for t, line, r in data:
        for width in (1, 2):
            for i in range(1, len(r) - width):
                z = r[i - 1 : i + width + 1]
                if cross and (z[0][1] == z[1][1] or z[-1][1] == z[-2][1]):
                    continue
                middle = tuple(v[0] for v in z[1:-1])
                lab = [expand(x) for x in middle]
                if width == 2 and any(len(a) != 1 for a in lab):
                    continue
                pair = tuple(x for a in lab for x in a)
                sides = (z[0][0], z[-1][0])
                if len(pair) == 1:
                    training.append((family(t), pair[0], sides))
                if len(set(pair)) == len(pair) == 2:
                    tests.append((family(t), middle, pair, sides, line, r[i][2]))
    return training, tests


class Model:
    def __init__(self, rows):
        self.n = Counter()
        self.bg = [Counter(), Counter()]
        self.c = Counter()
        for _, x, sides in rows:
            self.n[x] += 1
            for i, y in enumerate(sides):
                self.bg[i][y] += 1
                self.c[x, i, y] += 1
        self.total = sum(self.n.values())

    def gain(self, x, i, y):
        bg = (self.bg[i][y] + 1) / (self.total + len(self.bg[i]) + 1)
        return log2((self.c[x, i, y] / bg + 10) / (self.n[x] + 10))

    def score(self, pair, sides):
        a, b = pair
        if min(self.n[a], self.n[b]) < 5:
            return None
        l, r = sides
        al, ar, bl, br = (
            self.gain(a, 0, l),
            self.gain(a, 1, r),
            self.gain(b, 0, l),
            self.gain(b, 1, r),
        )
        return (al + br, bl + ar, al + ar, bl + br)


def summarize(rows, detail=False):
    groups = defaultdict(list)
    for row in rows:
        if row[-1] is not None:
            groups[row[1]].append(row[-1])
    result = {
        "eligible": len(rows),
        "scored": sum(map(len, groups.values())),
        "types": len(groups),
    }
    if not groups:
        return result
    means = np.array([np.mean(v, axis=0) for v in groups.values()])
    delta = means[:, 0] - means[:, 1]
    result["macro_bits"] = np.mean(means, axis=0).round(6).tolist()
    result["delta"] = round(float(delta.mean()), 6)
    result["wins"] = int((delta > 1e-10).sum())
    result["ties"] = int((abs(delta) <= 1e-10).sum())
    if detail:
        signs = np.random.default_rng(551).choice([-1, 1], size=(9999, len(delta)))
        result["flip_tail"] = (
            1 + int((abs(signs @ delta) >= abs(delta.sum()) - 1e-10).sum())
        ) / 10000
        result["by_code"] = {
            k[0]: [len(v), *m.round(6).tolist()]
            for (k, v), m in zip(groups.items(), means)
        }
    return result


def study(
    ed="ceipp", cross=False, staff=False, isolated=False, dedup=True, detail=False
):
    data = [
        (t, l, r)
        for t, l, r in runs(ed)
        if l not in ("Cb02", "Qr08")
        and (staff or t != "I")
        and (not isolated or family(t) != "shared")
    ]
    train, tests = windows(data, cross)
    scores = []
    seen = set()
    for g in sorted({r[0] for r in tests}):
        model = Model(row for row in train if row[0] != g)
        for row in tests:
            if row[0] != g or (dedup and row[:4] in seen):
                continue
            seen.add(row[:4])
            scores.append((*row, model.score(row[2], row[3])))
    compounds = [r for r in scores if len(r[1]) == 1]
    pairs = [r for r in scores if len(r[1]) == 2]
    keys = {r[2] for r in compounds if r[-1] is not None}
    d = {
        "compound": summarize(compounds, detail),
        "adjacent": summarize(pairs),
        "matched": summarize([r for r in pairs if r[2] in keys]),
    }
    if detail:
        d["rows"] = [
            [*r[:-1], None if r[-1] is None else [round(x, 6) for x in r[-1]]]
            for r in compounds
        ]
    return d


if __name__ == "__main__":
    config = {
        "primary": {"detail": True},
        "units": {"cross": True},
        "all": {"dedup": False},
        "staff": {"staff": True},
        "external": {"isolated": True},
        "barthel": {"ed": "barthel"},
        "fischer": {"ed": "fischer"},
    }
    (ROOT / "edges.json").write_text(
        json.dumps({k: study(**kw) for k, kw in config.items()}, separators=(",", ":"))
        + "\n"
    )
