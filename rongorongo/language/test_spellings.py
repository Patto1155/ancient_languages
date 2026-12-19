import unittest
from itertools import combinations
from unittest.mock import patch

from spellings.compare import evaluate, index
from spellings.cover import covers, hits, study
from spellings.frame import independent, sample
from spellings.search import common, intervals


def row(item, codes):
    return item, item + "r01", [(x, i, i) for i, x in enumerate(codes, 1)]


class SpellingTests(unittest.TestCase):
    def test_nonunique(self):
        self.assertNotIn("H", index([row("H", [1, 560, 2, 1, 560, 2])], 1, 1)[1, 2])

    def test_forward_reverse(self):
        for pair, call in [
            ([600, 69], "forward"),
            ([69, 600], "reverse"),
            ([69, 8], "miss"),
        ]:
            data = [row("H", [1, 560, 2]), row("P", [1, *pair, 2])]
            self.assertEqual(evaluate(data, 1, 2, True)["examples"][0]["call"], call)

    def test_no_bridge(self):
        with patch(
            "spellings.frame.runs",
            return_value=[
                row("P", [15, 22, 8]),
                row("P", [15, 22, 551, 15, 22, 8, 8, 15, 22]),
            ],
        ):
            result = sample("fake")
            self.assertEqual([r["expanded"] for r in result["frames"]], [1, 2])
            self.assertEqual(result["exactly_one"], 1)

    def test_exact_control(self):
        self.assertAlmostEqual(independent([{0: 3, 1: 1}, {0: 1, 1: 1}], 1), 5 / 8)

    def test_scan(self):
        self.assertIn(((15, 22), 2, 3), list(intervals([15, 22, 8, 15, 22], 2)))
        self.assertEqual(common((15, 22), [(0, 0, 2)], {0: [["h8"], ["h8"]]}), [])

    def test_exhaustive(self):
        gaps = [[1, 1, 2], [2, 3], [4, 5, 6], [4, 7]]
        brute = [
            list(c)
            for k in range(8)
            for c in combinations(range(1, 8), k)
            if hits(gaps, c) == 4
        ]
        self.assertEqual(sorted(covers(gaps)), sorted(brute))
        self.assertEqual(list(covers([[]])), [])

    def test_corpus(self):
        rows = sample("ceipp")["frames"]
        self.assertEqual(len(rows), 16)
        models = study(rows)["solutions"]
        self.assertEqual(models[0], [8, 81, 82, 551, 553])
        self.assertEqual(list(map(len, models)), [5, 8, 8, 10, 10, 10, 10])

    def test_flags_and_line_join_are_separate(self):
        from spellings.boundary import audit

        rows = [
            ("Hr05", 84, 15, "numbered"),
            ("Hr05", 85, 22, "numbered"),
            ("Hr06", 1, 551, "numbered"),
            ("Hr06", 2, 15, "numbered"),
            ("Hr06", 3, 22, "flagged"),
        ]
        self.assertEqual(audit(rows, join=True)["n"], 0)
        self.assertEqual(audit(rows, flags=True)["n"], 0)
        self.assertEqual(audit(rows, True, True)["matches"], 1)
        rows[2] = ("Hr06", 1, 551, "unknown")
        self.assertEqual(audit(rows, True, True)["n"], 0)
