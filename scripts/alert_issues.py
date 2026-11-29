"""Owner alerts without Claude: one GitHub issue per problem that needs the owner (GitHub emails it to them).

Reads state/health.json (+ state/health.local.json on the Mac) and state/submit_queue.json. For every "you" issue
(and every urgent link submission, i.e. posted links not submitted within ~25 min), opens an issue labelled
`needs-you`, assigned to the owner, so GitHub sends the email notification. Same problem again -> no new issue
(at most one comment per day). Problems that are gone -> the issue is closed with a short note.

  python scripts/alert_issues.py            (health.yml runs it on GitHub; mac_helper.py runs it on the Mac)
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPO = os.environ.get("GITHUB_REPOSITORY") or "subuwithasuu/clipping-autopilot"
OWNER = "subuwithasuu"
LABEL = "needs-you"


def gh(*a, check=False) -> str:
    r = subprocess.run(["gh", *a, "-R", REPO], capture_output=True, text=True, timeout=60)
    if check and r.returncode:
        raise RuntimeError(r.stderr[:200])
    return r.stdout


def problems() -> list[dict]:
    out = []
    for f in ("health.json", "health.local.json"):
        p = ROOT / "state" / f
        if p.exists():
            out += [i for i in json.loads(p.read_text()).get("issues", []) if i.get("who") == "you"]
    sq = ROOT / "state" / "submit_queue.json"
    for x in (json.loads(sq.read_text()) if sq.exists() else []):
        if x.get("status") == "urgent":
            links = "\n".join(f"- {k}: {v}" for k, v in x["links"].items())
            out.append({"id": f"submit-{x['id']}", "title": f"Submit these links in Content Rewards NOW ({x['id']})",
                        "detail": f"Posted {x['posted_at']}; automatic submission failed.\n{links}",
                        "fix": "Open contentrewards.com > Drafts > Submit link for each URL (the 30-minute rule)."})
    rk = sorted((ROOT / "state" / "campaigns").glob("ranking-*.json"))
    if rk:                                   # join-worthy campaigns (joining stays the owner's one tap)
        for c in json.loads(rk[-1].read_text())[:15]:
            if c.get("score", 0) >= 10 and not c.get("joined") and not c.get("opportunity_only"):
                p = c.get("parts", {})
                out.append({"id": f"join-{c['slug']}", "title": f"Worth joining: {c['title'][:60]}",
                            "detail": f"{c.get('rate_text')} per 1K, ${c.get('left', 0):,.0f} left, {c.get('clippers')} "
                                      f"clippers, ~{p.get('days_left')} days of budget, niche fit {p.get('fit')}. "
                                      f"{'; '.join(c.get('why', []))}",
                            "fix": "Open contentrewards.com > Discover, find it, tap Join Campaign. The autopilot does the rest."})
    seen, uniq = set(), []
    for i in out:
        if i["id"] not in seen:
            seen.add(i["id"]); uniq.append(i)
    return uniq


def main() -> int:
    gh("label", "create", LABEL, "--color", "D93F0B", "--description", "The autopilot needs the owner")
    open_ = json.loads(gh("issue", "list", "--label", LABEL, "--state", "open", "--json", "number,title,body,updatedAt",
                          "--limit", "100") or "[]")
    by_id = {}
    for i in open_:
        tag = next((ln[10:].strip() for ln in (i["body"] or "").splitlines() if ln.startswith("alert-id: ")), None)
        if tag:
            by_id[tag] = i
    now = datetime.now(timezone.utc)
    current = problems()
    for p in current:
        body = (f"**What's wrong:** {p['detail']}\n\n**What to do:** {p['fix']}\n\n"
                f"_Opened by the clipping autopilot (no Claude needed). Close it when done, or it closes itself once "
                f"the problem is gone._\n\nalert-id: {p['id']}")
        if p["id"] in by_id:
            upd = datetime.fromisoformat(by_id[p["id"]]["updatedAt"].replace("Z", "+00:00"))
            if (now - upd).total_seconds() > 24 * 3600:
                gh("issue", "comment", str(by_id[p["id"]]["number"]), "--body", "Still happening. " + p["fix"])
        else:
            gh("issue", "create", "--title", f"[Clipping] {p['title']}", "--body", body, "--label", LABEL,
               "--assignee", OWNER)
            print(f"opened: {p['title']}")
    ids = {p["id"] for p in current}
    for tag, i in by_id.items():
        if tag not in ids:
            gh("issue", "close", str(i["number"]), "--comment", "Fixed: the autopilot no longer sees this problem.")
            print(f"closed: {i['title']}")
    print(f"{len(current)} owner alert(s) active")
    return 0


if __name__ == "__main__":
    sys.exit(main())
