import unittest

from syntax.known import evaluate, train


class KnownOrderTest(unittest.TestCase):
    def test_novelty_and_dedup(self):
        model, pairs = train(
            [("left", "te", "middle", "word", "right")] * 5 + [("word", "te")]
        )
        line = ("left", "te", "word", "right")
        result = evaluate([line, line, line[:2], line[2:]], model, pairs)
        self.assertEqual(result["target"]["scored"], 1)
        self.assertGreater(result["target"]["delta"], 0)
        self.assertEqual(result["novel"]["eligible"], 0)
        self.assertEqual(result["other"]["eligible"], 0)

    def test_coverage(self):
        model, pairs = train(
            [("left", "foo", "right")] * 5 + [("left", "bar", "right")] * 4
        )
        result = evaluate(
            [("left", "foo", "bar", "right"), ("left", "foo", "foo", "right")],
            model,
            pairs,
        )
        self.assertEqual(result["novel_other"]["eligible"], 1)
        self.assertEqual(result["novel_other"]["scored"], 0)
