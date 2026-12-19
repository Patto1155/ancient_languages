"""Test a raw 008 motif in atlas drawing masks. Run with python3 motif.py."""

import csv
from itertools import groupby
import json
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.signal import correlate

HERE = Path(__file__).resolve().parent
PIXELS = HERE.parents[1] / "atlas/local/pixels"
SHARED = frozenset("ABEGHKPQR")
CARRIERS = frozenset({"551", "553", "82", "81"})
SIZES = (18, 24, 30, 36, 42, 48)
ANGLES = (-20, 0, 20)


def read_atlas():
    with (PIXELS / "index.csv").open() as source:
        rows = list(csv.DictReader(source))
    masks = np.memmap(PIXELS / "alpha.u8", dtype="u1", mode="r").reshape(-1, 192, 192)
    return rows, masks


def tight(mask):
    y, x = np.nonzero(mask)
    if not len(y):
        raise ValueError("Empty mask")
    return mask[y.min() : y.max() + 1, x.min() : x.max() + 1]


def mask_for(row, masks):
    return tight(masks[int(row["row"])] >= 128)


def resize(mask, size):
    """Use isotropic sizing, rounding dimensions to integer pixels."""
    height, width = mask.shape
    shape = tuple(max(1, round(d * size / max(mask.shape))) for d in (width, height))
    img = Image.fromarray(mask.astype("uint8") * 255)
    return img.resize(shape, Image.Resampling.LANCZOS)


def template_bank(rows, masks):
    bank = {}
    for row in rows:
        image = mask_for(row, masks)
        patches = []
        for size in SIZES:
            resized = resize(image, size)
            for angle in ANGLES:
                pixels = np.asarray(
                    resized.rotate(angle, Image.Resampling.BICUBIC, expand=True)
                )
                # Clip negligible antialiasing halos before adding fixed white margin.
                patch = np.pad(tight(np.where(pixels >= 16, pixels, 0)), 1)
                centered = patch.astype("float32") - patch.mean()
                patches.append((size, angle, centered / np.linalg.norm(centered)))
        bank[row["id"]] = patches
    return bank


def summed_area(image):
    return np.pad(image, ((1, 0), (1, 0))).cumsum(0).cumsum(1)


def window_sum(integral, height, width):
    return (
        integral[height:, width:]
        - integral[:-height, width:]
        - integral[height:, :-width]
        + integral[:-height, :-width]
    )


