import os, tempfile, unittest
import helpers  # noqa: F401  (sets sys.path)
import verify_review as V

HDR = "| ID | Category | Severity | Gate | Location | Evidence | Problem | Fix | Owner |\n|---|---|---|---|---|---|---|---|---|\n"


def frow(fid, sev="Major", ev='"as long as needed"'):
    return f"| {fid} | gap | {sev} | audit | s4 | {ev} | p | f | no |\n"


LEDGER = """# Ledger
## Coverage
x
## Clusters
| Cluster | Source IDs | Severities given | Final | Reason |
|---|---|---|---|---|
| C1. One | ALP-1, BET-1 | Blocker x1, Major x1 | Major | r |
| C2. Two | ALP-2 | m | Minor | r |
## Counts by reviewer
| Reviewer | Blocker | Major | Minor | Total |
|---|---|---|---|---|
| alpha | 1 | 1 | 1 | 3 |
| beta | 0 | 1 | 0 | 1 |
| Total | 1 | 2 | 1 | 4 |
## Document fixes
x
## Owner decisions
x
## Counsel items
x
"""


class Base(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp()

    def put(self, name, text):
        p = os.path.join(self.d, name)
        with open(p, "w", encoding="utf-8") as fh:
            fh.write(text)
        return p

    def setup_findings(self, extra_beta=""):
        os.makedirs(os.path.join(self.d, "f"), exist_ok=True)
        self.put("f/alpha.md", HDR + frow("ALP-1", "Blocker") + frow("ALP-2", "Minor") + frow("ALP-3", "Major"))
        self.put("f/beta.md", HDR + frow("BET-1", "Major") + extra_beta)
        return os.path.join(self.d, "f")


class TestParts(Base):
    def test_expand_and_parse(self):
        f = self.setup_findings()
        found, src = V.parse_findings([f, self.put("x.txt", HDR + frow("GAM-1", "Low"))])
        self.assertEqual(found["ALP-1"], "Blocker")
        self.assertEqual(src["BET-1"], "beta")
        self.assertEqual(found["GAM-1"], "Low")
        self.assertEqual(len(V.expand([f])), 2)

    def test_severity_with_parenthetical_counts_as_plain_severity(self):
        found, _ = V.parse_findings([self.put("p.md", HDR + frow("ALP-1", "Major (likely)"))])
        self.assertEqual(found["ALP-1"], "Major")

    def test_non_id_rows_skipped(self):
        found, _ = V.parse_findings([self.put("a.md", "| Not | An | Id |\n" + frow("ALP-1"))])
        self.assertEqual(list(found), ["ALP-1"])

    def test_parse_tally(self):
        self.assertEqual(V.parse_tally("Blocker x2, Major \u00d7 1")["Blocker"], 2)
        self.assertEqual(V.parse_tally("B, M, m")["Minor"], 1)
        self.assertIsNone(V.parse_tally("Major"))
        self.assertIsNone(V.parse_tally(""))

    def test_sections_and_rows(self):
        s = V.sections("intro\n# A\n|x|y|\n|---|---|\n|1|2|\n## B\ntext")
        self.assertIn("a", s)
        self.assertEqual(V.table_rows(s["a"]), [["x", "y"], ["1", "2"]])


class TestVerify(Base):
    def run_verify(self, ledger, findings=None):
        f = findings or self.setup_findings()
        found, src = V.parse_findings([f])
        return V.verify(ledger, found, src)

    def test_complete_ledger_with_one_left_out(self):
        probs = self.run_verify(LEDGER)
        self.assertEqual(len(probs), 1)
        self.assertIn("ALP-3", probs[0])

    def test_clean(self):
        ledger = LEDGER.replace("| C2. Two | ALP-2 | m |", "| C2. Two | ALP-2, ALP-3 | Minor x1, Major x1 |")
        self.assertEqual(self.run_verify(ledger), [])

    def test_many_left_out_truncates_list(self):
        extra = "".join(frow(f"BET-{i}") for i in range(2, 20))
        probs = self.run_verify(LEDGER, self.setup_findings(extra))
        self.assertTrue(any(p.endswith("...") for p in probs))

    def test_unknown_id_and_bad_tally_and_duplicate(self):
        ledger = LEDGER.replace("ALP-2 | m |", "ALP-2, ZZZ-9 | Blocker x4 |")
        probs = self.run_verify(ledger)
        self.assertTrue(any("ZZZ-9" in p for p in probs))
        self.assertTrue(any("ledger says" in p for p in probs))
        dup = LEDGER.replace("| C2. Two | ALP-2 | m |", "| C1. One | ALP-2 | m |")
        self.assertTrue(any("appears 2 times" in p for p in self.run_verify(dup)))

    def test_cluster_without_ids_or_tally_is_skipped(self):
        ledger = LEDGER + "\n"
        ledger = ledger.replace("| C2. Two | ALP-2 | m | Minor | r |", "| C2. Two | ALP-2 | n/a | Minor | r |\n| note | none | x | y | z |")
        self.assertFalse(any("ledger says" in p for p in self.run_verify(ledger)))

    def test_counts_table_mismatches(self):
        bad = LEDGER.replace("| alpha | 1 | 1 | 1 | 3 |", "| alpha | 1 | 1 | 1 | 9 |").replace("| Total | 1 | 2 | 1 | 4 |", "| Total | 1 | 2 | 1 | 7 |")
        probs = self.run_verify(bad)
        self.assertTrue(any("alpha' total: ledger 9" in p for p in probs))
        self.assertTrue(any("'Total' total: ledger 7" in p for p in probs))

    def test_counts_row_by_file_name_prefix_and_unknown_row(self):
        led = LEDGER.replace("| alpha |", "| Alpha Reviewer | ALP |").replace("| Reviewer | Blocker", "| Reviewer | Prefix | Blocker")
        self.assertFalse(any("matches no reviewer" in p for p in self.run_verify(led)))
        by_file = LEDGER.replace("| alpha |", "| alpha-reviewer |")
        self.setup_findings()
        os.rename(os.path.join(self.d, "f/alpha.md"), os.path.join(self.d, "f/alpha-reviewer.md"))
        self.assertFalse(any("matches no reviewer" in p for p in self.run_verify(by_file, os.path.join(self.d, "f"))))
        unknown = LEDGER.replace("| beta |", "| nobody |")
        self.assertTrue(any("matches no reviewer" in p for p in self.run_verify(unknown)))

    def test_non_numeric_count_cell_ignored_and_short_row(self):
        led = LEDGER.replace("| beta | 0 | 1 | 0 | 1 |", "| beta | n/a |")
        self.assertFalse(any("beta" in p and "ledger" in p for p in self.run_verify(led)))

    def test_counts_section_without_table(self):
        led = LEDGER.replace("| Reviewer | Blocker | Major | Minor | Total |\n|---|---|---|---|---|\n", "").replace("| alpha | 1 | 1 | 1 | 3 |\n| beta | 0 | 1 | 0 | 1 |\n| Total | 1 | 2 | 1 | 4 |\n", "none\n")
        self.assertTrue(any("no table" in p for p in self.run_verify(led)))


class TestEarlier(Base):
    def test_every_earlier_id_needs_a_ruling(self):
        f = self.setup_findings()
        found, src = V.parse_findings([f])
        ok = V.verify(LEDGER + "ALP-3 ruled", found, src, earlier=["ALP-1", "BET-1"])
        self.assertEqual([p for p in ok if "earlier passes" in p], [])
        many = V.verify(LEDGER, found, src, earlier=[f"OLD-{i}" for i in range(20)])
        bad = [p for p in many if "earlier passes" in p][0]
        self.assertTrue(bad.startswith("20 findings") and bad.endswith("..."))

    def test_main_with_earlier(self):
        f = self.setup_findings()
        os.makedirs(os.path.join(self.d, "old"))
        self.put("old/a.md", HDR + frow("OLD-1"))
        led = self.put("l.md", LEDGER.replace("ALP-2 | m |", "ALP-2, ALP-3 | Minor x1, Major x1 |") + "\nOLD-1 confirmed\n")
        self.assertEqual(V.main(["--ledger", led, "--findings", f, "--earlier", os.path.join(self.d, "old")]), 0)
        led2 = self.put("l2.md", LEDGER.replace("ALP-2 | m |", "ALP-2, ALP-3 | Minor x1, Major x1 |"))
        self.assertEqual(V.main(["--ledger", led2, "--findings", f, "--earlier", os.path.join(self.d, "old")]), 1)


class TestMain(Base):
    def test_main_paths(self):
        f = self.setup_findings()
        led = self.put("l.md", LEDGER)
        tgt = self.put("t.md", "Records are kept as long as needed.\n")
        self.assertEqual(V.main(["--ledger", led, "--findings", f, "--target", tgt]), 1)
        good = self.put("g.md", LEDGER.replace("ALP-2 |", "ALP-2, ALP-3 |").replace("| m |", "| Minor x1, Major x1 |"))
        self.assertEqual(V.main(["--ledger", good, "--findings", f, "--target", tgt]), 0)
        self.assertEqual(V.main(["--ledger", good, "--findings", f]), 0)

    def test_main_bad_quotes_and_empty(self):
        os.makedirs(os.path.join(self.d, "g"))
        self.put("g/a.md", HDR + frow("ALP-1", "Major", '"a made up sentence here"'))
        led = self.put("l.md", "## Clusters\n| C | ALP-1 | Major x1 | Major | r |\n")
        tgt = self.put("t.md", "unrelated text\n")
        self.assertEqual(V.main(["--ledger", led, "--findings", os.path.join(self.d, "g"), "--target", tgt]), 1)
        empty = self.put("e.md", "nothing here\n")
        self.assertEqual(V.main(["--ledger", led, "--findings", empty]), 1)


if __name__ == "__main__":
    unittest.main()
