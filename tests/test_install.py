import json, os, shutil, subprocess, tempfile, unittest
from helpers import *


def run(args, home, env_extra=None, path=None, cwd=None):
    env = dict(os.environ, CLAUDE_HOME=home)
    env.pop("CLAUDE_SUBAGENTS_AUTOUPDATE", None)
    env.update(env_extra or {})
    if path is not None:
        env["PATH"] = path
    return subprocess.run([shutil.which("bash"), "install.sh"] + args, cwd=cwd, env=env, capture_output=True, text=True)


class InstallBase(unittest.TestCase):
    def setUp(self):
        self.repo = tempfile.mkdtemp(); self.home = tempfile.mkdtemp()
        self.addCleanup(rm, self.repo); self.addCleanup(rm, self.home)
        for item in ("agents", "commands", "install.sh", "CLAUDE.snippet.md"):
            src = os.path.join(ROOT, item)
            (shutil.copytree if os.path.isdir(src) else shutil.copy)(src, os.path.join(self.repo, item))

    def install(self, *args, **kw):
        return run(list(args), self.home, cwd=self.repo, **kw)


class Installer(InstallBase):
    def test_links_every_agent_and_command(self):
        r = self.install()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(len(os.listdir(os.path.join(self.home, "agents"))), len(os.listdir(os.path.join(self.repo, "agents"))))
        self.assertIn("Installed", r.stdout)

    def test_quiet_prints_nothing(self):
        r = self.install("--quiet", "--no-hook")
        self.assertEqual((r.returncode, r.stdout), (0, ""))

    def test_unknown_option_exits_2(self):
        r = self.install("--bogus")
        self.assertEqual(r.returncode, 2); self.assertIn("unknown option", r.stderr)

    def test_no_hook_flag_writes_no_settings(self):
        self.install("--no-hook")
        self.assertFalse(os.path.exists(os.path.join(self.home, "settings.json")))

    def test_env_opt_out_writes_no_settings(self):
        self.install(env_extra={"CLAUDE_SUBAGENTS_AUTOUPDATE": "0"})
        self.assertFalse(os.path.exists(os.path.join(self.home, "settings.json")))

    def test_removed_agent_link_is_cleaned_up_on_rerun(self):
        self.install("--no-hook")
        victim = sorted(os.listdir(os.path.join(self.repo, "agents")))[0]
        os.remove(os.path.join(self.repo, "agents", victim))
        self.install("--no-hook")
        self.assertFalse(os.path.lexists(os.path.join(self.home, "agents", victim)))

    def test_foreign_links_are_left_alone(self):
        os.makedirs(os.path.join(self.home, "agents"))
        other = os.path.join(self.home, "elsewhere.md"); open(other, "w").write("x")
        os.symlink("/nonexistent/other.md", os.path.join(self.home, "agents", "foreign.md"))
        self.install("--no-hook")
        self.assertTrue(os.path.lexists(os.path.join(self.home, "agents", "foreign.md")))

    def test_existing_claude_md_content_is_kept_and_block_is_replaced_once(self):
        md = os.path.join(self.home, "CLAUDE.md")
        open(md, "w").write("my own rules\n<!-- claude-subagents:review-default -->\nOLD TEXT\n<!-- /claude-subagents:review-default -->\n")
        self.install("--no-hook"); self.install("--no-hook")
        text = open(md).read()
        self.assertIn("my own rules", text); self.assertNotIn("OLD TEXT", text)
        self.assertEqual(text.count("<!-- claude-subagents:review-default -->"), 1)

    def test_hook_is_written_once_and_keeps_other_settings(self):
        open(os.path.join(self.home, "settings.json"), "w").write(json.dumps({"model": "x", "hooks": {"SessionStart": [{"hooks": [{"type": "command", "command": "echo hi"}]}]}}))
        self.install(); self.install()
        d = json.load(open(os.path.join(self.home, "settings.json")))
        self.assertEqual(d["model"], "x"); self.assertEqual(len(d["hooks"]["SessionStart"]), 2)
        self.assertTrue(os.path.exists(os.path.join(self.home, "settings.json.bak-subagents")))

    def test_empty_settings_file_is_treated_as_empty(self):
        open(os.path.join(self.home, "settings.json"), "w").write("")
        self.install()
        self.assertIn("claude-subagents-autoupdate", open(os.path.join(self.home, "settings.json")).read())

    def test_invalid_settings_are_left_alone_with_a_message(self):
        open(os.path.join(self.home, "settings.json"), "w").write("{bad json")
        r = self.install()
        self.assertEqual(open(os.path.join(self.home, "settings.json")).read(), "{bad json")
        self.assertIn("not valid JSON", r.stderr)

    def test_settings_that_are_not_an_object_are_left_alone(self):
        open(os.path.join(self.home, "settings.json"), "w").write("[1, 2]")
        self.install()
        self.assertEqual(open(os.path.join(self.home, "settings.json")).read(), "[1, 2]")

    def test_without_python3_the_hook_is_skipped_with_a_message(self):
        tools = tempfile.mkdtemp(); self.addCleanup(rm, tools)
        for t in "ls ln rm mkdir touch grep awk cat mktemp wc tr dirname readlink git sed basename".split():
            p = shutil.which(t)
            if p: os.symlink(p, os.path.join(tools, t))
        r = self.install(path=tools)
        self.assertIn("python3 not found", r.stdout)
        self.assertFalse(os.path.exists(os.path.join(self.home, "settings.json")))

    def test_git_hooks_path_is_set_when_the_repo_is_a_git_clone(self):
        shutil.copytree(os.path.join(ROOT, ".githooks"), os.path.join(self.repo, ".githooks"))
        subprocess.run(["git", "init", "-q"], cwd=self.repo, check=True)
        self.install("--no-hook")
        out = subprocess.run(["git", "config", "core.hooksPath"], cwd=self.repo, capture_output=True, text=True).stdout.strip()
        self.assertEqual(out, ".githooks")


if __name__ == "__main__":
    unittest.main()
