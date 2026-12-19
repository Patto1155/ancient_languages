from collections import Counter
from random import Random
import unittest

from benchmark import load_splits
from .generator import ROLES, canvas, shuffle_sites, trial
from .predictor import Background, FREQUENCY, GEOMETRY, SEQUENCE
from .run import check_freeze


class MarkBenchmarkTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        reference, _ = load_splits()
        cls.source = reference[:120]
        cls.inscription, cls.pools = canvas(cls.source, 1901)

    def test_fixed_inputs(self):
        check_freeze()

    def test_canvas_replay(self):
        self.assertEqual((self.inscription, self.pools), canvas(self.source, 1901))
        self.assertNotEqual(self.inscription, canvas(self.source, 1902)[0])

    def test_matched_counts_and_controls(self):
        background = Background(self.inscription)
        for role in ROLES:
            sample = trial(self.inscription, self.pools, role, 4, Random(2401))
            self.assertEqual(len({mark.gap for mark in sample.marks}), 4)
            observed = background.features(sample)
            self.assertEqual(len(observed), len(FREQUENCY + SEQUENCE + GEOMETRY))
            self.assertEqual(observed[0], 4000 / background.length)
            shuffled = shuffle_sites(sample, Random(2501))
            self.assertEqual(
                Counter(self.inscription.gaps[mark.gap].line for mark in sample.marks),
                Counter(self.inscription.gaps[mark.gap].line for mark in shuffled.marks),
            )
            self.assertEqual(
                [mark.distance_from_left for mark in sample.marks],
                [mark.distance_from_left for mark in shuffled.marks],
            )


if __name__ == "__main__":
    unittest.main()
