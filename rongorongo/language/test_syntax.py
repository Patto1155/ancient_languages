import unittest

from syntax.check import overlap
from syntax.edges import Model, windows
from syntax.frame243 import scan
from syntax.known import train
from syntax.null243 import test as simulate_scan
from syntax.slots import search


def line(t, codes):
    return t, t + "01", [(x, i, i) for i, x in enumerate(codes, 1)]


class SyntaxTests(unittest.TestCase):
    def test_order(self):
        m = Model([("C", "x", (1, 2)), ("D", "y", (3, 4))] * 5)
        f, r, a, b = m.score(("x", "y"), (1, 4))
        self.assertGreater(f, a)
        self.assertGreater(b, r)
        self.assertEqual((r, f, b, a), m.score(("y", "x"), (1, 4)))
        self.assertIsNone(m.score(("x", "z"), (1, 4)))

    def test_edge(self):
        data = [("H", "Hr01", [(22, 1, 1), (243, 1, 2), (5, 2, 3)])]
        self.assertEqual(windows(data)[1][0][2], ("h256", "h63"))
        self.assertFalse(windows(data, True)[1])

    def test_exact(self):
        d = search([line("B", [64, 22, 215, 381, 9]), line("N", [64, 22, 205, 381, 9])])
        self.assertEqual(len(d["hits"]), 1)
        self.assertEqual(overlap(205, 215), (True, True))
        self.assertEqual(overlap(243, 253), (True, False))

    def test_gaps(self):
        a = line("A", [22, 243, 5, 77, 34, 522, 11])
        b = line("S", [22, 243, 27, 6, 77, 34, 522, 11])
        self.assertEqual(len(scan([a, b])["gaps"]), 1)
        self.assertFalse(scan([a, line("B", [x for x, u, i in b[2]])])["gaps"])
        self.assertFalse(
            scan([a, line("S", [22, 243, 27, 5, 77, 34, 522, 11])])["gaps"]
        )

    def test_null(self):
        rows = [line(t, [22, 243] * 4) for t in "ACS"]
        self.assertEqual(simulate_scan(rows, False, 9)["eligible"], 1)
        self.assertEqual(scan(rows)["fixed"], {243: [12, 22]})

    def test_reference(self):
        model, pairs = train([("te", "x", "he")] * 4)
        self.assertIn(("te", "x"), pairs)
        self.assertEqual(model.total, 4)
