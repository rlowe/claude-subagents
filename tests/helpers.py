import os, shutil, sys, tempfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
sys.path.insert(0, os.path.join(ROOT, "evals"))

BODY = "You are a careful reviewer. Read the document and critique it adversarially from this role only. " * 3


def agent(name, prefix="ALP", model="opus", tools="Read, Grep, Glob, Write", desc=None, body=BODY):
    desc = desc if desc is not None else f"Reviews {name}. Finding prefix {prefix}. Use on {name} documents."
    return f"---\nname: {name}\ndescription: {desc}\ntools: {tools}\nmodel: {model}\n---\n{body}\n"


def command(desc="Does a thing.", body="Run it.\n"):
    return f"---\ndescription: {desc}\nargument-hint: \"[path]\"\n---\n{body}"


README = """# Mini
2 Claude Code subagents and 1 slash-command panels.

| Agent | Model | Purpose |
|---|---|---|
| [alpha-reviewer](agents/alpha-reviewer.md) | opus | a |
| [beta-reviewer](agents/beta-reviewer.md) | opus | b |

| Command | Runs |
|---|---|
| `/doc-review` | router, prompts/p.md |
| `/doc-review-cycle` | cycle |
| `/x-panel` | panel |
"""


def write(root, rel, text):
    path = os.path.join(root, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w", encoding="utf-8").write(text)


def mini_repo():
    """A small valid repository in a temp folder. Caller removes it (use addCleanup with shutil.rmtree)."""
    root = tempfile.mkdtemp()
    write(root, "agents/alpha-reviewer.md", agent("alpha-reviewer", "ALP"))
    write(root, "agents/beta-reviewer.md", agent("beta-reviewer", "BET"))
    write(root, "commands/doc-review.md", command())
    write(root, "commands/doc-review-cycle.md", command())
    write(root, "commands/x-panel.md", command(body="Launch alpha-reviewer and beta-reviewer. Use prompts/p.md.\n"))
    write(root, "prompts/p.md", "prompt\n")
    write(root, "README.md", README)
    return root


def rm(path):
    shutil.rmtree(path, ignore_errors=True)
