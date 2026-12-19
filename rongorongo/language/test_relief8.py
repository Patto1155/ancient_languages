import unittest

from relief8.panel import order
from relief8.score import decode, summarize


class PanelTests(unittest.TestCase):
    def test_order(self):
        self.assertEqual(len(set(order(173))), 18)
        self.assertCountEqual(order(173), order(421))
        self.assertNotEqual(order(173), order(421))
        with self.assertRaises(ValueError):
            decode(173, ["???"] * 17)
        with self.assertRaises(ValueError):
            decode(173, ["SRJ"] * 18)

    def test_gates(self):
        calls = {
            str(seed): ["RSJ" if r[2] == "positive" else "NN?" for r in order(seed)]
            for seed in (173, 421)
        }
        for group in summarize(calls).values():
            self.assertTrue(group["R"]["pass"] and group["S"]["pass"])
        for i, r in enumerate(order(421)):
            if r[0] == "Hr06" and r[2] == "positive":
                calls["421"][i] = "?S?"
        out = summarize(calls)
        self.assertFalse(out["Hr06"]["R"]["pass"])
        self.assertTrue(out["Hr06"]["S"]["pass"])
        self.assertTrue(out["Pr05"]["R"]["pass"])

    def test_abstentions(self):
        for group in summarize({k: ["???"] * 18 for k in ("173", "421")}).values():
            self.assertFalse(group["S"]["pass"])
            self.assertEqual(group["R"]["rejected"], 0)
