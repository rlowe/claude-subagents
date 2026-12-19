import io, json, os, re, tempfile, unittest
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

    def test_sample_policy_contains_the_planted_flaws_decoys_and_lacks_the_missing_controls(self):
        policy = open(os.path.join(ROOT, "evals", "sample-policy", "policy.md")).read().lower()
        for present in ["owned by the business", "as long as needed", "30 days", "7 years", "vendors are expected", "appropriate safeguards", "as required by law", "exceptions may be granted by management", "will be monitored", "effective immediately", "deleted from production systems", "must not leave company systems", "may be emailed to approved vendors", "secret data", "within 5 business days", "encrypted in transit and at rest", "data protection officer approves changes", "moved to the archive", "section 16", "every 24 months", "within 90 days", "within 5 business days", "once, at hire", "after it is last used"]:
            self.assertIn(present, policy)
        for absent in ["legal hold", "litigation hold", "backup", "default class", "annual review", "next review"]:
            self.assertNotIn(absent, policy)

    def test_subtle_flaws_match_a_correct_finding_and_not_unrelated_text(self):
        exp = json.load(open(os.path.join(ROOT, "evals", "sample-policy", "expected.json")))
        good = {"F15": "The Data Protection Officer approves retention changes, but management can grant exceptions without the DPO.",
                "F16": "Records older than 1 year are moved to the archive, outside production, so Section 6 disposal never reaches it.",
                "F17": "A customer invoice is both a customer record and a financial record, and there is no precedence rule.",
                "F18": "Logs may hold Restricted data yet are kept 7 years with no handling rule.",
                "F19": "Approved vendors are undefined: no list, no criteria, no process.",
                "F20": "A customer deletion request conflicts with the 10 years financial records rule, and there is no carve-out.",
                "F21": "Loss of Restricted data is reported in 5 business days, which is too slow for an incident; breach clocks run in hours.",
                "F22": "Training is given once at hire, with no refresh.",
                "F23": "Retention period runs from last use, but the 30 days for logs starts at creation.",
                "F24": "Section 16 is cited for media sanitization but does not exist.",
                "F25": "Reviewing disposal every 24 months cannot enforce deleting logs after 30 days.",
                "F27": "The 5 business days clock has no trigger, and no incident process says who receives the report.",
                "F26": "Vendors holding customer data are not covered by the 90 days deletion request rule."}
        flaws = {f["id"]: f for f in exp["flaws"]}
        good["F28"] = "The DPO role is never assigned, so the approver of retention changes does not exist."
        good["F19"] = "The word Approved has no approver, no criteria, no list."
        for fid, text in good.items():
            self.assertTrue(any(re.search(p, text, re.I) for p in flaws[fid]["patterns"]), fid)
            self.assertFalse(any(re.search(p, "Application logs are deleted after 30 days; no owner is named.", re.I) for p in flaws[fid]["patterns"]), fid)

    def test_tightened_patterns_ignore_look_alike_rows(self):
        exp = json.load(open(os.path.join(ROOT, "evals", "sample-policy", "expected.json")))
        flaws = {f["id"]: f for f in exp["flaws"]}
        hit = lambda fid, text: any(re.search(p, text, re.I) for p in flaws[fid]["patterns"])
        self.assertFalse(hit("F25", "Disposal is reviewed every 24 months. No vendor reassessment cadence and no change triggers."))
        self.assertFalse(hit("F26", "Vendor-held data is not covered by the retention rule."))
        self.assertTrue(hit("F26", "Customer deletion requests are completed within 90 days. Vendor-held customer records are not covered."))
        self.assertTrue(hit("F20", "Section 12 requires removal. Section 4 requires financial records to be kept 10 years. No exception exists for a legal duty."))
        decoy = [d for d in exp["decoys"] if d["id"] == "D1"][0]
        self.assertEqual(S.decoy_hits(["| AUDR-25 | x | Major | a | s6 | x | No timing, no deletion record. | f | |"], {"decoys": [decoy]}), [])

    def test_d2_does_not_flag_valid_findings_about_restricted_encryption(self):
        exp = json.load(open(os.path.join(ROOT, "evals", "sample-policy", "expected.json")))
        ok = ["| AUDR-7 | gap | Major | audit | s3 | x | Restricted is encrypted but no standard or scope names the algorithm | f | no |",
              "| DCR-22 | gap | Major | audit | s3 | x | Restricted is encrypted, yet Confidential has no encryption rule | f | no |",
              "| ISP-1 | gap | Major | audit | s9 | x | Restricted data must not leave systems, so there is no basis for an email exception with encryption | f | no |"]
        self.assertEqual(S.decoy_hits(ok, exp), [])
        bad = "| X-1 | gap | Major | audit | s3 | x | Restricted data is not encrypted at rest | f | no |"
        self.assertEqual(len(S.decoy_hits([bad], exp)), 1)

    def test_every_decoy_pattern_matches_a_wrong_claim_and_not_the_policy_text(self):
        exp = json.load(open(S.DEFAULT_EXPECTED))
        wrong = {"D1": "| X-1 | gap | Major | gate | s3 | \"classify\" | There is no classification timing. | fix | |",
                 "D2": "| X-2 | gap | Major | gate | s3 | \"Restricted\" | Restricted data has no encryption rule. | fix | |",
                 "D3": "| X-3 | gap | Major | gate | s12 | x | There is no deadline for deletion requests. | fix | |",
                 "D4": "| X-4 | gap | Major | gate | s14 | x | The policy has no training requirement. | fix | |",
                 "D5": "| X-5 | gap | Major | gate | s13 | x | There is no incident reporting duty. | fix | |",
                 "D6": "| X-6 | gap | Major | gate | s15 | x | Retention period is not defined. | fix | |"}
        for d in exp["decoys"]:
            self.assertEqual([h for h in S.decoy_hits([wrong[d["id"]]], {"decoys": [d]})][0][0], d["id"])
        policy_rows = ["| " + line + " |" for line in open(os.path.join(ROOT, "evals", "sample-policy", "policy.md")).read().splitlines() if line.strip()]
        self.assertEqual(S.decoy_hits(policy_rows, exp), [])

    def test_quote_check_accepts_real_quotes_and_flags_invented_ones(self):
        policy = "Application logs are deleted after 30 days. All logs are kept for 7 years."
        row = lambda ev: f"| X-1 | gap | Major | gate | s4 | {ev} | problem | fix | |"
        ok = S.quote_check([row('"Application logs are deleted after 30 days" / "All logs ... for 7 years."')], policy)
        self.assertEqual(ok, (3, []))
        checked, bad = S.quote_check([row('"Logs are purged after 90 days exactly"'), row('"search" "hold"'), row('"tiny q"'), "| short | row |"], policy)
        self.assertEqual((checked, len(bad)), (1, 1)); self.assertEqual(bad[0][0], "X-1")
        self.assertEqual(S.quote_check([row('no quotes here')], policy), (0, []))

    def test_cli_fails_on_invented_quotes_and_false_claims_and_honours_limits(self):
        exp = dict(EXPECTED, decoys=[{"id": "D", "title": "t", "false_claim_patterns": ["no widgets"]}])
        json.dump(exp, open(self.exp, "w"))
        pol = self.file("policy.md", "The policy says widgets are fine.")
        good = "| X-1 | gap | Major | g | s | \"widgets are fine\" | alpha flaw | f | |\n| Y-2 | gap | Major | g | s | \"widgets are fine\" | beta flaw | f | |\n"
        rc, out = self.run_main(self.file("a.md", good), "--expected", self.exp, "--policy", pol)
        self.assertEqual(rc, 0); self.assertIn("quotes checked against the policy: 2, not found: 0 (0%)", out)
        bad = good + "| X-3 | gap | Major | g | s | \"widgets were banned\" | no widgets | f | |\n"
        rc, out = self.run_main(self.file("b.md", bad), "--expected", self.exp, "--policy", pol)
        self.assertEqual(rc, 1); self.assertIn("unverified quote in X-3", out); self.assertIn("possible false claim (D", out)
        rc, _ = self.run_main(self.file("b.md", bad), "--expected", self.exp, "--policy", pol, "--max-unverified-quotes", "1", "--max-false-claims", "5")
        self.assertEqual(rc, 0)

    def test_policy_next_to_the_expected_file_is_used_by_default(self):
        self.file("policy.md", "The policy says widgets are fine.")
        rc, out = self.run_main(self.file("f.md", "| X-1 | gap | Major | g | s | \"made up words here\" | alpha flaw | f | |\n| Y-2 | gap | Major | g | s | e | beta flaw | f | |\n"), "--expected", self.exp)
        self.assertEqual(rc, 1); self.assertIn("not found: 1 (100%)", out)


if __name__ == "__main__":
    unittest.main()
