"""Known-answer and workflow checks for the learning projects."""
import sys
import tempfile
import unittest
from contextlib import closing
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engineering_tools"))

import unit_converter as units
import engineering_calculator as calc
import part_lookup as parts
import bom_compare as bom
import cad_error_tracker as issues
import revision_dashboard as revisions
import cad_file_audit as audit
from table_io import read_table, write_csv

SAMPLES = ROOT / "engineering_tools" / "sample_data"


class UnitTests(unittest.TestCase):
    def test_length(self): self.assertAlmostEqual(units.convert(12, "in", "mm"), 304.8)
    def test_mass_roundtrip(self): self.assertAlmostEqual(units.convert(units.convert(5, "lb", "kg"), "kg", "lb"), 5)
    def test_pressure(self): self.assertAlmostEqual(units.convert(1, "MPa", "kPa"), 1000)
    def test_reject_dimension(self):
        with self.assertRaises(ValueError): units.convert(12, "in", "kg")
    def test_reject_nan(self):
        with self.assertRaises(ValueError): units.convert(float("nan"), "in", "mm")


class CalcTests(unittest.TestCase):
    def test_plate(self): self.assertAlmostEqual(calc.plate_mass(1000, 1000, 10, 7850), 78.5)
    def test_cylinder(self): self.assertAlmostEqual(calc.cylinder_mass(1000, 1000, 1000), 785.398163397)
    def test_current(self): self.assertEqual(calc.dc_current(100, 20), 5)
    def test_area(self): self.assertEqual(calc.rectangle_area(10, 30), 300)
    def test_invalid(self):
        with self.assertRaises(ValueError): calc.dc_current(100, 0)


class DataTests(unittest.TestCase):
    def test_lookup(self):
        matches = parts.search_parts(parts.load_parts(SAMPLES / "parts.csv"), "STEEL", "material")
        self.assertEqual([r["part_number"] for r in matches], ["P-1001", "P-1004"])
    def test_no_match(self): self.assertEqual(parts.search_parts(parts.load_parts(SAMPLES / "parts.csv"), "missing"), [])
    def test_comparison(self):
        findings = bom.compare(bom.load_bom(SAMPLES / "bom_before.csv"), bom.load_bom(SAMPLES / "bom_after.csv"))
        self.assertEqual(bom.summary(findings), {"MODIFIED": 2, "REMOVED": 1, "ADDED": 1})
    def test_identical(self):
        records = bom.load_bom(SAMPLES / "bom_before.csv")
        self.assertEqual(bom.compare(records, records), [])
    def test_duplicate(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "duplicate.csv"
            path.write_text("part_number,revision,quantity\nA,A,1\nA,B,2\n")
            with self.assertRaises(ValueError): bom.load_bom(path)
    def test_bad_quantity(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "invalid.csv"
            path.write_text("part_number,revision,quantity\nA,A,1.5\n")
            with self.assertRaises(ValueError): bom.load_bom(path)
    def test_excel(self):
        from openpyxl import Workbook
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "sample.xlsx"
            w = Workbook(); w.active.append(["part_number", "revision", "quantity"])
            w.active.append(["0001", "A", 2]); w.save(path); w.close()
            self.assertEqual(bom.load_bom(path), {"0001":{"revision":"A","quantity":2,"description":""}})
    def test_formula_and_overwrite(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "out.csv"
            write_csv(path, ["desc"], [{"desc": "=1+1"}])
            self.assertIn("'=1+1", path.read_text())
            with self.assertRaises(FileExistsError): write_csv(path, ["desc"], [])


class TrackerTests(unittest.TestCase):
    def test_case_lifecycle(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "issues.sqlite"
            with closing(issues.connect(path)) as db:
                ident = issues.add_issue(db, "P-1234", "Regeneration", "HIGH", "Failed")
                self.assertEqual(issues.list_issues(db, "failed", "OPEN")[0]["id"], ident)
                issues.resolve_issue(db, ident, "Repaired reference")
                self.assertEqual(issues.stats(db)[0]["status"], "RESOLVED")
                with self.assertRaises(ValueError): issues.resolve_issue(db, ident, "again")
            with closing(issues.connect(path)) as db:
                self.assertEqual(issues.list_issues(db)[0]["solution"], "Repaired reference")

    def test_revision_lifecycle(self):
        with tempfile.TemporaryDirectory() as d, closing(revisions.tracker.connect(Path(d) / "changes.sqlite")) as db:
            ident = revisions.tracker.create(db, "P-1234", "A", "B", "Mounting hole", "designer")
            with self.assertRaises(ValueError): revisions.tracker.transition(db, ident, "APPROVED", "reviewer")
            for state in ("SUBMITTED", "IN_REVIEW", "APPROVED", "RELEASED"):
                revisions.tracker.transition(db, ident, state, "demo")
            self.assertEqual(revisions.status_counts(db)["RELEASED"], 1)
            self.assertEqual(len(revisions.history(db, ident)), 5)
            self.assertEqual(revisions.list_changes(db, "mounting", "RELEASED")[0]["id"], ident)


class AuditTests(unittest.TestCase):
    def test_known_findings(self):
        report = audit.audit(SAMPLES / "cad_demo", SAMPLES / "cad_references.json")
        self.assertEqual(report["scanned"], 4)
        self.assertEqual({r["code"] for r in report["findings"]},
                         {"NAME_RULE", "EXACT_CONTENT_DUPLICATE", "MISSING_REFERENCE"})
    def test_traversal(self):
        with self.assertRaises(ValueError): audit.valid_relative("../private.prt")


if __name__ == "__main__":
    unittest.main()
