#!/usr/bin/env python3
"""Known-answer transfer to synthetic writing. Run with python3 -B benchmark.py."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass, replace
from functools import lru_cache
from hashlib import sha256
import json
import math
from pathlib import Path
from random import Random
from statistics import mean

from morpheme_structure import (
    CHANTS_TXT, LEXICON_JSON, load_rapanui_corpora, normalize_rapanui_word,
    syllabify_word,
)


TARGETS = ("a", "e", "he", "i", "ka", "ki", "ko", "o", "te")
SEEDS = (11, 23, 37, 53, 71)
POOL_SIZE = 15
CHANCE_DRAWS = 999
REFERENCE_CHAPTERS = {
    "03nounsverbs.tex", "05nounphrase.tex", "07verbphrase.tex",
    "09nonverbalclauses.tex", "11combiningclauses.tex",
}
OUTPUT = Path(__file__).with_name("benchmark.json")


@dataclass(frozen=True)
class Noise:
    logogram: float = 1.0
    variant: float = 0.0
    ligature: float = 0.0
    damage: float = 0.0
    omission: float = 0.0
    repetition: float = 0.0
    error: float = 0.0


def stages():
    mixed = Noise(logogram=0.35)
    variant = replace(mixed, variant=0.25)
    ligature = replace(variant, ligature=0.10)
    damage = replace(ligature, damage=0.12)
    omission = replace(damage, omission=0.15)
    repetition = replace(omission, repetition=0.25)
    return {
        "word_cipher": Noise(),
        "cv_only": Noise(logogram=0.0),
        "mixed": mixed,
        "variant": variant,
        "ligature": ligature,
        "damage": damage,
        "omission": omission,
        "repetition": repetition,
        "error": replace(repetition, error=0.08),
    }


def load_splits():
    examples, _, chants = load_rapanui_corpora()
    records = json.loads(LEXICON_JSON.read_text(encoding="utf-8"))["kieviet_examples"]
    # Reproduce the loader's word-line filter before associating chapter labels.
    retained = []
    for record in records:
        words = tuple(filter(None, map(normalize_rapanui_word, record.get("vernacular", "").split())))
        if words:
            retained.append((record["file"], words))
    if [words for _, words in retained] != list(map(tuple, examples)):
        raise ValueError("Kieviet chapter labels do not align with loader output")
    reference = tuple(dict.fromkeys(words for chapter, words in retained
                                    if chapter in REFERENCE_CHAPTERS))
    seen = set(reference)
    chapter_test = tuple(dict.fromkeys(words for chapter, words in retained
                                       if chapter not in REFERENCE_CHAPTERS and words not in seen))
    seen.update(chapter_test)
    chant_test = tuple(dict.fromkeys(tuple(words) for words in chants if tuple(words) not in seen))
    if not all((reference, chapter_test, chant_test)):
        raise ValueError("Benchmark requires nonempty Kieviet and chant inputs")
    return reference, {"kieviet_held_chapters": chapter_test, "chants": chant_test}


def shuffled(lines, seed):
    rng = Random(seed)
    words = [word for line in lines for word in line]
    rng.shuffle(words)
    stream = iter(words)
    return [tuple(next(stream) for _ in line) for line in lines]


def encode(lines, noise, seed):
    """Return anonymous visible units and a separate, evaluator-only type key."""
    vocab = sorted({word for line in lines for word in line})
    cv = {word: tuple(syllabify_word(word)) or ("?",) for word in vocab}
    syllables = sorted({syllable for units in cv.values() for syllable in units})
    glyphs = list(range(1, 1 + len(vocab) + len(syllables)))
    Random(seed).shuffle(glyphs)
    word_sign = {word: (glyph,) for word, glyph in zip(vocab, glyphs)}
    syllable_sign = dict(zip(syllables, glyphs[len(vocab):]))
    cv_sign = {word: tuple(syllable_sign[s] for s in units) for word, units in cv.items()}
    key = defaultdict(set)
    for word in vocab:
        if noise.logogram > 0:
            key[word_sign[word]].add(word)
        if noise.logogram < 1:
            key[cv_sign[word]].add(word)

    selection, alteration, layout = (Random(seed + offset) for offset in (100, 200, 300))
    gap, ligatures, visible = 0, {}, []
    variant_offset = len(glyphs)
    for line in lines:
        units = []
        repeat_draw = layout.random()
        start = layout.randrange(len(line))
        length = layout.randint(2, 8)
        end = min(start + length, len(line))
        if repeat_draw < noise.repetition:
            line = line[:end] + line[start:end] + line[end:]
        for word in line:
            is_logogram = selection.random() < noise.logogram
            omitted = selection.random() < noise.omission
            unit = []
            for glyph in word_sign[word] if is_logogram else cv_sign[word]:
                variant = alteration.random() < noise.variant
                damaged = alteration.random() < noise.damage
                error = alteration.random() < noise.error
                substitute = alteration.choice(glyphs)
                if error:
                    glyph = substitute
                unit.append(gap if damaged else glyph + variant * variant_offset)
            if omitted:
                continue
            merge = layout.random() < noise.ligature
            if units and merge and units[-1][-1] != gap and unit[0] != gap:
                # Fuse the two boundary glyphs into an atomic sign and lose the word break.
                pair = (units[-1][-1], unit[0])
                ligature = ligatures.setdefault(pair, 2 * variant_offset + len(ligatures) + 1)
                units[-1] = units[-1][:-1] + (ligature,) + tuple(unit[1:])
            else:
                units.append(tuple(unit))
        visible.append(tuple(units))

    truth = {}
    for unit in {unit for line in visible for unit in line}:
        if all(0 < glyph <= 2 * variant_offset for glyph in unit):
            canonical = tuple((glyph - 1) % variant_offset + 1 for glyph in unit)
            owners = key.get(canonical, ())
            if len(owners) == 1:
                truth[unit] = next(iter(owners))
    return visible, truth


def profiles(lines):
    counts = Counter(unit for line in lines for unit in line)
    ranked = sorted(counts, key=lambda unit: (-counts[unit], unit))
    common = set(ranked[:POOL_SIZE])
    total = sum(counts.values())
    starts, ends = Counter(), Counter()
    left, right = defaultdict(Counter), defaultdict(Counter)
    for line in lines:
        if line:
            starts[line[0]] += 1
            ends[line[-1]] += 1
        for first, second in zip(line, line[1:]):
            right[first][second] += 1
            left[second][first] += 1
    boundary_rate = sum(starts.values()) / total
    common_rate = sum(counts[unit] for unit in common) / total

    def context(neighbors):
        support = sum(neighbors.values())
        concentration = sum(n * (n - 1) for n in neighbors.values()) / (support * (support - 1) + 20)
        common_share = (sum(n for unit, n in neighbors.items() if unit in common) + 5 * common_rate)
        return (math.sqrt(concentration), common_share / (support + 5) - common_rate)

    return ranked, {
        unit: (
            math.log(n / total),
            math.log((starts[unit] + 5 * boundary_rate) / ((n + 5) * boundary_rate)),
            math.log((ends[unit] + 5 * boundary_rate) / ((n + 5) * boundary_rate)),
            *context(left[unit]), *context(right[unit]),
        )
        for unit, n in counts.items()
    }


def match(reference, candidates, observed, frequency_only=False):
    """Minimum-distance injective assignment, including distractor candidates."""
    scales = (0.8, 1.2, 1.2, 0.2, 0.25, 0.2, 0.25)
    if frequency_only:
        scales = scales[:1]
    costs = [
        [sum(((a - b) / scale) ** 2
             for a, b, scale in zip(reference[word], observed[unit], scales))
         for unit in candidates]
        for word in TARGETS
    ]

    @lru_cache(maxsize=None)
    def solve(index, used):
        if index == len(TARGETS):
            return 0.0, ()
        best = (math.inf, ())
        for candidate, cost in enumerate(costs[index]):
            bit = 1 << candidate
            if not used & bit:
                rest, suffix = solve(index + 1, used | bit)
                best = min(best, (cost + rest, (candidate,) + suffix))
        return best

    return tuple(candidates[i] for i in solve(0, 0)[1])


def evaluate(lines, reference, noise, seed):
    visible, truth = encode(lines, noise, seed)
    ranked, observed = profiles(visible)
    candidates = ranked[:POOL_SIZE]
    if len(candidates) < len(TARGETS):
        raise ValueError("Too few visible types for injective matching")

    def hits(assignment):
        return [word for word, unit in zip(TARGETS, assignment) if truth.get(unit) == word]

    recovered = hits(match(reference, candidates, observed))
    baseline = hits(match(reference, candidates, observed, frequency_only=True))
    candidate_words = [truth.get(unit) for unit in candidates]
    rng = Random(seed + 400)
    randomized = [len(hits(rng.sample(candidates, len(TARGETS)))) for _ in range(CHANCE_DRAWS)]
    return {
        "correct": len(recovered),
        "recovered": recovered,
        "frequency_only": len(baseline),
        "eligible": len(set(TARGETS).intersection(candidate_words)),
        "chance_expected": sum(word in TARGETS for word in candidate_words) / len(candidates),
        "chance_p_ge": (1 + sum(score >= len(recovered) for score in randomized)) / (1 + CHANCE_DRAWS),
    }


def run():
    reference, tests = load_splits()
    _, known_profiles = profiles(reference)
    result = {
        "targets": TARGETS,
        "candidate_pool_size": POOL_SIZE,
        "seeds": SEEDS,
        "chance_draws_per_run": CHANCE_DRAWS,
        "input_sha256": {path.name: sha256(path.read_bytes()).hexdigest()
                         for path in (LEXICON_JSON, CHANTS_TXT)},
        "reference_chapters": sorted(REFERENCE_CHAPTERS),
        "sizes": {name: {"lines": len(lines), "tokens": sum(map(len, lines))}
                  for name, lines in {"reference": reference, **tests}.items()},
        "splits": {},
    }
    for name, lines in tests.items():
        rows = {}
        for stage, noise in stages().items():
            runs = [evaluate(lines, known_profiles, noise, seed) for seed in SEEDS]
            controls = [evaluate(shuffled(lines, seed + 500), known_profiles, noise, seed)
                        for seed in SEEDS]
            fields = ("correct", "frequency_only", "eligible", "chance_expected")
            rows[stage] = {
                "rates": vars(noise),
                "means": {field: round(mean(row[field] for row in runs), 3) for field in fields},
                "shuffled_correct": [row["correct"] for row in controls],
                "runs": runs,
            }
        result["splits"][name] = rows
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=OUTPUT)
    args = parser.parse_args()
    args.output.write_text(json.dumps(run(), separators=(",", ":")) + "\n", encoding="utf-8")
