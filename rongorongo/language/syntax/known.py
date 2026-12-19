"""Known word-order calibration for the two-flank estimator."""

import itertools
import json
from pathlib import Path

import numpy as np

from benchmark import TARGETS, load_splits, shuffled
from syntax.edges import Model, summarize


def train(lines):
    model = Model(
        (None, x, (left, right))
        for line in lines
        for left, x, right in zip(line, line[1:], line[2:])
    )
    pairs = {pair for line in lines for pair in itertools.pairwise(line)}
    return model, pairs


def evaluate(lines, model, pairs):
    groups = {
        key: []
        for key in ("all", "target", "other", "novel", "novel_target", "novel_other")
    }
    windows = dict.fromkeys(
        w for line in lines for w in zip(line, line[1:], line[2:], line[3:])
    )
    for left, a, b, right in windows:
        if a == b:
            continue
        pair = a, b
        kind = "target" if a in TARGETS or b in TARGETS else "other"
        row = (None, pair, model.score(pair, (left, right)))
        groups["all"].append(row)
        groups[kind].append(row)
        if pair not in pairs and pair[::-1] not in pairs:
            groups["novel"].append(row)
            groups["novel_" + kind].append(row)
    return {key: summarize(rows) for key, rows in groups.items()}


def run():
    reference, tests = load_splits()
    model, pairs = train(reference)
    result = {
        "training_triples": model.total,
        "targets": TARGETS,
        "shuffle_seeds": [551, 649],
    }
    for name, lines in tests.items():
        observed = evaluate(lines, model, pairs)
        draws = [
            evaluate(shuffled(lines, seed), model, pairs) for seed in range(551, 650)
        ]
        for key, values in observed.items():
            valid = [d[key] for d in draws if "delta" in d[key]]
            values["shuffle_draws_scored"] = len(valid)
            if valid:
                for field in ("types", "macro_bits", "delta"):
                    values["shuffle_mean_" + field] = (
                        np.mean([d[field] for d in valid], axis=0).round(6).tolist()
                    )
                values["shuffle_delta_range"] = [
                    f(d["delta"] for d in valid) for f in (min, max)
                ]
        result[name] = observed
    return result


if __name__ == "__main__":
    Path(__file__).with_suffix(".json").write_text(json.dumps(run(), indent=2) + "\n")
