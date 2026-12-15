import base64
import csv
import json
import sqlite3
import tempfile
import unittest
from pathlib import Path

import numpy as np
from PIL import Image

from build import HERE, accept, register
from masks import compare, planes, ridges


class Tests(unittest.TestCase):
    def test_filter(self):
        a = np.full((40, 40), 170.0)
        a[:, 20] = 0
        self.assertTrue(ridges(a)[:, 20].all())
        self.assertFalse(ridges(a)[:, 0].any())
        self.assertFalse(ridges(np.zeros_like(a)).any())
        np.testing.assert_array_equal(ridges(a), ridges(255 - a, True))

    def test_damage(self):
        a, b = planes([[1, 1, 1, 0]]), planes([[1, 2, 3, 0]])
        self.assertEqual(compare(a, b, (1, 4)), 1)
        self.assertIsNone(compare(a, planes([[3] * 4]), (1, 4)))
        with self.assertRaises(ValueError):
            planes([[4]])

    def test_import(self):
        db = sqlite3.connect(":memory:")
        db.executescript((HERE / "schema.sql").read_text())
        db.execute(
            "INSERT INTO surfaces VALUES('a','C','a','photo',NULL,'unknown',?,'test',2,2,'')",
            ("0" * 64,),
        )
        rec = register(
            db, "a", Image.new("L", (2, 2)), [0, 0, 2, 2], [], "verified", False, False
        )
        self.assertEqual(
            db.execute("SELECT count(*) FROM review_candidates").fetchone()[0], 0
        )
        db.execute("UPDATE surfaces SET is_retouched=1")
        self.assertEqual(
            db.execute("SELECT count(*) FROM review_candidates").fetchone()[0], 0
        )
        db.execute("UPDATE surfaces SET is_retouched=0")
        self.assertEqual(
            db.execute("SELECT count(*) FROM review_candidates").fetchone()[0], 1
        )
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "review.json"
            for raw in (bytes([1, 2, 3, 0]), bytes([1]), bytes([1, 2, 3, 4])):
                path.write_text(
                    json.dumps(
                        [{"id": rec["id"], "labels": base64.b64encode(raw).decode()}]
                    )
                )
                if len(raw) != 4 or max(raw) > 3:
                    with self.assertRaises(ValueError):
                        accept(db, path, "test")
                else:
                    accept(db, path, "test")
                    accept(db, path, "test")
        self.assertEqual(
            db.execute(
                "SELECT groove_mask,uncertain_mask,damage_mask FROM blind_tracings WHERE method='human_blind'"
            ).fetchall(),
            [planes([[1, 2], [3, 0]])],
        )

    def test_inventory(self):
        with (HERE / "keiti.csv").open() as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len({(r["line"], r["unit"]) for r in rows}), 295)
        with (HERE / "media.csv").open() as f:
            pinned = [r for r in csv.DictReader(f) if r["sha256"]]
        self.assertTrue(all(len(r["sha256"]) == 64 for r in pinned))
        self.assertTrue(
            set(json.loads((HERE / "panels.json").read_text()))
            <= {r["file"] for r in pinned}
        )


if __name__ == "__main__":
    unittest.main()
