import sys, tempfile, unittest
from pathlib import Path
from contextlib import closing
sys.path.insert(0, str(Path(__file__).resolve().parent))
SAMPLES = Path(__file__).resolve().parent / "sample_data"

import cad_file_audit as audit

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
