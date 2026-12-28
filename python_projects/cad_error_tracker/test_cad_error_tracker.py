import sys, tempfile, unittest
from pathlib import Path
from contextlib import closing
sys.path.insert(0, str(Path(__file__).resolve().parent))
SAMPLES = Path(__file__).resolve().parent / "sample_data"

import cad_error_tracker as issues

class IssueTests(unittest.TestCase):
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

if __name__ == "__main__":
    unittest.main()
