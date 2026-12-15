import unittest

import numpy as np

from segmentation_and_particles import avg_precision


class PrecisionTest(unittest.TestCase):
    def test_ties(self):
        for labels in ([1, 1, 0, 0], [0, 0, 1, 1], [1, 0, 1, 0]):
            self.assertEqual(avg_precision(np.array(labels), np.ones(4)), 0.5)
        self.assertAlmostEqual(
            avg_precision(np.array([1, 0, 1]), np.array([3, 2, 2])), 5 / 6
        )


if __name__ == "__main__":
    unittest.main()
