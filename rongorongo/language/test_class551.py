import unittest

import numpy as np

from class551.census import scan
from class551.read import decode
from class551.retrieve import screen
from class551.shape import hole
from class551.summary import load, report


class Tests(unittest.TestCase):
    def test_no_bridge(self):
        rows = [
            ("e", "X", "Xa06", i, x, s, str(x), i)
            for i, x, s in [
                (1, 380, "numbered"),
                (2, 8, "numbered"),
                (3, 381, "flagged"),
                (4, 8, "numbered"),
                (6, 381, "numbered"),
            ]
        ]
        out = scan(rows)["e"]["pairs"]
        self.assertEqual(len(out), 1)
        self.assertEqual(out[0]["order"], ["h381", "h8"])
        self.assertTrue(out[0]["exact"])
        self.assertFalse(out[0]["unit"])

    def test_controls(self):
        d = report()
        self.assertTrue(all(v["pass"] for v in d["calibration"].values()))
        self.assertEqual(d["sequence"]["Hr03"], ["RN", "NT"])
        self.assertEqual(d["sequence"]["Pr03"], ["NT", "RN"])
        self.assertEqual(d["sequence"]["Qr03"], ["NT", "RN"])
        self.assertEqual(sum(d["targets"].values()), 14)

    def test_decode(self):
        d = load("calls")
        self.assertEqual(decode(d), load("sites"))
        d["818"] += " NNNN"
        with self.assertRaises(ValueError):
            decode(d)

    def test_object_exclusion(self):
        rows = [
            {"id": i, "item": t, "code": c}
            for i, (t, c) in enumerate(
                [("H", "551"), ("H", "551"), ("P", "551"), ("X", "8")]
            )
        ]
        d = screen(rows, np.array([[1.0, 0], [1.0, 0], [0, 1], [1.0, 0]]))
        self.assertEqual(d["held"][0]["nearest"], 2)
        self.assertEqual(d["top"][0]["score"], 1)

    def test_open(self):
        m = np.full((10, 10), 255)
        m[6:9, 5:7] = 0
        self.assertEqual(hole(m, 128)["ratio"], 1.5)
        m[9, 5] = 0
        self.assertIsNone(hole(m, 128))