def score(image, bank):
    candidate = np.pad(np.asarray(resize(image, 48), dtype="float32"), 3)
    integral = summed_area(candidate.astype("float64"))
    squared = summed_area(candidate.astype("float64") ** 2)
    norms = {}
    maxima = []
    for template_id, patches in bank.items():
        best = {"correlation": -1.0}
        for size, angle, patch in patches:
            h, w = patch.shape
            if h > candidate.shape[0] or w > candidate.shape[1]:
                continue
            if (h, w) not in norms:
                sums = window_sum(integral, h, w)
                ss = window_sum(squared, h, w)
                norms[h, w] = np.sqrt(np.maximum(0, ss - sums**2 / (h * w)))
            norm = norms[h, w]
            products = correlate(candidate, patch, mode="valid", method="fft")
            values = np.divide(
                products, norm, out=np.zeros_like(products), where=norm > 0
            )
            values = np.clip(values, -1, 1)
            y, x = np.unravel_index(values.argmax(), values.shape)
            if values[y, x] > best["correlation"]:
                best = dict(
                    correlation=float(values[y, x]),
                    template=template_id,
                    size=size,
                    angle=angle,
                    patch_xywh=[int(x) - 3, int(y) - 3, w, h],
                )
        maxima.append(best)
    best_three = sorted(maxima, key=lambda m: m["correlation"], reverse=True)[:3]
    return dict(
        score=round(best_three[len(best_three) // 2]["correlation"], 6),
        best=best_three[0],
    )


def numbered(row):
    return row["status"] == "numbered" and row["code"] not in {"", "0", "999"}


def closed_frames(rows):
    """Take adjacent 15–22 anchors without bridging a skipped or uncertain slot."""
    for _, line in groupby(rows, key=lambda r: r["label"]):
        previous = None
        anchor = None
        gap = []
        for row in line:
            if not numbered(row) or (
                previous and int(row["seq"]) != int(previous["seq"]) + 1
            ):
                previous = None
                anchor = None
                gap = []
                if not numbered(row):
                    continue
            if previous and previous["code"] == "15" and row["code"] == "22":
                right = [previous, row]
                if anchor is not None:
                    yield anchor, gap[:-1], right
                anchor, gap = right, []
            elif anchor is not None:
                gap.append(row)
            previous = row


def unique(rows):
    return list({row["id"]: row for row in rows}.values())


def geometry(row, masks):
    width = float(row["right"]) - float(row["left"])
    height = float(row["bottom"]) - float(row["top"])
    return np.log([width, height, mask_for(row, masks).mean()])


def matched(queries, pool, masks, within):
    by_group = {}
    for row in pool:
        if numbered(row) and row["code"] not in CARRIERS | {"8"}:
            by_group.setdefault(row[within], []).append(row)
    features = {
        group: np.array([geometry(row, masks) for row in rows])
        for group, rows in by_group.items()
    }
    matches = {}
    for row in queries:
        group = row[within]
        distances = np.linalg.norm(features[group] - geometry(row, masks), axis=1)
        indices = np.argsort(distances, kind="stable")[:5]
        matches[row["id"]] = [
            (by_group[group][i], round(float(distances[i]), 6)) for i in indices
        ]
    return matches


def evaluate(rows, masks, bank):
    return [
        dict(
            id=row["id"],
            item=row["item"],
            raw=row["raw"],
            code=row["code"],
            sha256=row["sha256"],
            **score(mask_for(row, masks), bank),
        )
        for row in rows
    ]


def matching_details(matches):
    return {
        query: {row["id"]: distance for row, distance in controls}
        for query, controls in matches.items()
    }


def matched_rows(matches):
    return unique(row for controls in matches.values() for row, _ in controls)


def study(rows, masks):
    external = [
        row for row in rows if row["edition"] == "barthel" and row["item"] not in SHARED
    ]
    raw_eights = [
        row for row in external if numbered(row) and row["raw"] == "008"
    ]
    training = [row for row in raw_eights if row["item"] == "C"]
    positives = [row for row in raw_eights if row["item"] != "C"]
    matches = matched(positives, external, masks, "item")
    bank = template_bank(training, masks)
    calibration = dict(
        positives=evaluate(positives, masks, bank),
        controls=evaluate(matched_rows(matches), masks, bank),
        matches=matching_details(matches),
    )
    threshold = float(
        np.quantile(
            [row["score"] for row in calibration["controls"]], 0.95, method="higher"
        )
    )
    result = {
        "training": [row["id"] for row in training],
        "cutoff": threshold,
        "calibration": calibration,
    }
    for edition in ("barthel", "fischer"):
        local = [
            row for row in rows if row["edition"] == edition and row["item"] in "HPQ"
        ]
        # Keep intervals grouped by object and line in the atlas index order.
        series = list(closed_frames(local))
        gaps = [row for _, gap, _ in series for row in gap]
        anchors = unique(row for left, _, right in series for row in left + right)
        excluded = {row["id"] for row in gaps + anchors}
        carriers = [row for row in gaps if row["code"] in CARRIERS]
        line_controls = matched(
            carriers, (row for row in local if row["id"] not in excluded), masks, "label"
        )
        result[edition] = {
            "frames": [
                [[row["id"] for row in slots] for slots in frame] for frame in series
            ],
            "carriers": evaluate(carriers, masks, bank),
            "raw_eight": evaluate([row for row in gaps if row["code"] == "8"], masks, bank),
            "gap_controls": evaluate(
                [row for row in gaps if row["code"] not in CARRIERS | {"8"}], masks, bank
            ),
            "anchor_controls": evaluate(anchors, masks, bank),
            "line_controls": evaluate(matched_rows(line_controls), masks, bank),
            "matches": matching_details(line_controls),
        }
    return result


if __name__ == "__main__":
    atlas, ink = read_atlas()
    (HERE / "results.json").write_text(json.dumps(study(atlas, ink), indent=2) + "\n")
