"""Held-family and held-host prediction of small component placement."""

import argparse
from collections import Counter
import csv
from dataclasses import dataclass
import hashlib
import json
from pathlib import Path

import numpy as np

from marks22.staff_geometry import PIXELS, SIZE, box, consecutive, ink_points
from variants.object_test import MAP, family


HERE = Path(__file__).resolve().parent
SCALES = np.array([0.20, 0.50, 0.50, 0.25, 0.50, 0.50, 0.50])
FOCUS = (5, 22, 64)
EXPOSED_LINES = {"Hr08", "Pr07", "Pr08", "Qr08", "Hv10", "Pv11", "Cb02", "Cb04"}


@dataclass(frozen=True)
class Event:
    id: str
    family: str
    item: str
    line: str
    left: str
    right: str
    code: int
    cell: int
    ratio: float
    features: tuple[float, ...]


def host(code):
    return "/".join(MAP.get(int(code), [f"b{code}"]))


def valid(triple):
    return (
        len({(r["edition"], r["item"]) for r in triple}) == 1
        and all(r["code"].isdigit() and int(r["code"]) not in (0, 999) for r in triple)
        and consecutive(triple)
    )


def position(center, left):
    x, y = center
    l, t, r, b = left
    vertical = max(0, min(2, int(3 * (y - t) / (b - t))))
    return 2 * vertical + int(x > r)


def features(boxes, flank_ink):
    left, mark, right = boxes
    l, t, r, b = left
    width = r - l
    height = b - t
    clearances = []
    for low, high in zip(np.linspace(t, b, 4), np.linspace(t, b, 4)[1:]):
        a, c = [xy[(low <= xy[:, 1]) & (xy[:, 1] < high), 0] for xy in flank_ink]
        clearance = (c.min() - a.max()) / width if a.size and c.size else 2
        clearances.append(clearance)
    return tuple(np.clip([
        (mark[3] - mark[1]) / height,
        (mark[2] - mark[0]) / width,
        (right[0] - r) / width,
        (right[1] - t) / height,
        *clearances,
    ], -2, 2))


def extract(rows, masks):
    opportunities = Counter()
    invalid_geometry = 0
    events = []
    for triple in zip(rows, rows[1:], rows[2:]):
        if not valid(triple):
            continue
        left, mark, right = triple
        boxes = list(map(box, triple))
        heights = [b[3] - b[1] for b in boxes]
        if min(heights[0], heights[2]) < 60:
            continue
        opportunities[left["item"]] += 1
        ratio = heights[1] / min(heights[0], heights[2])
        if ratio >= 0.60:
            continue
        inks = [ink_points(r, masks) for r in triple]
        if any(b[2] <= b[0] for b in (boxes[0], boxes[2])) or not all(p.size for p in inks):
            invalid_geometry += 1
            continue
        center = (inks[1].min(axis=0) + inks[1].max(axis=0)) / 2
        events.append(Event(
            mark["id"], family(left["item"]), left["item"], left["label"],
            host(left["code"]), host(right["code"]), int(mark["code"]),
            position(center, boxes[0]), ratio, features(boxes, (inks[0], inks[2])),
        ))
    return events, dict(opportunities), invalid_geometry


def eligible(events, both=False):
    families = np.array([e.family for e in events])
    left = np.array([e.left for e in events])
    right = np.array([e.right for e in events])
    pool = (families[:, None] != families) & (left[:, None] != left)
    if both:
        pool &= (
            (left[:, None] != right)
            & (right[:, None] != left)
            & (right[:, None] != right)
        )
    return pool


