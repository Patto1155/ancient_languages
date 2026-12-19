"""Retrospective variant transfer. Run from language with python3 -m variants.object_test."""

from collections import Counter, defaultdict
import json
from pathlib import Path
from scipy.stats import binomtest
from transfer import runs, GRAPHEME_MAP

SHARED = set("ABEGHKPQR")
ROOT = Path(__file__).parent
MAP = {r["code"]: r["graphemes"] for r in json.loads(GRAPHEME_MAP.read_text())["tier1"]}
PAIRS = [i for i in range(2, 10) if 400 + i in MAP and MAP[400 + i] == MAP.get(600 + i)]


def load(edition, dedup=False):
    events = [
        (t, l, x % 100, x // 100)
        for t, l, r in runs(edition)
        for x, _, _ in r
        if x // 100 in (4, 6) and x % 100 in [0, 30, 70, *PAIRS]
    ]
    return list(dict.fromkeys(events)) if dedup else events


def family(t):
    return "shared" if t in SHARED else t


def evaluate(events, group="isolated", suffixes=PAIRS):
    bases = defaultdict(Counter)
    for t, l, i, y in events:
        if i == 0:
            bases[t][y] += 1
    outcomes = defaultdict(Counter)
    confusion = Counter()
    eligible = Counter()
    baseline = {}
    for t, l, i, y in events:
        if (
            i not in suffixes
            or ("shared" if t in SHARED else "staff" if t == "I" else "isolated")
            != group
        ):
            continue
        eligible[t] += 1
        if bases[t][4] == bases[t][6]:
            continue
        pred = 4 if bases[t][4] > bases[t][6] else 6
        if (t, i) not in baseline:
            train = Counter(
                b
                for a, _, j, b in events
                if i == j and family(a) != family(t) and a != "I"
            )
            baseline[t, i] = 4 if train[4] > train[6] else 6
        ref = baseline[t, i]
        outcomes[t].update(n=1, correct=int(y == pred), baseline=int(y == ref))
        confusion[f"{y}->{pred}"] += 1
    wins = sum(c["correct"] > c["baseline"] for c in outcomes.values())
    losses = sum(c["correct"] < c["baseline"] for c in outcomes.values())
    recalls = [
        confusion[f"{a}->{a}"] / n
        for a in [4, 6]
        if (n := sum(confusion[f"{a}->{b}"] for b in [4, 6]))
    ]
    return dict(
        eligible=eligible,
        bases={t: [bases[t][4], bases[t][6]] for t in eligible},
        outcomes=outcomes,
        total=sum(outcomes.values(), Counter()),
        confusion=confusion,
        balanced=sum(recalls) / 2 if len(recalls) == 2 else None,
        wins=wins,
        losses=losses,
        p=binomtest(wins, wins + losses, alternative="greater").pvalue
        if wins + losses
        else None,
    )


def study():
    out = {}
    for ed in ("ceipp", "barthel", "fischer"):
        events = load(ed)
        out[ed] = {g: evaluate(events, g) for g in ("isolated", "shared", "staff")}
        out[ed]["distinct"] = evaluate(load(ed, True))
        out[ed]["extension"] = evaluate(events, suffixes=[30, 70])
        out[ed]["inventory"] = {
            t: dict(Counter(100 * b + i for a, _, i, b in events if t == a))
            for t in sorted({r[0] for r in events})
        }
    return out


if __name__ == "__main__":
    (ROOT / "object.json").write_text(json.dumps(study(), indent=2) + "\n")
