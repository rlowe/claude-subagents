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

# Auto-update hook: written once, valid JSON, idempotent, opt-out works.
python3 - "$tmp/settings.json" <<'PY'
import json,sys
d=json.load(open(sys.argv[1])); e=d["hooks"]["SessionStart"]
assert len(e)==1 and "claude-subagents-autoupdate" in e[0]["hooks"][0]["command"], e
PY
tmp2="$(mktemp -d)"; CLAUDE_SUBAGENTS_AUTOUPDATE=0 CLAUDE_HOME="$tmp2" bash "$root/install.sh" >/dev/null
[ ! -e "$tmp2/settings.json" ] || { echo "opt-out ignored"; exit 1; }
# Existing settings are preserved and an invalid file is left alone.
echo '{"model":"x","hooks":{"SessionStart":[{"hooks":[{"type":"command","command":"echo hi"}]}]}}' > "$tmp2/settings.json"
CLAUDE_HOME="$tmp2" bash "$root/install.sh" >/dev/null
python3 -c "import json,sys;d=json.load(open('$tmp2/settings.json'));assert d['model']=='x' and len(d['hooks']['SessionStart'])==2" || { echo "settings not merged"; exit 1; }
echo '{bad json' > "$tmp2/settings.json"; CLAUDE_HOME="$tmp2" bash "$root/install.sh" >/dev/null 2>&1
[ "$(cat "$tmp2/settings.json")" = '{bad json' ] || { echo "invalid settings overwritten"; exit 1; }
# End to end: a new agent pushed upstream shows up after running the hook command, with no manual pull.
o="$tmp/origin.git"; git clone -q --bare "$root" "$o"
git clone -q "$o" "$tmp/user"; git clone -q "$o" "$tmp/dev"
g() { git -C "$1" -c user.name=t -c user.email=t@example.com "${@:2}"; }
sed 's/^name: .*/name: zz-autoupdate-probe/' "$root/agents/cui-handling-policy-reviewer.md" > "$tmp/dev/agents/zz-autoupdate-probe.md"
g "$tmp/dev" add -A; g "$tmp/dev" commit -qm probe; g "$tmp/dev" push -q origin HEAD
h="$tmp/hometest"; CLAUDE_HOME="$h" bash "$tmp/user/install.sh" >/dev/null
[ ! -e "$h/agents/zz-autoupdate-probe.md" ] || { echo "probe present too early"; exit 1; }
cmd=$(python3 -c "import json;print(json.load(open('$h/settings.json'))['hooks']['SessionStart'][0]['hooks'][0]['command'])")
bash -c "$cmd"
[ -e "$h/agents/zz-autoupdate-probe.md" ] || { echo "hook did not pull and install"; cat "$h/claude-subagents-update.log"; exit 1; }
# Diverged clone: a local commit plus a new upstream commit must merge forward, keeping both.
echo "local note" > "$tmp/user/LOCAL.txt"; g "$tmp/user" add -A; g "$tmp/user" commit -q --no-verify -m local
sed 's/^name: .*/name: zz-autoupdate-probe2/' "$root/agents/cui-handling-policy-reviewer.md" > "$tmp/dev/agents/zz-autoupdate-probe2.md"
g "$tmp/dev" add -A; g "$tmp/dev" commit -qm probe2; g "$tmp/dev" push -q origin HEAD
GIT_AUTHOR_NAME=t GIT_AUTHOR_EMAIL=t@e.com GIT_COMMITTER_NAME=t GIT_COMMITTER_EMAIL=t@e.com bash -c "$cmd"
[ -e "$h/agents/zz-autoupdate-probe2.md" ] && [ -e "$tmp/user/LOCAL.txt" ] || { echo "diverged clone not merged forward"; cat "$h/claude-subagents-update.log"; exit 1; }
[ -z "$(git -C "$tmp/user" status --porcelain)" ] || { echo "dirty after merge"; exit 1; }
# Git hooks: enabled by the installer, block a bad commit, allow a good one (clean clone, so earlier probes do not count).
git clone -q "$root" "$tmp/hk"; CLAUDE_HOME="$tmp/hkhome" bash "$tmp/hk/install.sh" >/dev/null
[ "$(git -C "$tmp/hk" config core.hooksPath)" = ".githooks" ] || { echo "hooksPath not set by installer"; exit 1; }
sed 's/^name: .*/name: zz-bad/' "$root/agents/cui-handling-policy-reviewer.md" > "$tmp/hk/agents/cui-copy.md"   # name does not match filename
git -C "$tmp/hk" add -A
if g "$tmp/hk" commit -qm bad >/dev/null 2>&1; then echo "pre-commit allowed a bad agent"; exit 1; fi
git -C "$tmp/hk" reset -q; rm "$tmp/hk/agents/cui-copy.md"
echo "x" > "$tmp/hk/note.txt"; git -C "$tmp/hk" add -A
g "$tmp/hk" commit -qm good >/dev/null 2>&1 || { echo "pre-commit blocked a good commit"; exit 1; }
echo "install ok: $ia agents, $ic commands, auto-update verified, including a diverged clone, git hooks enforced"
