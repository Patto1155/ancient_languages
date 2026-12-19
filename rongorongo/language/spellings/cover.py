"""Enumerate exact covers by raw number, without component or order information."""

import json

from spellings.compare import ROOT, expand


def hits(gaps, chosen):
    return sum(sum(x in chosen for x in g) == 1 for g in gaps)


def covers(gaps, chosen=frozenset()):
    pending = []
    forbidden = set()
    for g in gaps:
        n = sum(x in chosen for x in g)
        if n > 1:
            return
        if n:
            forbidden.update(g)
        else:
            pending.append(set(g))
    if not pending:
        yield sorted(chosen)
        return
    for x in sorted(min(pending, key=len) - forbidden):
        yield from covers(gaps, chosen | {x})


def study(rows):
    gaps = [r["gap"] for r in rows]
    target = {x for g in gaps for x in g if "h8" in expand(x)}
    solutions = sorted(covers(gaps), key=lambda s: (len(s), s))
    folds = {}
    for item in sorted({r["line"][0] for r in rows}):
        train = [r["gap"] for r in rows if r["line"][0] != item]
        test = [r["gap"] for r in rows if r["line"][0] == item]
        models = list(covers(train))
        size = min(map(len, models))
        folds[item] = {
            "n": len(test),
            "predictions": [
                {"model": m, "correct": hits(test, m)} for m in models if len(m) == size
            ],
        }
    deletions = []
    for i, r in enumerate(rows):
        models = list(covers(gaps[:i] + gaps[i + 1 :]))
        size = min(map(len, models))
        deletions.append(
            {
                "removed": [r["line"], r["seq"]],
                "shortest": [m for m in models if len(m) == size],
            }
        )
    return {
        "deletions": deletions,
        "solutions": solutions,
        "ablation": {x: hits(gaps, target - {x}) for x in sorted(target)},
        "folds": folds,
    }


if __name__ == "__main__":
    data = json.loads((ROOT / "frame.json").read_text())
    (ROOT / "cover.json").write_text(
        json.dumps(
            {k: study(v["forward"]["frames"]) for k, v in data.items()}, indent=2
        )
        + "\n"
    )
