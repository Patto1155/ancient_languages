"""Observable features and a standardized nearest-centroid classifier."""
from collections import Counter, defaultdict
from dataclasses import dataclass

import numpy as np

from .observation import Inscription, Sample

FREQUENCY = ("marks_per_1000_signs",)
SEQUENCE = (
    "left_collision", "right_collision", "pair_collision",
    "left_frequency", "right_frequency", "pair_frequency",
    "near_repeat", "cross_gap_repeat", "distance_to_edge",
    "recurrent_frame", "cross_line_frame",
)
GEOMETRY = ("gap_width", "upper_clearance", "mark_offset", "offset_spread")


def collision(values):
    n = len(values)
    return sum(k * (k - 1) for k in Counter(values).values()) / max(1, n * (n - 1))


@dataclass
class Background:
    inscription: Inscription

    def __post_init__(self):
        flanks = []
        rows = []
        frame_lines = defaultdict(set)
        frame_counts = Counter()
        for gap in self.inscription.gaps:
            line = self.inscription.lines[gap.line]
            i = gap.offset
            left, right = line[i - 1], line[i]
            frame = line[max(0, i - 2):i + 2]
            if len(frame) == 4 and all(frame):
                frame_lines[frame].add(gap.line)
                frame_counts[frame] += 1
            flanks.append((left, right))
            rows.append((
                left in line[max(0, i - 5):i - 1],
                left in line[i:i + 4] or right in line[max(0, i - 4):i],
                min(i, len(line) - i) / len(line),
                frame, gap.line, gap.width, gap.upper_clearance,
            ))
        left_count = Counter(left for left, _ in flanks)
        right_count = Counter(right for _, right in flanks)
        pair_count = Counter(flanks)
        self.flanks = flanks
        matrix = []
        for (left, right), row in zip(flanks, rows):
            repeat, cross, edge, frame, line, width, upper = row
            matrix.append((
                np.log1p(left_count[left]), np.log1p(right_count[right]),
                np.log1p(pair_count[left, right]), repeat, cross, edge,
                frame_counts[frame] > 1, bool(frame_lines[frame] - {line}),
                width, upper,
            ))
        self.values = np.asarray(matrix)
        self.means = self.values.mean(axis=0)
        self.length = sum(len(line) for line in self.inscription.lines)

    def features(self, sample: Sample):
        indices = [mark.gap for mark in sample.marks]
        pairs = [self.flanks[index] for index in indices]
        left, right = zip(*pairs)
        offset = np.asarray(sorted(mark.distance_from_left for mark in sample.marks))
        differences = self.values[sorted(indices)].mean(axis=0) - self.means
        return (
            1000 * len(indices) / self.length,
            collision(left), collision(right), collision(pairs),
            *differences, offset.mean(), offset.std(),
        )


MODES = {
    "frequency": slice(0, len(FREQUENCY)),
    "sequence": slice(len(FREQUENCY), len(FREQUENCY) + len(SEQUENCE)),
    "full": slice(len(FREQUENCY), None),
}


@dataclass
class Centroids:
    labels: tuple[str, ...]
    mode: str

    def fit(self, examples):
        x = np.asarray([features[MODES[self.mode]] for _, features in examples])
        y = np.asarray([label for label, _ in examples])
        spread = x.std(axis=0)
        self.spread = np.where(spread > 1e-10, spread, 1.)
        self.centroids = np.asarray([x[y == label].mean(axis=0) for label in self.labels])
        return self

    def predict(self, features):
        x = np.asarray(features[MODES[self.mode]])
        distance = np.sum(((self.centroids - x) / self.spread) ** 2, axis=1)
        return self.labels[int(distance.argmin())]
