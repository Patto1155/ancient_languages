import unittest
from collections import Counter

from benchmark import TARGETS, Noise, encode, load_splits, match, profiles, shuffled, stages


class BenchmarkTests(unittest.TestCase):
    def setUp(self):
        self.lines = [("te", "poki", "i"), ("o", "te", "poki"), ("he", "taŋata")]

    def test_splits_have_no_duplicate_normalized_lines(self):
        reference, tests = load_splits()
        all_lines = [line for split in (reference, *tests.values()) for line in split]
        self.assertEqual(len(all_lines), len(set(all_lines)))
        self.assertTrue(set(TARGETS) <= {word for line in reference for word in line})

    def test_shuffle_preserves_unigrams_and_line_lengths(self):
        control = shuffled(self.lines, 11)
        self.assertEqual(list(map(len, self.lines)), list(map(len, control)))
        self.assertEqual(Counter(sum(self.lines, ())), Counter(sum(control, ())))
        self.assertNotEqual(self.lines, control)

    def test_word_cipher_and_cv_are_opaque_and_recoverable_by_key(self):
        for noise in (Noise(), Noise(logogram=0.0), Noise(logogram=0.35)):
            visible, truth = encode(self.lines, noise, 11)
            self.assertTrue(all(isinstance(glyph, int)
                                for line in visible for unit in line for glyph in unit))
            self.assertEqual(self.lines, [tuple(truth[unit] for unit in line) for line in visible])

    def test_noise_endpoints(self):
        variants, truth = encode(self.lines, Noise(variant=1.0), 11)
        self.assertEqual(self.lines, [tuple(truth[unit] for unit in line) for line in variants])
        for noise in (Noise(damage=1.0), Noise(ligature=1.0), Noise(omission=1.0)):
            _, truth = encode([self.lines[0]], noise, 11)
            self.assertEqual(truth, {})
        repeated, _ = encode(self.lines, Noise(repetition=1.0), 11)
        self.assertTrue(all(len(after) > len(before) for before, after in zip(self.lines, repeated)))
        self.assertNotEqual(encode(self.lines, Noise(error=1.0), 11)[0],
                            encode(self.lines, Noise(), 11)[0])

    def test_ambiguous_cv_surface_has_no_known_answer(self):
        visible, truth = encode([("xte", "te")], Noise(logogram=0.0), 11)
        self.assertEqual(visible[0][0], visible[0][1])
        self.assertEqual(truth, {})

    def test_assignment_excludes_distractor_and_respects_injectivity(self):
        reference = {word: (float(index),) for index, word in enumerate(TARGETS)}
        candidates = [(i,) for i in range(len(TARGETS) + 1)]
        observed = {unit: (100.0 if unit == (0,) else float(unit[0] - 1),)
                    for unit in candidates}
        self.assertEqual(match(reference, candidates, observed), tuple(candidates[1:]))

    def test_progressive_stages_preserve_earlier_noise(self):
        chain = list(stages().values())[2:]
        for before, after in zip(chain, chain[1:]):
            changes = [(old, new) for old, new in zip(vars(before).values(), vars(after).values())
                       if old != new]
            self.assertEqual(len(changes), 1)
            self.assertEqual(changes[0][0], 0)
            self.assertGreater(changes[0][1], 0)

    def test_profiles_ignore_empty_lines(self):
        self.assertEqual(profiles(self.lines), profiles(self.lines + [()]))


if __name__ == "__main__":
    unittest.main()
