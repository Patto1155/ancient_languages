"""Frozen experiment for the operational mark-function proxies."""
import argparse
from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path
from random import Random
import sys

import numpy as np

from benchmark import CHANTS_TXT, LEXICON_JSON, load_splits
from .generator import ROLES, canvas, shuffle_sites, trial
from .predictor import Background, Centroids, FREQUENCY, GEOMETRY, MODES, SEQUENCE

COUNTS = (4, 10, 30, 60)
FIT_SEEDS = tuple(range(101, 121))
HOLDOUT_SEEDS = tuple(range(1001, 1021))
TRIALS_PER_SEED = 12
HERE = Path(__file__).resolve().parent


def replicate(source, seed):
    inscription, pools = canvas(source, seed)
    background = Background(inscription)
    eligible = {role: len(pools[role]) for role in ROLES}
    metrics = {
        "signs": background.length, "physical_lines": len(inscription.lines),
        "eligible_gaps": len(inscription.gaps), "rule_support": eligible,
        "damage_signs": sum(line.count(0) for line in inscription.lines),
    }
    rng = Random(seed + 40_000)
    control = Random(seed + 50_000)
    for count in COUNTS:
        if min(eligible.values()) < count:
            continue
        for _ in range(TRIALS_PER_SEED):
            for role in ROLES:
                sample = trial(inscription, pools, role, count, rng)
                shuffled = shuffle_sites(sample, control)
                yield count, role, background.features(sample), background.features(shuffled)
    return metrics


def data(source, seeds):
    batches = defaultdict(list)
    metrics = []
    for seed in seeds:
        rows = replicate(source, seed)
        while True:
            try:
                count, role, features, shuffled = next(rows)
                batches[count].append((seed, role, features, shuffled))
            except StopIteration as stopped:
                metrics.append(stopped.value)
                break
    return batches, metrics


def scores(reference, holdout, source_seed):
    result = {}
    for count in COUNTS:
        train = [(role, features) for _, role, features, _ in reference[count]]
        test = holdout[count]
        n_fit = {role: sum(y == role for y, _ in train) for role in ROLES}
        result[count] = {"fit_per_role": n_fit, "controls": {}}
        if min(n_fit.values()) == 0 or not test:
            continue
        models = {mode: Centroids(ROLES, mode).fit(train) for mode in MODES}
        rng = Random(source_seed + count)
        for method in (*MODES, "shuffled_sites", "uniform_guess"):
            matrix = np.zeros((len(ROLES), len(ROLES)), dtype=int)
            by_seed = defaultdict(list)
            for seed, expected, features, shuffled in test:
                if method == "uniform_guess":
                    predicted = rng.choice(ROLES)
                else:
                    mode = "full" if method == "shuffled_sites" else method
                    predicted = models[mode].predict(shuffled if method == "shuffled_sites" else features)
                matrix[ROLES.index(expected), ROLES.index(predicted)] += 1
                by_seed[seed].append((expected, expected == predicted))
            totals = matrix.sum(axis=1)
            recalls = [round(hit / total, 5) if total else None
                       for hit, total in zip(matrix.diagonal(), totals)]
            # Cluster bootstrap over writer/damage seeds, conditional on this fixed text.
            seed_recalls = np.asarray([
                [np.mean([hit for role, hit in by_seed[seed] if role == label])
                 for label in ROLES]
                for seed in sorted(by_seed)
            ])
            bootstrap = np.random.default_rng(source_seed + 2 * count)
            draws = bootstrap.integers(len(seed_recalls), size=(999, len(seed_recalls)))
            boot_recalls = seed_recalls[draws].mean(axis=1)
            result[count]["controls"][method] = {
                "confusion": matrix.tolist(),
                "recall": recalls,
                "macro_recall": round(float(np.mean(recalls)), 5) if all(totals) else None,
                "test_seeds": len(seed_recalls),
                "seed_bootstrap_accuracy_95": np.round(
                    np.quantile(boot_recalls.mean(axis=1), [.025, .975]), 5).tolist(),
                "seed_bootstrap_recall_95": np.round(
                    np.quantile(boot_recalls, [.025, .975], axis=0).T, 5).tolist(),
            }
    return result


def check_freeze():
    manifest = (HERE / "frozen.sha256").read_text().splitlines()
    for line in manifest:
        expected, name = line.split(maxsplit=1)
        if sha256((HERE / name).read_bytes()).hexdigest() != expected:
            raise ValueError(f"Frozen benchmark file changed: {name}")


def run(development=False):
    reference, holdouts = load_splits()
    sources = {"kieviet_reference": reference} if development else holdouts
    training, train_metrics = data(reference, FIT_SEEDS if not development else FIT_SEEDS[:3])
    result = {
        "protocol": "functional_proxies_v1",
        "source_sha256": {p.name: sha256(p.read_bytes()).hexdigest()
                          for p in (CHANTS_TXT, LEXICON_JSON)},
        "role_order": ROLES,
        "analysis": "development" if development else "holdout",
        "features": FREQUENCY + SEQUENCE + GEOMETRY,
        "fit_seeds": FIT_SEEDS if not development else FIT_SEEDS[:3],
        "trials_per_seed_per_role": TRIALS_PER_SEED,
        "fit_corpus": train_metrics,
        "test": {},
    }
    for split, source in sources.items():
        offset = 100 if split == "chants" else 0
        seeds = tuple(seed + offset for seed in HOLDOUT_SEEDS)
        if development:
            seeds = (501, 502, 503)
        holdout, metrics = data(source, seeds)
        result["test"][split] = {
            "seeds": seeds, "source_phrases": len(source),
            "source_words": sum(map(len, source)),
            "corpus": metrics, "scores": scores(training, holdout, seeds[0] + 90_000),
        }
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--development", action="store_true")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if not args.development:
        check_freeze()
    output = json.dumps(run(args.development), indent=2, allow_nan=False) + "\n"
    if args.output:
        args.output.write_text(output, encoding="utf-8")
    else:
        sys.stdout.write(output)
