"""Post-score robustness of compound edge evidence."""

import json
from math import log2

from syntax.edges import ROOT, Model, summarize, windows
from transfer import runs
from variants.object_test import family


def mix(scores):
    if scores is None:
        return None
    # Input totals cannot recover mixtures of the two separate edges.
    return [log2(0.9 + 0.1 * 2**s) for s in scores]


class Partial(Model):
    def gain(self, x, i, y):
        return mix([super().gain(x, i, y)])[0]


def check(ed="ceipp", cross=False, external=False):
    data = [
        (t, l, r)
        for t, l, r in runs(ed)
        if t != "I"
        and l not in ("Cb02", "Qr08")
        and (not external or family(t) != "shared")
    ]
    train, tests = windows(data, cross)
    td = {}
    for r in tests:
        if len(r[1]) == 1:
            td.setdefault(r[:4], r)
    output = {}
    for model in [Model, Partial]:
        rows = []
        for g in sorted({r[0] for r in td.values()}):
            m = model(r for r in train if r[0] != g)
            rows.extend((*r, m.score(r[2], r[3])) for r in td.values() if r[0] == g)
        output[model.__name__] = summarize(rows)
    if external:
        return output
    target = [r for r in td.values() if r[1] == (551,)]
    sides = [{r[3][j] for r in target} for j in range(2)]
    output["contributors"] = []
    for t, l, r in data:
        if family(t) == "shared":
            continue
        for i in range(1, len(r) - 1):
            triples, _ = windows([(t, l, r[i - 1 : i + 2])], cross)
            for _, x, p in triples:
                if x in ("h381", "h8") and any(y in sides[j] for j, y in enumerate(p)):
                    output["contributors"].append(
                        [l, r[i][2], x, [a for a, _, _ in r[i - 1 : i + 2]]]
                    )
    output["drop"] = {}
    for drop in ["none", *sorted({t for t, _, _ in train if t != "shared"})]:
        m = Model(r for r in train if r[0] not in ("shared", drop))
        output["drop"][drop] = {
            "overall": summarize([(*r, m.score(r[2], r[3])) for r in target]),
            "52_3": m.score(("h8", "h381"), (52, 3)),
        }
    return output


if __name__ == "__main__":
    (ROOT / "diagnose.json").write_text(
        json.dumps(
            {
                k: check(**v)
                for k, v in {
                    "ceipp": {},
                    "external": {"external": True},
                    "cross": {"cross": True},
                    "barthel": {"ed": "barthel"},
                    "fischer": {"ed": "fischer"},
                }.items()
            },
            indent=2,
        )
        + "\n"
    )
