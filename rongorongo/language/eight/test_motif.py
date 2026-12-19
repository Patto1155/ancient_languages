"""Focused checks for interval eligibility and localized scoring."""

import unittest

import numpy as np

from motif import closed_frames, score


def sequence(codes, omitted=(), uncertain=()):
    return [
        dict(
            label="Hr06",
            seq=index,
            code=str(code),
            status="flagged" if index in uncertain else "numbered",
        )
        for index, code in enumerate(codes, 1)
        if index not in omitted
    ]


class MotifTest(unittest.TestCase):
    def test_consecutive_frames_share_only_the_anchor(self):
        rows = sequence([15, 22, 551, 15, 22, 81, 61, 15, 22, 8])
        frames = list(closed_frames(rows))
        self.assertEqual(frames[0][2], frames[1][0])
        self.assertEqual([[r["code"] for r in f[1]] for f in frames], [["551"], ["81", "61"]])

    def test_broken_slots_do_not_bridge(self):
        codes = [15, 22, 551, 15, 22, 81, 15, 22]
        for key in ("omitted", "uncertain"):
            frames = list(closed_frames(sequence(codes, **{key: (3,)})))
            self.assertEqual([[r["code"] for r in f[1]] for f in frames], [["81"]])

    def test_local_match_recovers_embedded_patch(self):
        rng = np.random.default_rng(17)
        patch = rng.integers(0, 2, size=(10, 14)).astype("float32")
        image = np.zeros((48, 48), dtype=bool)
        image[15:25, 19:33] = patch
        image[3:10, 36:44] = 1
        centered = patch - patch.mean()
        bank = {str(i): [(14, 0, centered / np.linalg.norm(centered))] for i in range(3)}
        result = score(image, bank)
        self.assertEqual(result["best"]["patch_xywh"], [19, 15, 14, 10])
        self.assertAlmostEqual(result["score"], 1.0, places=5)


if __name__ == "__main__":
    unittest.main()
