import unittest
from variants import object_test, series, context_rank, reduction


def run(codes):
    return [(x, i, i + 1) for i, x in enumerate(codes)]


class Variants(unittest.TestCase):
    def test_no_family_leak(self):
        events = [
            ("G", "g", 0, 4),
            ("K", "k", 5, 4),
            ("G", "g", 5, 4),
            ("C", "c", 5, 6),
        ]
        r = object_test.evaluate(events, "shared")
        self.assertEqual(r["total"]["n"], 1)
        self.assertEqual(r["total"]["baseline"], 0)
        self.assertIsNone(r["balanced"])

    def test_ranks(self):
        rows = [("C", 400), ("C", 600), ("S", 400)]
        for values, expected in [([1, 1, 0], 0.5), ([1, 0, 0], 1), ([0, 1, 0], 0)]:
            self.assertEqual(context_rank.assess(rows, values, 20)["mean"], expected)

    def test_reversal(self):
        r = run([1, 2, 3, 2, 4, 2])
        self.assertEqual(list(series.windows("C", r))[0]["args"], [1, 3, 4])
        self.assertFalse(list(series.windows("C", r, True)))
        self.assertFalse(list(series.windows("C", run([1, 2, 3, 2, 1, 2]))))

    def test_collision(self):
        d = series.study("ceipp")
        self.assertEqual(
            (d["forward"]["n"], d["forward"]["eligible"], d["forward"]["exact"]),
            (123, 3041, 1),
        )
        self.assertEqual(d["forward"]["order_null"], 1 / 6)
        self.assertEqual(d["reverse"]["exact"], 0)
        self.assertEqual(d["continuation"][0][1], 244)
        h, q = [d["anchored"][a]["codes"][6:] for a in ["Hr08", "Qr08"]]
        self.assertEqual(
            h, [600 if x == 400 else x for x in q[:-1] if x != 22] + q[-1:]
        )

    def test_anchor(self):
        data = [
            ("C", "Ca01", run([8, 1, 2, 3, 2, 4, 2, 9])),
            ("H", "Hr01", run([8, 1, 3, 4, 2, 9])),
        ]
        self.assertEqual(
            reduction.search(data, False)["results"]["last"]["anchored"], 1
        )
        self.assertEqual(reduction.search(data[:1], False)["results"]["last"]["n"], 0)

    def test_order_disagreement(self):
        d = reduction.followup()
        for ed, pair in [("ceipp", [9, 5]), ("barthel", [5, 9])]:
            self.assertEqual(
                [v["codes"][3:5] for v in d[ed] if v["line"][0] in "HP"], [pair, pair]
            )
