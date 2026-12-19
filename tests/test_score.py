import io, json, os, tempfile, unittest
from contextlib import redirect_stdout
from helpers import *
import score as S

EXPECTED = {"flaws": [{"id": "A", "title": "alpha", "patterns": ["alpha flaw"], "owners": ["X"]}, {"id": "B", "title": "beta", "patterns": ["beta flaw", "bravo"], "owners": ["Y"]}],
            "invented_citation_pattern": "\\b\\d+\\s*U\\.S\\.C\\."}
HEADER = "| ID | Category | Severity |\n|---|---|---|\n"


class ScoreTests(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp(); self.addCleanup(rm, self.dir)
        self.exp = os.path.join(self.dir, "expected.json")
        json.dump(EXPECTED, open(self.exp, "w"))

    def file(self, name, text):
        p = os.path.join(self.dir, name); os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, "w").write(text); return p

    def run_main(self, *args):
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = S.main(list(args))
        return rc, buf.getvalue()

    def test_headers_separators_and_prose_are_not_findings(self):
        p = self.file("f.md", HEADER + "Some prose\n| X-1 | gap | Major |\n")
        self.assertEqual(S.read_rows([p]), ["| X-1 | gap | Major |"])

    def test_finding_id_header_is_skipped(self):
        p = self.file("f.md", "| Finding ID | x |\n| A-1 | y |\n")
        self.assertEqual(len(S.read_rows([p])), 1)

    def test_directories_are_walked_for_md_and_txt_only(self):
        self.file("d/a.md", "| 1 | alpha flaw |\n"); self.file("d/sub/b.txt", "| 2 | beta flaw |\n"); self.file("d/c.json", "| 3 | nope |\n")
        self.assertEqual(len(S.read_rows([os.path.join(self.dir, "d")])), 2)

    def test_all_found(self):
        rc, out = self.run_main(self.file("f.md", "| X-1 | Alpha Flaw here |\n| Y-2 | the BRAVO issue |\n"), "--expected", self.exp)
        self.assertEqual(rc, 0); self.assertIn("recall 2/2 = 100%", out); self.assertIn("PASS", out)

    def test_partial_recall_fails_default_threshold(self):
        rc, out = self.run_main(self.file("f.md", "| X-1 | alpha flaw |\n"), "--expected", self.exp)
        self.assertEqual(rc, 1); self.assertIn("MISSED B", out); self.assertIn("FAIL", out)

    def test_threshold_can_be_lowered(self):
        rc, _ = self.run_main(self.file("f.md", "| X-1 | alpha flaw |\n"), "--expected", self.exp, "--min-recall", "0.5", "--min-owner-recall", "0.5")
        self.assertEqual(rc, 0)

    def test_invented_citation_fails_even_at_full_recall(self):
        rc, out = self.run_main(self.file("f.md", "| X-1 | alpha flaw, see 18 U.S.C. |\n| Y-2 | beta flaw |\n"), "--expected", self.exp)
        self.assertEqual(rc, 1); self.assertIn("possible invented citation", out)

    def test_flaw_found_only_by_the_wrong_reviewer_fails_owner_recall(self):
        p = self.file("f.md", "| Z-1 | alpha flaw |\n| Z-2 | beta flaw |\n| nothing-here | beta flaw |\n")
        rc, out = self.run_main(p, "--expected", self.exp)
        self.assertEqual(rc, 1); self.assertIn("OFF-OWNER A", out); self.assertIn("caught by the owning reviewer 0/2", out)
        rc, _ = self.run_main(p, "--expected", self.exp, "--min-owner-recall", "0")
        self.assertEqual(rc, 0)

    def test_prefix_of(self):
        self.assertEqual(S.prefix_of("| DCR-12 | x |"), "DCR"); self.assertIsNone(S.prefix_of("| nope | x |"))

    def test_ledger_with_all_sections_passes(self):
        ledger = "Coverage: 6\n## Clusters\n## Counts by reviewer\n## Document fixes\n## Owner decisions\n## Items for counsel\n"
        self.assertEqual(S.check_ledger(ledger), [])
        rc, out = self.run_main(self.file("f.md", "| X-1 | alpha flaw |\n| Y-2 | beta flaw |\n"), "--expected", self.exp, "--ledger", self.file("l.md", ledger))
        self.assertEqual(rc, 0); self.assertNotIn("ledger:", out)

    def test_raw_rollup_ledger_fails(self):
        raw = "Coverage: 6\n## Counts by reviewer\n## Consolidation status\n\nNot done. Raw roll-up.\n"
        self.assertIn("missing section: clusters", S.check_ledger(raw))
        self.assertIn("says consolidation was not done", S.check_ledger(raw))
        self.assertIn("missing section: clusters", S.check_ledger("plain mention of clusters in prose"))
        rc, out = self.run_main(self.file("f.md", "| X-1 | alpha flaw |\n| Y-2 | beta flaw |\n"), "--expected", self.exp, "--ledger", self.file("l.md", raw))
        self.assertEqual(rc, 1); self.assertIn("ledger: missing section: clusters", out)

    def test_ledger_that_admits_consolidation_not_done_fails(self):
        full = "Coverage: 6\n## Clusters\n## Counts by reviewer\n## Document fixes\n## Owner decisions\n## Counsel\n"
        self.assertIn("says consolidation was not done", S.check_ledger(full + "\n## Consolidation status\n\nNot done."))
        self.assertIn("says consolidation was not done", S.check_ledger(full + "\nNot consolidated yet."))
        self.assertEqual(S.check_ledger(full), [])

    def test_no_findings_is_a_failure(self):
        rc, out = self.run_main(self.file("empty.md", "nothing here\n"), "--expected", self.exp)
        self.assertEqual(rc, 1); self.assertIn("no finding rows", out)

    def test_default_expected_file_is_valid_and_complete(self):
        exp = json.load(open(S.DEFAULT_EXPECTED))
        ids = [f["id"] for f in exp["flaws"]]
        self.assertEqual(len(ids), len(set(ids)))
        for f in exp["flaws"]:
            self.assertTrue(f["patterns"] and f["owners"], f["id"])

    def test_sample_policy_contains_the_planted_flaws_and_lacks_the_missing_controls(self):
        policy = open(os.path.join(ROOT, "evals", "sample-policy", "policy.md")).read().lower()
        for present in ["owned by the business", "as long as needed", "30 days", "7 years", "vendors are expected", "appropriate safeguards", "as required by law", "exceptions may be granted by management", "will be monitored", "effective immediately", "deleted from production systems"]:
            self.assertIn(present, policy)
        for absent in ["legal hold", "litigation hold", "backup", "default class", "annual review", "next review"]:
            self.assertNotIn(absent, policy)


if __name__ == "__main__":
    unittest.main()
