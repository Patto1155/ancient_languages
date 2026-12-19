import json
import unittest
from marks22 import study, staff, omit, rank
from marks22.study import ROOT


class MarkChecks(unittest.TestCase):
    def test_variant_sensitivity(self):
        d = study.study()
        for e, v in d.items():
            self.assertEqual(len(v["scans"]["base"]["pairs"]), 1)
            self.assertFalse(v["scans"]["raw"]["pairs"])
            self.assertEqual(v["scans"]["five_raw"]["pairs"][0][0], (600, 400, 660))
        self.assertFalse(d["barthel"]["scans"]["height"]["pairs"])
        self.assertEqual(d["ceipp"]["scans"]["five"]["n"], 497)

    def test_no_gap(self):
        rows = [
            dict(code=x, status="numbered", raw=str(x), seq=i, label="Cb02")
            for i, x in enumerate([1, 2, 3, 2, 4, 2])
        ]
        self.assertEqual(study.scan(rows, {}, "base")["n"], 1)
        rows[2]["status"] = "flagged"
        self.assertFalse(study.scan(rows, {}, "base")["n"])

    def test_staff_pair(self):
        d = omit.study("ceipp", 2)
        self.assertEqual(d["details"][0]["hits"], [("Ia03", 17)])
        self.assertFalse(any(r["line"] in omit.EXCLUDE for r in d["details"]))

    def test_conditional(self):
        d = staff.lengths([(530, True, 2), (530, False, 3), (532, True, 7)])
        self.assertEqual(d["p"], 0.5)
        self.assertEqual(d["observed"], -1)
        self.assertEqual(staff.study("ceipp")["test"]["assignments"], 3276)

    def test_matched(self):
        def row(x):
            return dict(raw=["530"], gap=x)

        d = rank.compare([row(3), row(4)], [row(1), row(2)], "gap")
        self.assertEqual(d["n"], 6)
        self.assertAlmostEqual(d["p"], 1 / 6)

    def test_spacing(self):
        for v in json.loads((ROOT / "layout.json").read_text())["all"].values():
            a, b = v["summary"]["width"]
            self.assertLess(a[1], b[1])
