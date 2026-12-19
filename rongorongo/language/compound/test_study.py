import unittest

import numpy as np

from compound.study import Event, Predictor, eligible, extract, position


def event(family, left, right, code, cell):
    return Event("id", family, family, "line", left, right, code, cell, .4, (0,) * 7)


class StudyTests(unittest.TestCase):
    def test_position_clamps_vertical_bands(self):
        left = (10, 20, 30, 80)
        self.assertEqual(position((30, 19), left), 0)
        self.assertEqual(position((31, 39), left), 1)
        self.assertEqual(position((31, 40), left), 3)
        self.assertEqual(position((31, 90), left), 5)

    def test_eligibility_excludes_family_and_matching_flanks(self):
        events = [
            event("A", "x", "y", 22, 0),
            event("A", "p", "q", 22, 0),
            event("B", "x", "q", 22, 0),
            event("B", "p", "x", 22, 0),
            event("B", "y", "q", 22, 0),
            event("B", "p", "q", 22, 0),
        ]
        np.testing.assert_array_equal(eligible(events)[0], [0, 0, 0, 1, 1, 1])
        np.testing.assert_array_equal(eligible(events, both=True)[0], [0, 0, 0, 0, 0, 1])

    def test_code_requires_support_and_uses_same_scored_targets(self):
        test = event("A", "x", "y", 22, 0)
        training = [event("B", "p", "q", 22, 0)] * 3
        training += [event("C", "w", "q", 22, 0)] * 2
        training += [event("B", "p", "q", 5, 5)] * 6
        model = Predictor([test] + training)
        summary = model.summarize(model.predict(model.codes))
        self.assertEqual(summary["covered"], 1)
        self.assertEqual(summary["baseline_correct"], 0)
        self.assertEqual(summary["code_correct"], 1)
        self.assertGreater(summary["gain_bits"], 0)
        insufficient = Predictor([test] + training[1:])
        self.assertFalse(insufficient.predict(insufficient.codes))

    def test_geometry_selection_is_independent_of_suffix(self):
        rows = [
            {"row": i, "id": str(i), "seq": i + 1, "item": "S", "edition": "barthel",
             "label": "Sa05", "code": str(code), "raw": str(code), "status": "numbered",
             "left": x, "top": 0, "right": x + 30, "bottom": h, "scale": 1}
            for i, (code, x, h) in enumerate([(607, 0, 70), (22, 24, 20), (440, 60, 70)])
        ]
        masks = np.zeros((3, 192, 192), dtype=np.uint8)
        masks[:, 95:97, 95:97] = 255
        result = extract(rows, masks)
        rows[1]["raw"] = "022h"
        self.assertEqual(extract(rows, masks), result)
        events, opportunities, missing = result
        self.assertEqual((len(events), opportunities, missing), (1, {"S": 1}, 0))
        self.assertEqual(events[0].cell, 1)
        rows[1]["seq"] += 1
        self.assertEqual(extract(rows, masks), ([], {}, 0))


if __name__ == "__main__":
    unittest.main()
