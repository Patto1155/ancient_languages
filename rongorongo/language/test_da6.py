import json
import unittest

import numpy as np

from da6.audit import ROOT, peak, score
from da6.measure import sample
from da6.panel import SITES, order


class Da6Tests(unittest.TestCase):
    def test_mask(self):
        self.assertEqual(len(set(SITES)), 10)
        self.assertCountEqual(order(617), order(1806))
        self.assertNotEqual(order(617), order(1806))
        with self.assertRaises(ValueError):
            score({"617": "PN?", "1806": "PYY"})

    def test_real(self):
        d = score(json.loads((ROOT / "calls.json").read_text()))
        self.assertEqual(d["calls"]["Da6_gap"], [[4, "P??"], [6, "PN?"]])
        self.assertFalse(d["passed"])

    def test_gate(self):
        def call(k):
            return {"Da6_50": "PYY", "Da6_1": "UN?"}.get(
                k, "FNN" if "700" in k else "PN?"
            )

        d = {str(s): " ".join(map(call, order(s))) for s in (1806, 617)}
        self.assertTrue(score(d)["passed"])

    def test_taper(self):
        y, x = np.indices((300, 260))
        for sign in (-1, 0, 1):
            a = abs(x - 130) - (20 + sign * (160 - y) / 10)
            z = -np.exp(-a * a / 5)
            self.assertEqual(sample(z, 10, 0)["reduction"], sign * 12)

    def test_chevron(self):
        a = np.zeros((310, 160))
        for x in range(-7, 8):
            a[170 + abs(x), 80 + x] = -1
        self.assertEqual(peak(a, 55, 150)["score"], 1)
        self.assertEqual(peak(a, 151, 230)["score"], 0)
