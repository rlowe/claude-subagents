#!/usr/bin/env bash
# Installs the agents and commands by symlink and adds the default-review rule to ~/.claude/CLAUDE.md.
# Safe to re-run. Set CLAUDE_HOME to install somewhere other than ~/.claude.
set -euo pipefail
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
echo "Installed $(ls "$repo"/agents/*.md | wc -l | tr -d ' ') agents and $(ls "$repo"/commands/*.md | wc -l | tr -d ' ') commands into $dest"
echo "Restart Claude Code or run /agents to load them."
