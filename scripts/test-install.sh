#!/usr/bin/env bash
# Installs into a temporary CLAUDE_HOME and checks the result. Exit 1 on failure.
set -euo pipefail
root="$(cd "$(dirname "$0")/.." && pwd)"
tmp="$(mktemp -d)"; trap 'rm -rf "$tmp"' EXIT
CLAUDE_HOME="$tmp" bash "$root/install.sh" >/dev/null
na=$(ls "$root/agents"/*.md | wc -l); nc=$(ls "$root/commands"/*.md | wc -l)
ia=$(ls "$tmp/agents" | wc -l); ic=$(ls "$tmp/commands" | wc -l)
[ "$na" = "$ia" ] || { echo "agents: repo $na, installed $ia"; exit 1; }
[ "$nc" = "$ic" ] || { echo "commands: repo $nc, installed $ic"; exit 1; }
for l in "$tmp"/agents/* "$tmp"/commands/*; do [ -e "$l" ] || { echo "broken link $l"; exit 1; }; done
CLAUDE_HOME="$tmp" bash "$root/install.sh" >/dev/null   # second run must be safe
[ "$(grep -c 'doc-review-cycle' "$tmp/CLAUDE.md")" -ge 1 ] || { echo "CLAUDE.md block missing"; exit 1; }
[ "$(grep -c "^<!-- claude-subagents:review-default -->" "$tmp/CLAUDE.md" || true)" = 1 ] || { echo "CLAUDE.md block duplicated on re-run"; exit 1; }
echo "install ok: $ia agents, $ic commands"
