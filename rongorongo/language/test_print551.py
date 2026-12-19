import json
import unittest

from print551.panel import SITES, order
from print551.score import ROOT, decode
from print551.spacing import measure, sample


class PrintTests(unittest.TestCase):
    def test_keys(self):
        self.assertEqual(len(set(SITES)), 18)
        self.assertCountEqual(order(306), order(932))
        self.assertNotEqual(order(306), order(932))
        with self.assertRaises(ValueError):
            decode({"306": "T " * 17, "932": "T " * 18})

    def test_gates(self):
        perfect = {str(s): " ".join(r[-1] for r in order(s)) for s in [306, 932]}
        d = decode(perfect)
        self.assertEqual(d["H"]["supported_order"], "RT")
        self.assertEqual(d["Q"]["supported_order"], "TR")
        self.assertIsNone(d["P"]["supported_order"])
        perfect["306"] = " ".join(
            "?" if r[4] == "control" else r[-1] for r in order(306)
        )
        self.assertIsNone(decode(perfect)["H"]["supported_order"])

    def test_actual(self):
        d = decode(json.loads((ROOT / "calls.json").read_text()))
        self.assertEqual([d[t]["pair"] for t in "HPQ"], ["?T", "??", "??"])
        self.assertTrue(all(not g["supported_order"] for g in d.values()))

    def test_scale(self):
        def box(x, w):
            return {"left": x, "right": x + w, "top": 0, "bottom": 10}

        d = measure(box(0, 3), box(3, 5), box(8, 4))
        self.assertEqual(
            d, {"normalized": 0.5, "aspect": 0.5, "opening": 5, "centers": 0.85}
        )

    def test_edge(self):
        for ed in ("barthel", "fischer"):
            rows = sample(ed)["sites"]
            self.assertEqual([r["line"] for r in rows if not r["values"]], ["Hr06"])
