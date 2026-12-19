"""Check the perturbation invariants and the saved trial accounting."""
import json
from pathlib import Path
from random import Random
import unittest

from markbench.generator import ROLES, write_marks
from markbench.observation import Gap, Inscription
from markbench.predictor import Background, MODES as FEATURE_SLICES

from .run import CONDITIONS, COUNTS, MODES, SEEDS, TRIALS_PER_SEED, four_host_pool, permute_geometry


class StressTest(unittest.TestCase):
    def setUp(self):
        line = (1, 1, 2, 2, 3, 4, 5, 6)
        self.inscription = Inscription((line,), tuple(
            Gap(0, offset, offset / 10, (8 - offset) / 10)
            for offset in range(1, len(line))
        ))

    def test_host_pool_uses_four_types_at_eligible_gaps(self):
        indices, support = four_host_pool(self.inscription, {"artefact": [0, 1, 2, 4, 5, 6]})
        self.assertEqual(support, {1: 2, 2: 1, 3: 1, 4: 1})
        self.assertEqual(indices, [0, 1, 2, 4, 5])

    def test_geometry_permutation_preserves_placements_and_marginals(self):
        before = self.inscription
        after = permute_geometry(before, Random(42))
        self.assertEqual(before.lines, after.lines)
        self.assertEqual([(g.line, g.offset) for g in before.gaps],
                         [(g.line, g.offset) for g in after.gaps])
        for attr in ("width", "upper_clearance"):
            before_values = [getattr(gap, attr) for gap in before.gaps]
            after_values = [getattr(gap, attr) for gap in after.gaps]
            self.assertCountEqual(before_values, after_values)
            self.assertNotEqual(before_values, after_values)
        marks_before = write_marks(before, [0, 3, 5, 6], [True] * 4, Random(20))
        marks_after = write_marks(after, [0, 3, 5, 6], [False] * 4, Random(20))
        sequence = FEATURE_SLICES["sequence"]
        self.assertEqual(Background(before).features(marks_before)[sequence],
                         Background(after).features(marks_after)[sequence])

    def test_saved_results_account_for_all_balanced_trials(self):
        saved = json.loads((Path(__file__).parent / "results.json").read_text())
        for split, seeds in SEEDS.items():
            split_data = saved["test"][split]
            self.assertEqual([canvas["seed"] for canvas in split_data["canvases"]], list(seeds))
            expected_per_role = len(seeds) * TRIALS_PER_SEED
            for count in COUNTS:
                scores = split_data["scores"][str(count)]
                for condition in CONDITIONS:
                    for mode in MODES:
                        score = scores[condition][mode]
                        self.assertEqual(score["trial_count"], expected_per_role * len(ROLES))
                        self.assertEqual(score["trials_per_role"], dict.fromkeys(ROLES, expected_per_role))
                        self.assertEqual(list(map(sum, score["confusion"])), [expected_per_role] * len(ROLES))
                for condition in ("neutral_offset", "permuted_geometry"):
                    self.assertEqual(scores[condition]["sequence"], scores["unchanged"]["sequence"])
                self.assertEqual(scores["combined"]["sequence"], scores["four_hosts"]["sequence"])


if __name__ == "__main__":
    unittest.main()
