import io, os, unittest
from contextlib import redirect_stdout
from helpers import *
import lint as L


class LintBase(unittest.TestCase):
    def setUp(self):
        self.root = mini_repo()
        self.addCleanup(rm, self.root)

    def run_lint(self, use_yaml=None):
        return L.lint(self.root, use_yaml)

    def assertError(self, text, use_yaml=None):
        errors, _, _, _ = self.run_lint(use_yaml)
        self.assertTrue(any(text in e for e in errors), f"{text!r} not in {errors}")

    def assertWarning(self, text):
        _, warnings, _, _ = self.run_lint()
        self.assertTrue(any(text in w for w in warnings), f"{text!r} not in {warnings}")


class AgentRules(LintBase):
    def test_clean_repo_has_no_errors(self):
        errors, warnings, na, nc = self.run_lint()
        self.assertEqual((errors, warnings, na, nc), ([], [], 2, 3))

    def test_missing_frontmatter(self):
        write(self.root, "agents/alpha-reviewer.md", "no frontmatter here\n")
        self.assertError("missing frontmatter")

    def test_unterminated_frontmatter(self):
        write(self.root, "agents/alpha-reviewer.md", "---\nname: alpha-reviewer\n")
        self.assertError("missing frontmatter")

    @unittest.skipUnless(L.yaml, "PyYAML not installed")
    def test_invalid_yaml(self):
        write(self.root, "agents/alpha-reviewer.md", agent("alpha-reviewer", desc="Reviews a: b. Finding prefix ALP."))
        self.assertError("invalid YAML frontmatter", use_yaml=True)

    @unittest.skipUnless(L.yaml, "PyYAML not installed")
    def test_frontmatter_not_a_mapping(self):
        write(self.root, "agents/alpha-reviewer.md", "---\n- a\n- b\n---\n" + BODY)
        self.assertError("not key: value pairs", use_yaml=True)

    def test_missing_key(self):
        write(self.root, "agents/alpha-reviewer.md", "---\nname: alpha-reviewer\ndescription: d\ntools: Read\n---\n" + BODY)
        self.assertError("missing 'model'")

    def test_name_must_match_filename(self):
        write(self.root, "agents/alpha-reviewer.md", agent("wrong-name", "ALP"))
        self.assertError("does not match filename")

    def test_bad_model(self):
        write(self.root, "agents/alpha-reviewer.md", agent("alpha-reviewer", model="gpt"))
        self.assertError("model 'gpt'")

    def test_unknown_tool(self):
        write(self.root, "agents/alpha-reviewer.md", agent("alpha-reviewer", tools="Read, Teleport"))
        self.assertError("unknown tools ['Teleport']")

    def test_description_colon_space_is_caught_without_yaml(self):
        write(self.root, "agents/alpha-reviewer.md", agent("alpha-reviewer", desc="Reviews a: b. Finding prefix ALP."))
        self.assertError("breaks YAML", use_yaml=False)

    def test_description_colon_space_with_yaml_parser_flags_description(self):
        write(self.root, "agents/alpha-reviewer.md", agent("alpha-reviewer", desc="\"Reviews a: b. Finding prefix ALP.\""))
        self.assertError("description contains ': '", use_yaml=True)

    def test_long_description_warns(self):
        write(self.root, "agents/alpha-reviewer.md", agent("alpha-reviewer", desc="Finding prefix ALP. " + "x" * 700))
        self.assertWarning("routing reads every description")

    def test_duplicate_prefix(self):
        write(self.root, "agents/beta-reviewer.md", agent("beta-reviewer", "ALP"))
        self.assertError("finding prefix ALP used by")

    def test_short_body(self):
        write(self.root, "agents/alpha-reviewer.md", agent("alpha-reviewer", "ALP", body="short"))
        self.assertError("body is too short")

    def test_em_dash_warns(self):
        write(self.root, "agents/alpha-reviewer.md", agent("alpha-reviewer", "ALP", body=BODY + " \u2014 "))
        self.assertWarning("em dash")

    def test_agent_without_prefix_is_allowed(self):
        write(self.root, "agents/alpha-reviewer.md", agent("alpha-reviewer", desc="Reviews alpha. Use on alpha."))
        self.assertEqual(self.run_lint()[0], [])