class Predictor:
    def __init__(self, events, both=False):
        self.events = events
        self.codes = np.array([e.code for e in events])
        self.family = np.array([e.family for e in events])
        self.host = np.array([e.left for e in events])
        self.cell = np.array([e.cell for e in events], dtype=int)
        self.categories = np.eye(6)[self.cell]
        self.pool = eligible(events, both)
        scaled = np.array([e.features for e in events]).reshape(-1, 7) / SCALES
        distances = sum((f[:, None] - f) ** 2 for f in scaled.T) / len(SCALES)
        self.weights = self.pool * np.exp(-0.5 * distances)
        mass = self.weights @ self.categories
        self.baseline = (mass + 1 / 6) / (1 + mass.sum(axis=1, keepdims=True))

    def predict(self, codes):
        scores = []
        for i, code in enumerate(codes):
            support = np.flatnonzero(self.pool[i] & (codes == code))
            if (
                len(support) < 5
                or len(set(self.family[support])) < 2
                or len(set(self.host[support])) < 2
            ):
                continue
            counts = self.weights[i, support] @ self.categories[support]
            base = self.baseline[i]
            model = (counts + 5 * base) / (counts.sum() + 5)
            actual = self.cell[i]
            scores.append((
                i, np.log2(model[actual] / base[actual]),
                int(base.argmax() == actual), int(model.argmax() == actual), len(support),
            ))
        return scores

    def summarize(self, scores):
        covered = {i for i, *_ in scores}
        by_family = {
            f: summarize([s for s in scores if self.family[s[0]] == f],
                         int((self.family == f).sum()))
            for f in sorted(set(self.family))
        }
        family_gains = [v["gain_bits"] for v in by_family.values() if v["covered"]]
        by_code = {}
        for code in sorted(set(self.codes)):
            inds = np.flatnonzero(self.codes == code)
            subset = [s for s in scores if self.codes[s[0]] == code]
            by_code[int(code)] = {
                **summarize(subset, len(inds)),
                "hosts": len(set(self.host[inds])),
                "families": sorted(set(self.family[inds])),
                "cells": np.bincount(self.cell[inds], minlength=6).tolist(),
            }
        focus = {
            code: [
                {"id": e.id, "preceding": e.left, "following": e.right, "cell": e.cell,
                 "eligible_same_code": int((self.pool[i] & (self.codes == code)).sum()),
                 "covered": i in covered}
                for i, e in enumerate(self.events) if e.code == code
            ]
            for code in FOCUS
        }
        return {
            **summarize(scores, len(self.events)),
            "equal_family_gain_bits": float(np.mean(family_gains)) if family_gains else None,
            "cells": np.bincount(self.cell, minlength=6).tolist(),
            "by_family": by_family,
            "by_code": by_code,
            "focus": focus,
        }


def summarize(scores, n):
    return {
        "candidates": n,
        "covered": len(scores),
        "gain_bits": float(np.mean([s[1] for s in scores])) if scores else None,
        "baseline_correct": sum(s[2] for s in scores),
        "code_correct": sum(s[3] for s in scores),
    }


def shuffles(predictor):
    rng = np.random.default_rng(20261219)
    ratio_bin = np.digitize([e.ratio for e in predictor.events], [0.35, 0.50])
    groups = [
        np.flatnonzero((predictor.family == f) & (ratio_bin == b))
        for f in sorted(set(predictor.family))
        for b in range(3)
    ]
    runs = []
    for _ in range(64):
        codes = predictor.codes.copy()
        for indices in groups:
            codes[indices] = rng.permutation(codes[indices])
        runs.append(summarize(predictor.predict(codes), len(codes)))
    gains = [r["gain_bits"] for r in runs if r["covered"]]
    return {
        "replicates": len(runs),
        "with_support": len(gains),
        "coverage_range": [min(r["covered"] for r in runs), max(r["covered"] for r in runs)],
        "gain_min_median_max": [float(x) for x in np.quantile(gains, [0, .5, 1])] if gains else None,
        "runs": runs,
    }


def run_edition(rows, masks):
    events, opportunities, missing = extract(rows, masks)
    output = {
        "opportunities_by_item": opportunities,
        "opportunities": sum(opportunities.values()),
        "missing_candidate_geometry": missing,
    }
    for tag, subset, both in (
        ("primary", events, False),
        ("tight", [e for e in events if e.ratio < 0.45], False),
        ("reduced", [e for e in events if e.item not in {"I", "S"} and e.line not in EXPOSED_LINES], False),
        ("both_flanks_held", events, True),
    ):
        predictor = Predictor(subset, both)
        output[tag] = predictor.summarize(predictor.predict(predictor.codes))
        if tag == "primary":
            output["shuffled"] = shuffles(predictor)
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pixels", type=Path, default=PIXELS)
    parser.add_argument("--output", type=Path, default=HERE / "results.json")
    args = parser.parse_args()
    index = args.pixels / "index.csv"
    with index.open() as handle:
        rows = list(csv.DictReader(handle))
    masks = np.memmap(args.pixels / "alpha.u8", dtype="u1", mode="r").reshape(-1, SIZE, SIZE)
    editions = {
        ed: run_edition([r for r in rows if r["edition"] == ed], masks)
        for ed in ("barthel", "fischer")
    }
    results = {
        "protocol_sha256": hashlib.sha256((HERE / "DESIGN.md").read_bytes()).hexdigest(),
        "index_sha256": hashlib.sha256(index.read_bytes()).hexdigest(),
        "editions": editions,
    }
    args.output.write_text(json.dumps(results, indent=2, sort_keys=True, allow_nan=False) + "\n")


if __name__ == "__main__":
    main()
