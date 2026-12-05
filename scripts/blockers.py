"""Blocker resume (no Claude): reads state/blockers.json (written by cloud jobs, e.g. grow_animations.py), and for each entry
re-dispatches its workflow if no run started in the last 4 h, then reports. Entries with attempts >= 3 are turned into ONE needs-you
issue by alert_issues.py (see blocker_problems). Called by mac_helper.py at every start (login, wake, 30-min tick). `--dry` prints only."""
import json
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPO = "subuwithasuu/clipping-autopilot"
F = ROOT / "state" / "blockers.json"


def gh(*a) -> str:
    return subprocess.run(["gh", *a, "-R", REPO], capture_output=True, text=True).stdout.strip()


def resume(dry: bool = False, gh_fn=gh, now: datetime | None = None) -> list[str]:
    now = now or datetime.now(timezone.utc)
    done = []
    try:
        d = json.loads(F.read_text())
    except (OSError, ValueError):
        return done
    for name, b in d.items():
        wf = b.get("workflow")
        if not wf:
            continue
        last = gh_fn("run", "list", "-w", wf, "-L", "1", "--json", "createdAt,status", "-q", '.[0] | "\\(.createdAt) \\(.status)"')
        t, _, status = last.partition(" ")
        age_h = (now - datetime.fromisoformat(t.replace("Z", "+00:00"))).total_seconds() / 3600 if t else 99
        if status != "in_progress" and age_h > 4:
            if not dry:
                gh_fn("workflow", "run", wf)
            done.append(f"{name}: re-dispatched {wf} (last run {age_h:.1f} h ago, error: {b.get('last_error', '')[:60]})")
        else:
            done.append(f"{name}: {wf} already {status or 'recent'}, waiting")
    return done


if __name__ == "__main__":
    print("; ".join(resume("--dry" in sys.argv)) or "no blockers")
