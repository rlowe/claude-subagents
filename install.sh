#!/usr/bin/env bash
# Installs the agents and commands by symlink and adds the default-review rule to ~/.claude/CLAUDE.md.
# Safe to re-run. Set CLAUDE_HOME to install somewhere other than ~/.claude.
set -euo pipefail
quiet=0; hook=1
for a in "$@"; do
  case "$a" in
    --quiet) quiet=1;;
    --no-hook) hook=0;;
    *) echo "unknown option $a (use --quiet or --no-hook)" >&2; exit 2;;
  esac
done
[ "${CLAUDE_SUBAGENTS_AUTOUPDATE:-1}" = "0" ] && hook=0
say() { [ "$quiet" = 1 ] || echo "$@"; }
repo="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
dest="${CLAUDE_HOME:-$HOME/.claude}"
mkdir -p "$dest/agents" "$dest/commands"
ln -sf "$repo"/agents/*.md "$dest/agents/"
ln -sf "$repo"/commands/*.md "$dest/commands/"
# Remove links to agents or commands that no longer exist in this repo.
for d in agents commands; do
  for l in "$dest/$d"/*.md; do
    [ -L "$l" ] || continue
    t="$(readlink "$l")"
    case "$t" in "$repo"/*) [ -e "$l" ] || rm "$l";; esac
  done
done
start="<!-- claude-subagents:review-default -->"
end="<!-- /claude-subagents:review-default -->"
file="$dest/CLAUDE.md"
touch "$file"
if grep -qF "$start" "$file"; then
  # Replace the existing block so edits to the snippet are picked up.
  tmp="$(mktemp)"
  awk -v s="$start" -v e="$end" '$0==s{skip=1} !skip{print} $0==e{skip=0}' "$file" > "$tmp"
  cat "$tmp" > "$file"; rm -f "$tmp"
fi
{ printf '\n%s\n' "$start"; cat "$repo/CLAUDE.snippet.md"; printf '%s\n' "$end"; } >> "$file"
say "Installed $(ls "$repo"/agents/*.md | wc -l | tr -d ' ') agents and $(ls "$repo"/commands/*.md | wc -l | tr -d ' ') commands into $dest"
say "Restart Claude Code or run /agents to load them."

# Enable the repo's git hooks (lint before commit, install test before push) for anyone who commits here.
if [ -d "$repo/.git" ] && [ -d "$repo/.githooks" ]; then git -C "$repo" config core.hooksPath .githooks || true; fi

# Auto-update: a Claude Code SessionStart hook pulls this repo (merging forward, never resetting) and re-runs this installer,
# so new agents and commands appear without a manual git pull. Skip with --no-hook or CLAUDE_SUBAGENTS_AUTOUPDATE=0.
if [ "$hook" = 1 ]; then
  if command -v python3 >/dev/null 2>&1; then
    REPO="$repo" DEST="$dest" python3 - <<'PY'
import json, os, shutil, sys
repo, dest = os.environ["REPO"], os.environ["DEST"]
path = os.path.join(dest, "settings.json")
marker = "claude-subagents-autoupdate"
cmd = ("( cd '%s' && { git pull --no-rebase --no-edit --autostash -q || { git merge --abort 2>/dev/null; false; }; } && CLAUDE_HOME='%s' bash '%s/install.sh' --quiet --no-hook ) "
       "> '%s/claude-subagents-update.log' 2>&1 || true  # %s") % (repo, dest, repo, dest, marker)
try:
    data = json.load(open(path)) if os.path.exists(path) and os.path.getsize(path) else {}
except Exception as e:
    print("Auto-update hook not installed: %s is not valid JSON (%s). Fix it and re-run install.sh." % (path, e), file=sys.stderr); sys.exit(0)
if not isinstance(data, dict): sys.exit(0)
entries = data.setdefault("hooks", {}).setdefault("SessionStart", [])
kept = [e for e in entries if marker not in json.dumps(e)]
new = {"matcher": "startup", "hooks": [{"type": "command", "command": cmd, "timeout": 30}]}
if kept + [new] != entries:
    if os.path.exists(path) and not os.path.exists(path + ".bak-subagents"): shutil.copy(path, path + ".bak-subagents")
    data["hooks"]["SessionStart"] = kept + [new]
    json.dump(data, open(path, "w"), indent=2); open(path, "a").write("\n")
PY
    say "Auto-update is on: each new Claude Code session pulls this repo and re-installs. Turn it off with CLAUDE_SUBAGENTS_AUTOUPDATE=0 ./install.sh --no-hook, then delete the claude-subagents-autoupdate entry from $dest/settings.json."
  else
    say "python3 not found, so the auto-update hook was not installed."
  fi
fi
