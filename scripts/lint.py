#!/usr/bin/env python3
"""Lint the claude-subagents repo. Exit 1 on any error. PyYAML is optional (a basic parser is used without it)."""
import collections, glob, os, re, sys

try:
    import yaml
except ImportError:  # pragma: no cover - exercised through use_yaml=False in the tests
    yaml = None

DEFAULT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VALID_MODELS = {"opus", "sonnet", "haiku", "inherit"}
VALID_TOOLS = {"Read", "Grep", "Glob", "Write", "Edit", "Bash", "WebFetch", "WebSearch", "Task", "TodoWrite"}
NON_PANELS = {"doc-review", "doc-review-cycle", "policy-eval"}  # commands that are not fixed reviewer panels
NOT_AGENTS = {"per-reviewer"}
ROLE = re.compile(r"\b([a-z][a-z0-9]*(?:-[a-z0-9]+)*-(?:reviewer|auditor|architect|strategist|scoper|advocate))\b")


def lint(root=DEFAULT_ROOT, use_yaml=None):
    """Return (errors, warnings, agent_count, command_count)."""
    parser = yaml if use_yaml is None else (yaml if use_yaml else None)
    errors, warnings = [], []
    err, warn = errors.append, warnings.append
    rd = lambda p: open(os.path.join(root, p), encoding="utf-8").read()

    def frontmatter(path):
        s = rd(path)
        parts = s.split("---")
        if not s.startswith("---") or len(parts) < 3:
            err(f"{path}: missing frontmatter")
            return None, s
        body = "---".join(parts[2:])
        if parser is None:
            fm = {}
            for line in parts[1].strip().splitlines():
                m = re.match(r"^([A-Za-z][A-Za-z0-9_-]*):\s*(.*)$", line)
                if not m:
                    err(f"{path}: frontmatter line is not 'key: value': {line[:60]}")
                    continue
                v = m.group(2).strip()
                if v[:1] not in "\"'" and ": " in v:
                    err(f"{path}: '{m.group(1)}' contains ': ' (breaks YAML)")
                fm[m.group(1)] = v.strip("\"'")
            return fm, body
        try:
            fm = parser.safe_load(parts[1])
        except parser.YAMLError as e:
            err(f"{path}: invalid YAML frontmatter ({str(e).splitlines()[0]})")
            return None, s
        if not isinstance(fm, dict):
            err(f"{path}: frontmatter is not key: value pairs")
            return None, s
        return fm, body

    agents, prefixes = {}, collections.defaultdict(list)
    for f in sorted(glob.glob(os.path.join(root, "agents", "*.md"))):
        rel = os.path.relpath(f, root)
        stem = os.path.basename(f)[:-3]
        fm, body = frontmatter(rel)
        if fm is None:
            continue
        for k in ("name", "description", "tools", "model"):
            if k not in fm:
                err(f"{rel}: missing '{k}'")
        if fm.get("name") != stem:
            err(f"{rel}: name '{fm.get('name')}' does not match filename")
        if fm.get("model") not in VALID_MODELS:
            err(f"{rel}: model '{fm.get('model')}' not one of {sorted(VALID_MODELS)}")
        tools = [t.strip() for t in str(fm.get("tools", "")).split(",") if t.strip()]
        bad = [t for t in tools if t not in VALID_TOOLS]
        if bad:
            err(f"{rel}: unknown tools {bad}")
        d = str(fm.get("description", ""))
        if ": " in d:
            err(f"{rel}: description contains ': ' (breaks YAML)")
        if len(d) > 600:
            warn(f"{rel}: description is {len(d)} chars; routing reads every description")
        m = re.search(r"Finding prefix ([A-Z0-9]+)", d)
        if m:
            prefixes[m.group(1)].append(stem)
        if len(body.strip()) < 200:
            err(f"{rel}: body is too short to be a useful prompt")
        if "\u2014" in rd(rel):
            warn(f"{rel}: contains an em dash")
        agents[stem] = fm
    for p, names in prefixes.items():
        if len(names) > 1:
            err(f"finding prefix {p} used by {names}")

    commands = {}
    command_files = sorted(glob.glob(os.path.join(root, "commands", "*.md")))
    for f in command_files:
        rel = os.path.relpath(f, root)
        fm, _ = frontmatter(rel)
        if fm is None:
            continue
        if not fm.get("description"):
            err(f"{rel}: missing description")
        commands[os.path.basename(f)[:-3]] = fm

    for f in command_files:
        rel = os.path.relpath(f, root)
        for n in sorted(set(ROLE.findall(rd(rel)))):
            if n not in agents and n not in NOT_AGENTS:
                err(f"{rel}: references agent '{n}' that does not exist")
    docs = ["commands/" + os.path.basename(f) for f in command_files] + ["README.md"]
    for rel in docs:
        for pr in sorted(set(re.findall(r"prompts/[A-Za-z0-9_./-]+\.md", rd(rel)))):
            if not os.path.exists(os.path.join(root, pr)):
                err(f"{rel}: references missing file {pr}")

    readme = rd("README.md")
    linked = set(re.findall(r"\(agents/([a-z0-9-]+)\.md\)", readme))
    for a in sorted(set(agents) - linked):
        err(f"README.md: agent '{a}' is not listed")
    for a in sorted(linked - set(agents)):
        err(f"README.md: lists agent '{a}' that does not exist")
    m = re.search(r"(\d+) Claude Code subagents and (\d+) slash-command panels", readme)
    if not m:
        err("README.md: intro count sentence not found")
    else:
        panels = len(set(commands) - NON_PANELS)
        if int(m.group(1)) != len(agents):
            err(f"README.md: says {m.group(1)} agents, repo has {len(agents)}")
        if int(m.group(2)) != panels:
            err(f"README.md: says {m.group(2)} panels, repo has {panels}")
    for c in sorted(commands):
        if f"`/{c}" not in readme:
            err(f"README.md: command /{c} is not documented")
    for c in sorted(set(re.findall(r"^\| `/([a-z0-9-]+)`", readme, re.M)) - set(commands)):
        err(f"README.md: documents command /{c} that does not exist")
    return errors, warnings, len(agents), len(commands)


def main(argv):
    root = argv[1] if len(argv) > 1 else DEFAULT_ROOT
    if yaml is None:  # pragma: no cover
        print("warning: PyYAML not installed, using a basic frontmatter parser (pip install pyyaml for full checks)")
    errors, warnings, na, nc = lint(root)
    for w in warnings:
        print("warning:", w)
    for e in errors:
        print("error:", e)
    print(f"{na} agents, {nc} commands, {len(errors)} errors, {len(warnings)} warnings")
    return 1 if errors else 0


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main(sys.argv))
