from collections import Counter
from fractions import Fraction
from math import comb
import unittest
import numpy as np
from host22.study import study, score, distribution, combine
from host22.washington import holes, sites


class HostChecks(unittest.TestCase):
    def test_conditional(self):
        rows = [("A", 1, 1, 2, True), ("A", 2, 1, 3, True), ("B", 1, 2, 3, False)]
        self.assertEqual(score(rows[:2]), 1)
        self.assertEqual(distribution(rows, False), Counter([1, 0, -1]))
        self.assertEqual(distribution(rows, True), Counter([1]))

    def test_convolution(self):
        d = combine(
            [(Fraction(1), Counter({1: 2, 0: 1})), (Fraction(1), Counter({1: 1, 0: 1}))]
        )
        self.assertEqual(d["assignments"], 6)
        self.assertAlmostEqual(d["tail"], 1 / 3)

    def test_census(self):
        d = study("barthel", "number")
        self.assertEqual(
            d["tests"]["exclude_"][0]["assignments"],
            comb(11, 4) * comb(11, 3) * comb(7, 2) * comb(20, 2),
        )
        self.assertFalse(d["cross_family_left"])
        self.assertEqual(d["tests"]["exclude_"][1]["assignments"], 96)
        self.assertEqual(study("ceipp", "first")["tests"]["exclude_"][1]["varying"], 0)

    def test_windows(self):
        d = sites("barthel")
        self.assertEqual(d["short_fives"], 1)
        self.assertEqual(
            [a["context"][2][0] for a in d["sites"] if a["line"] == "Sa05"],
            ["005h", "022h"],
        )
        self.assertEqual(
            [
                a["context"][2][0]
                for a in sites("ceipp")["sites"]
                if a["line"] == "Sa05"
            ],
            ["068", "068"],
        )

    def test_hole(self):
        x = np.ones((6, 6), bool)
        x[1:4, 2:4] = False
        self.assertEqual(holes(x), 1)
        x[0, 2] = False
        self.assertEqual(holes(x), 0)
