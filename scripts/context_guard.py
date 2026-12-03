#!/usr/bin/env python3
"""Stop hook: when the session context nears the limit, force a handoff + fresh session. Once per session."""
import json, os, sys
from pathlib import Path
LIMIT = int(os.environ.get("CTX_GUARD_TOKENS", "380000"))
d = json.load(sys.stdin)
tp, sid = d.get("transcript_path"), d.get("session_id", "x")
flag = Path.home() / ".claude" / ".ctxguard" / sid
if flag.exists() or not tp or not Path(tp).exists():
    sys.exit(0)
used = 0
for line in reversed(Path(tp).read_text(errors="replace").splitlines()):
    try:
        u = json.loads(line).get("message", {}).get("usage")
    except Exception:
        continue
    if u:
        used = u.get("input_tokens", 0) + u.get("cache_read_input_tokens", 0) + u.get("cache_creation_input_tokens", 0)
        break
if used < LIMIT:
    sys.exit(0)
flag.parent.mkdir(parents=True, exist_ok=True)
flag.write_text(str(used))
print(json.dumps({"decision": "block", "reason": f"CONTEXT GUARD: this session is at ~{used:,} tokens (limit {LIMIT:,}). Do these now, in order, then stop: "
 "1) Update HANDOFF.md 'START HERE' block: what is done, current state, exact next steps. "
 "2) Append to docs/MISTAKES.md: every mistake or wrong assumption made in THIS session (what, why, the rule that prevents it); keep the file deduped and short. "
 "3) git add HANDOFF.md docs/MISTAKES.md, commit, push. "
 "4) Load mcp__ccd_session__start_session via ToolSearch if needed, then start ONE fresh session in this folder (context fresh, use_worktree false) with the brief: 'Continue the clipping autopilot. Read AGENTS.md, HANDOFF.md and docs/MISTAKES.md first, then follow the next steps.' "
 "5) Tell the owner in one line that the new session started, then stop."}))
