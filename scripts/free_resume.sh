#!/bin/bash
# Continues the work list in ~/RESUME_FREE.txt on FREE models (claude-free via OmniRoute) ONLY when the Anthropic limit is hit.
# Runs from launchd every 30 min, only inside 16:30-04:30 IST. Works on branch free/<date>, never pushes, never touches secrets, no spending.
set -u
export PATH=$HOME/bin:/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin
BACKLOG=$HOME/RESUME_FREE.txt; LOG=$HOME/Library/Logs/free_resume.log; LOCK=/tmp/free_resume.lock
H=$(TZ=Asia/Kolkata date +%H%M); [ -n "${FREE_RESUME_FORCE:-}" ] || { [ "$H" -ge 1630 ] || [ "$H" -lt 430 ]; } || exit 0   # FORCE = test only
[ -s "$BACKLOG" ] || exit 0
mkdir "$LOCK" 2>/dev/null || exit 0; trap 'rmdir "$LOCK"' EXIT
# limit probe: a failed call costs nothing; a call that works means the limit is NOT hit, so stay out of the way
probe=$(timeout 90 claude -p "ok" --max-turns 1 2>&1 | head -c 400)
[ -n "${FREE_RESUME_FORCE:-}" ] || echo "$probe" | grep -qiE "usage limit|rate limit|limit reached|out of (extra )?usage|quota" || { echo "$(date -u +%FT%TZ) limit not hit, skip" >> "$LOG"; exit 0; }
cd "$HOME/pro edit/clipping-autopilot" || exit 1
git checkout -q -B "free/$(date +%F)" || exit 1
echo "$(date -u +%FT%TZ) limit hit: running backlog on free models" >> "$LOG"
# the free gateways reject prompts over ~6000 chars: bare mode + short system prompt + 4 tools fits
M=$(.venv/bin/python scripts/free_model_pick.py 2>/dev/null || cat "$HOME/.claude_free_model" 2>/dev/null)
FREE_MODEL=${M:-auto/best-coding} FREE_FAST_MODEL=${M:-auto/best-coding} timeout 3000 claude-free --bare -p "$(cat "$BACKLOG")" --max-turns 40 \
  --system-prompt "You are a careful coding agent. Work only in this repo. Never print or write secrets. Never push." --tools "Read,Edit,Write,Bash" \
  --allowedTools "Read" "Edit" "Write" "Bash(git status:*)" "Bash(git diff:*)" "Bash(git add:*)" "Bash(git commit:*)" "Bash(.venv/bin/python scripts/health.py --local)" \
  >> "$LOG" 2>&1
echo "$(date -u +%FT%TZ) done (exit $?)" >> "$LOG"
git checkout -q main 2>/dev/null
