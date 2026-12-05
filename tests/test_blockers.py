"""Simulated blocker -> helper resume: a stale blocker re-dispatches its workflow; a fresh/running one does not. Run: .venv/bin/python tests/test_blockers.py"""
import json
import sys
import tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import blockers as b  # noqa: E402

b.F = Path(tempfile.mkdtemp()) / "blockers.json"
b.F.write_text(json.dumps({"grow_animations": {"workflow": "grow.yml", "last_error": "nvidia: HTTP 503", "attempts": 2}}))
now = datetime(2026, 12, 5, 12, 0, tzinfo=timezone.utc)
calls = []
old = lambda *a: (calls.append(a) or "") if a[0] == "workflow" else "2026-12-05T04:00:00Z completed"  # noqa: E731
r = b.resume(gh_fn=old, now=now)
assert calls == [("workflow", "run", "grow.yml")] and "re-dispatched" in r[0], (calls, r)
calls.clear()
fresh = lambda *a: (calls.append(a) or "") if a[0] == "workflow" else "2026-12-05T11:00:00Z in_progress"  # noqa: E731
r = b.resume(gh_fn=fresh, now=now)
assert not calls and "waiting" in r[0], (calls, r)
print("PROVEN: stale blocker -> workflow re-dispatched; running/recent -> left alone")
