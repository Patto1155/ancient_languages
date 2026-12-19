"""Stress-test the frozen markbench centroids on new synthetic canvases."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from dataclasses import replace
from hashlib import sha256
import json
from pathlib import Path
from random import Random

from markbench.generator import ROLES, canvas, trial, write_marks
from markbench.predictor import Background, Centroids
from markbench.run import (
    CHANTS_TXT, FIT_SEEDS, LEXICON_JSON, TRIALS_PER_SEED, check_freeze, data, load_splits,
)

COUNTS = (4, 10)
SEEDS = {"kieviet_held_chapters": tuple(range(2001, 2007)), "chants": tuple(range(2101, 2107))}
MODES = ("sequence", "full")
CONDITIONS = {
    "unchanged": (False, False, False),
    "four_hosts": (True, False, False),
    "neutral_offset": (False, True, False),
    "permuted_geometry": (False, False, True),
    "combined": (True, True, True),
}


def four_host_pool(inscription, pools):
    """Use four distinct frequent observed left glyphs at damage-eligible sites."""
    sites = defaultdict(list)
    for index in pools["artefact"]:
        gap = inscription.gaps[index]
        sites[inscription.lines[gap.line][gap.offset - 1]].append(index)
    glyphs = sorted(sites, key=lambda glyph: (-len(sites[glyph]), glyph))[:4]
    if len(glyphs) != 4:
        raise ValueError("Fewer than four observable host types")
    return [index for glyph in glyphs for index in sites[glyph]], {
        glyph: len(sites[glyph]) for glyph in glyphs
    }


def permute_geometry(inscription, rng):
    widths = [gap.width for gap in inscription.gaps]
    clearances = [gap.upper_clearance for gap in inscription.gaps]
    rng.shuffle(widths)
    rng.shuffle(clearances)
    return replace(inscription, gaps=tuple(
        replace(gap, width=width, upper_clearance=clearance)
        for gap, width, clearance in zip(inscription.gaps, widths, clearances)
    ))


def evaluate(source, seeds, models):
    predictions = defaultdict(list)
    canvases = []
    for seed in seeds:
        inscription, pools = canvas(source, seed)
        expanded, support = four_host_pool(inscription, pools)
        enlarged = {**pools, "detached_detail": expanded}
        if min(map(len, pools.values())) < max(COUNTS):
            raise ValueError(f"Insufficient baseline support at seed {seed}")
        rendered = permute_geometry(inscription, Random(seed + 60_000))
        backgrounds = Background(inscription), Background(rendered)
        placement_rng = Random(seed + 70_000)
        canvases.append({
            "seed": seed,
            "signs": backgrounds[0].length,
            "visible_gaps": len(inscription.gaps),
            "rule_support": {role: len(pools[role]) for role in ROLES},
            "expanded_detail_host_support": support,
        })
        for count in COUNTS:
            for _ in range(TRIALS_PER_SEED):
                for role in ROLES:
                    trial_seed = placement_rng.getrandbits(64)
                    original = trial(inscription, pools, role, count, Random(trial_seed))
                    changed = original
                    if role == "detached_detail":
                        changed = trial(inscription, enlarged, role, count, Random(trial_seed))
                    for name, (hosts, offset, geometry) in CONDITIONS.items():
                        sample = changed if hosts else original
                        if offset and role == "detached_detail":
                            sample = write_marks(
                                inscription, [mark.gap for mark in sample.marks], [False] * count,
                                Random(trial_seed ^ (1 << 64)),
                            )
                        if geometry:
                            sample = replace(sample, inscription=rendered)
                        if len(sample.marks) != count or len({m.gap for m in sample.marks}) != count:
                            raise ValueError(f"Incorrect count at seed {seed}, {name}, {role}")
                        features = backgrounds[geometry].features(sample)
                        for mode in MODES:
                            predicted = models[count, mode].predict(features)
                            predictions[count, name, mode].append((seed, role, predicted))
    return {
        "canvases": canvases,
        "scores": {
            count: {
                name: {
                    mode: summarize(
                        predictions[count, name, mode], predictions[count, "unchanged", mode],
                    )
                    for mode in MODES
                }
                for name in CONDITIONS
            }
            for count in COUNTS
        },
    }


def summarize(rows, unchanged):
    confusion = Counter((role, predicted) for _, role, predicted in rows)
    support = Counter(role for _, role, _ in rows)
    changed = Counter()
    for (seed, role, predicted), (base_seed, base_role, base) in zip(rows, unchanged, strict=True):
        if (seed, role) != (base_seed, base_role):
            raise ValueError("Comparisons must pair the same seed and role")
        if predicted != base:
            changed[role] += 1
    recall = {role: confusion[role, role] / support[role] for role in ROLES}
    return {
        "trial_count": len(rows),
        "trials_per_role": dict(support),
        "macro_recall": round(sum(recall.values()) / len(ROLES), 5),
        "recall": {role: round(value, 5) for role, value in recall.items()},
        "confusion": [[confusion[actual, predicted] for predicted in ROLES] for actual in ROLES],
        "changed_from_unchanged": {role: changed[role] for role in ROLES},
    }


def run():
    check_freeze()
    reference, holdouts = load_splits()
    training, _ = data(reference, FIT_SEEDS)
    models = {
        (count, mode): Centroids(ROLES, mode).fit(
            [(role, features) for _, role, features, _ in training[count]]
        )
        for count in COUNTS
        for mode in MODES
    }
    return {
        "source_sha256": {p.name: sha256(p.read_bytes()).hexdigest()
                          for p in (CHANTS_TXT, LEXICON_JSON)},
        "role_order": ROLES,
        "fit_seeds": FIT_SEEDS,
        "fit_per_role": {count: dict(Counter(role for _, role, _, _ in training[count]))
                         for count in COUNTS},
        "trials_per_seed_per_role": TRIALS_PER_SEED,
        "test": {split: evaluate(holdouts[split], seeds, models) for split, seeds in SEEDS.items()},
    }


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    output = json.dumps(run(), indent=2, allow_nan=False) + "\n"
    if args.output:
        args.output.write_text(output, encoding="utf-8")
    else:
        print(output, end="")