class FallbackParser(LintBase):
    def test_clean_repo_without_yaml(self):
        self.assertEqual(self.run_lint(use_yaml=False)[0], [])

    def test_quoted_values_are_unquoted(self):
        write(self.root, "agents/alpha-reviewer.md", agent("alpha-reviewer", desc="\"Reviews alpha. Finding prefix ALP.\""))
        self.assertEqual(self.run_lint(use_yaml=False)[0], [])

    def test_line_that_is_not_key_value(self):
        write(self.root, "agents/alpha-reviewer.md", "---\nname alpha\n---\n" + BODY)
        self.assertError("not 'key: value'", use_yaml=False)


class CommandRules(LintBase):
    def test_missing_frontmatter(self):
        write(self.root, "commands/x-panel.md", "plain\n")
        self.assertError("commands/x-panel.md: missing frontmatter")

    def test_missing_description(self):
        write(self.root, "commands/x-panel.md", "---\nargument-hint: x\n---\nbody alpha-reviewer\n")
        self.assertError("missing description")

    def test_unknown_agent_reference(self):
        write(self.root, "commands/x-panel.md", command(body="Use ghost-reviewer.\n"))
        self.assertError("agent 'ghost-reviewer' that does not exist")

    def test_known_non_agent_phrase_is_ignored(self):
        write(self.root, "commands/x-panel.md", command(body="per-reviewer counts, alpha-reviewer\n"))
        self.assertEqual(self.run_lint()[0], [])

    def test_missing_prompt_file_in_command(self):
        write(self.root, "commands/x-panel.md", command(body="Use prompts/missing.md\n"))
        self.assertError("missing file prompts/missing.md")

    def test_missing_prompt_file_in_readme(self):
        write(self.root, "README.md", README + "\nSee prompts/nowhere.md\n")
        self.assertError("README.md: references missing file prompts/nowhere.md")


class ReadmeRules(LintBase):
    def test_unlisted_agent(self):
        write(self.root, "agents/gamma-reviewer.md", agent("gamma-reviewer", "GAM"))
        self.assertError("agent 'gamma-reviewer' is not listed")

    def test_lists_missing_agent(self):
        write(self.root, "README.md", README + "\n| [ghost](agents/ghost.md) | opus | x |\n")
        self.assertError("lists agent 'ghost' that does not exist")

    def test_agent_count_mismatch(self):
        write(self.root, "README.md", README.replace("2 Claude Code", "5 Claude Code"))
        self.assertError("says 5 agents, repo has 2")

    def test_panel_count_mismatch(self):
        write(self.root, "README.md", README.replace("1 slash-command", "4 slash-command"))
        self.assertError("says 4 panels, repo has 1")

    def test_intro_sentence_missing(self):
        write(self.root, "README.md", README.replace("2 Claude Code subagents and 1 slash-command panels.", "Hello."))
        self.assertError("intro count sentence not found")

    def test_command_not_documented(self):
        write(self.root, "README.md", README.replace("`/x-panel`", "`x`"))
        self.assertError("command /x-panel is not documented")

    def test_documents_missing_command(self):
        write(self.root, "README.md", README + "\n| `/ghost-panel` | nothing |\n")
        self.assertError("documents command /ghost-panel that does not exist")

    def test_non_panel_command_is_not_counted_as_panel(self):
        write(self.root, "commands/policy-eval.md", command())
        write(self.root, "README.md", README.replace("| `/x-panel`", "| `/policy-eval` | eval |\n| `/x-panel`"))
        self.assertEqual(self.run_lint()[0], [])


class MainFunction(unittest.TestCase):
    def run_main(self, argv):
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = L.main(argv)
        return rc, buf.getvalue()

    def test_real_repository_is_clean(self):
        rc, out = self.run_main(["lint.py"])
        self.assertEqual(rc, 0, out)
        self.assertIn("0 errors", out)

    def test_errors_and_warnings_are_printed_and_fail(self):
        root = mini_repo(); self.addCleanup(rm, root)
        write(root, "agents/alpha-reviewer.md", agent("alpha-reviewer", "ALP", body=BODY + " \u2014 "))
        write(root, "agents/beta-reviewer.md", agent("wrong", "BET"))
        rc, out = self.run_main(["lint.py", root])
        self.assertEqual(rc, 1)
        self.assertIn("warning:", out)
        self.assertIn("error:", out)


if __name__ == "__main__":
    unittest.main()
