#!/bin/bash
# Continues the work list in ~/RESUME_FREE.txt on FREE models (claude-free via OmniRoute) ONLY when the Anthropic limit is hit.
# Runs from launchd every 30 min, only inside 16:30-04:30 IST. Works on branch free/<date>, never pushes, never touches secrets, no spending.
set -u
export PATH=$HOME/bin:$HOME/.local/bin:$HOME/.npm-global/bin:/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin
BACKLOG=$HOME/RESUME_FREE.txt; LOG=$HOME/Library/Logs/free_resume.log; LOCK=/tmp/free_resume.lock
H=$(TZ=Asia/Kolkata date +%H%M); [ -n "${FREE_RESUME_FORCE:-}${FREE_RESUME_SIM:-}" ] || { [ "$H" -ge 1630 ] || [ "$H" -lt 430 ]; } || exit 0   # FORCE = test only
[ -s "$BACKLOG" ] || exit 0
mkdir "$LOCK" 2>/dev/null || exit 0; trap 'rmdir "$LOCK"' EXIT
# limit probe: a failed call costs nothing; a call that works means the limit is NOT hit, so stay out of the way
probe=${FREE_RESUME_SIM:-$(timeout 90 claude -p "ok" --max-turns 1 2>&1 | head -c 400)}   # FREE_RESUME_SIM = test: a recorded limit message instead of the live probe
[ -n "${FREE_RESUME_FORCE:-}" ] || echo "$probe" | grep -qiE "usage limit|rate limit|limit reached|out of (extra )?usage|quota" || { echo "$(date -u +%FT%TZ) limit not hit, skip" >> "$LOG"; exit 0; }
cd "$HOME/pro edit/clipping-autopilot" || exit 1
git checkout -q -B "free/$(date +%F)" || exit 1
echo "$(date -u +%FT%TZ) limit hit: running backlog on free models" >> "$LOG"
# The free gateways reject prompts over ~6000 chars and do NOT pass real tool calls (models print the call as text), so this runs in REPORT mode:
# bare claude-free, no tools, answer saved to docs/free_resume/<date>.md and committed on the branch for a human/Claude to apply later.
M=$(.venv/bin/python scripts/free_model_pick.py 2>/dev/null || cat "$HOME/.claude_free_model" 2>/dev/null)
mkdir -p docs/free_resume; OUT="docs/free_resume/$(date +%F-%H%M).md"
FREE_MODEL=${M:-auto/best-coding} FREE_FAST_MODEL=${M:-auto/best-coding} timeout 900 claude-free --bare -p "$(head -c 5000 "$BACKLOG")" \
  --system-prompt "You are a careful senior engineer. Answer the task with concrete steps or unified diffs. Never include secrets." --tools "" > "$OUT" 2>> "$LOG"
echo "$(date -u +%FT%TZ) done (exit $?) -> $OUT" >> "$LOG"
git add "$OUT" && git -c user.name=free-resume -c user.email=free-resume@users.noreply.github.com commit -qm "free resume: report $OUT" 2>> "$LOG"
git checkout -q main 2>/dev/null
