#!/usr/bin/env python3
"""Cloud watcher (no Claude): every few hours look at failed workflow runs of the last 24 h.
Known transient class (rate limit / overloaded / timeout / network) -> re-run the failed jobs once. Anything else -> ONE summary needs-you
issue per workflow (alert-id watcher-<workflow>), closed by alert_issues.py's logic when the next run of that workflow succeeds.
State: state/watcher.json {run_id: "rerun"|"reported"}."""
from __future__ import annotations

import json
import re
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
F = ROOT / "state" / "watcher.json"
TRANSIENT = re.compile(r"(?i)\b(429|503|502|504)\b|rate.?limit|overloaded|quota|timed? ?out|temporarily|connection (reset|aborted)|ECONNRESET|RESOURCE_EXHAUSTED")
SKIP = {"Cloud produce"}      # long, costly: its own blockers.py logic re-dispatches it


def gh(*a) -> str:
    r = subprocess.run(["gh", *a], capture_output=True, text=True, cwd=ROOT)
    return r.stdout


def main() -> int:
    seen = json.loads(F.read_text()) if F.exists() else {}
    runs = json.loads(gh("run", "list", "--status", "failure", "-L", "30", "--json", "databaseId,name,createdAt,workflowName,headSha") or "[]")
    latest = {}
    for r in json.loads(gh("run", "list", "-L", "60", "--json", "databaseId,workflowName,conclusion,createdAt") or "[]"):
        latest.setdefault(r["workflowName"], r)               # newest run per workflow
    cutoff = datetime.now(timezone.utc) - timedelta(hours=24)
    out = []
    for r in runs:
        rid, wf = str(r["databaseId"]), r["workflowName"]
        if rid in seen or wf in SKIP or datetime.fromisoformat(r["createdAt"].replace("Z", "+00:00")) < cutoff:
            continue
        if latest.get(wf, {}).get("conclusion") == "success":     # a newer run already fixed it
            seen[rid] = "superseded"; continue
        log = gh("run", "view", rid, "--log-failed")[-6000:]
        if TRANSIENT.search(log) and "rerun" not in seen.values():
            # a re-run of an old run uses the OLD commit (fixes pushed since are ignored): start a fresh run of the workflow on main instead
            wid = gh("run", "view", rid, "--json", "workflowDatabaseId", "-q", ".workflowDatabaseId").strip()
            r = subprocess.run(["gh", "workflow", "run", wid], capture_output=True, text=True, cwd=ROOT) if wid else None
            if not r or r.returncode:
                gh("run", "rerun", rid, "--failed")
            seen[rid] = "rerun"; out.append(f"rerun {wf} {rid}")
        else:
            seen[rid] = "reported"
            tail = "\n".join(log.strip().splitlines()[-6:])[:700]
            gh("issue", "create", "--title", f"[Clipping] Workflow failing: {wf}", "--label", "needs-you", "--assignee", "subuwithasuu",
               "--body", f"Run {rid} failed and is not a known transient error.\n\n```\n{tail}\n```\n\nalert-id: watcher-{wf.replace(' ', '-')}")
            out.append(f"reported {wf} {rid}")
    for i in json.loads(gh("issue", "list", "--label", "needs-you", "--state", "open", "--json", "number,body") or "[]"):   # workflow green again -> close
        m = re.search(r"alert-id: watcher-(\S+)", i["body"] or "")
        if m and latest.get(m.group(1).replace("-", " "), {}).get("conclusion") == "success":
            gh("issue", "close", str(i["number"]), "--comment", "Fixed: the latest run is green.")
    F.write_text(json.dumps(dict(list(seen.items())[-200:]), indent=1))
    print("; ".join(out) or "watcher: nothing new")
    return 0


if __name__ == "__main__":
    sys.exit(main())
