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
import yaml
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPO = os.environ.get("GITHUB_REPOSITORY") or "subuwithasuu/clipping-autopilot"
OWNER = "subuwithasuu"
LABEL = "needs-you"
MAC = sys.platform == "darwin"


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
            known = {i["id"] for i in out}
            out += [{**i, "mac": f == "health.local.json" and i["id"] not in known} for i in json.loads(p.read_text()).get("issues", []) if i.get("who") == "you"]
    sq = ROOT / "state" / "submit_queue.json"
    for x in (json.loads(sq.read_text()) if sq.exists() else []):
        if x.get("status") == "urgent":
            links = "\n".join(f"- {k}: {v}" for k, v in x["links"].items())
            out.append({"id": f"submit-{x['id']}", "title": f"Submit these links in Content Rewards NOW ({x['id']})",
                        "detail": f"Posted {x['posted_at']}; automatic submission failed.\n{links}",
                        "fix": "Open contentrewards.com > Drafts > Submit link for each URL (the 30-minute rule)."})
    pb = ROOT / "state" / "proxy_budget.json"
    if pb.exists() and json.loads(pb.read_text()).get("capped"):
        out.append({"id": "proxy-budget", "title": "YouTube proxy budget 90% used: cloud fallback stopped",
                    "detail": "state/proxy_budget.json shows the 2.3 GB IPRoyal budget is 90% used, so the cloud no longer downloads YouTube through the proxy.",
                    "fix": "Mac source fetch still works. To continue via proxy you must approve more budget in chat (no auto top-up)."})
    if datetime.now(timezone.utc) >= datetime(2027, 5, 13, tzinfo=timezone.utc):
        out.append({"id": "pat-expiry", "title": "Renew the clip-tick GitHub token (expires about 2027-05-20)",
                    "detail": "The cron-job.org hourly tick uses a fine-grained token that expires about 2027-05-20.",
                    "fix": "github.com/settings/personal-access-tokens: regenerate clip-tick, paste it in the cron-job.org header."})
    rk = sorted((ROOT / "state" / "campaigns").glob("ranking-*.json"))
    if rk:                                   # join-worthy campaigns (joining stays the owner's one tap)
        # recompute "joined" now: the ranking can predate a join (Dulude kept alerting after it was joined)
        joined = [f.parent.name for f in (ROOT / "campaigns").glob("*/rules.yaml") if not f.parent.name.startswith("_")]
        ranked = json.loads(rk[-1].read_text())
        pf_ = ROOT / "config" / "campaign_picks.json"
        picks = json.loads(pf_.read_text()) if pf_.exists() else {"picks": [], "skip": []}
        joined_names = [n.lower() for f in (ROOT / "campaigns").glob("*/rules.yaml") if not f.parent.name.startswith("_")
                        for n in (yaml.safe_load(f.read_text()).get("creator", {}).get("names") or []) if len(n) > 3]
        for c in sorted(ranked[:40], key=lambda x: x["slug"] not in picks["picks"]):
            if any(j in c["slug"] for j in joined) or any(n in c["title"].lower() for n in joined_names):
                continue                     # already ours (dir name or creator names from rules.yaml)
            if c["slug"] in picks["skip"]:
                continue
            is_pick = c["slug"] in picks["picks"]
            if picks["picks"] and not is_pick:
                continue                     # owner chose exactly which campaigns to join: no other join mails
            pf = (c.get("parts") or {}).get("fit", 0)
            trending = any("rising topic" in w for w in c.get("why", []))
            # owner 2026-12-18: also mail UNDERRATED campaigns (high score, few clippers, real budget) even when off-niche
            underrated = c.get("score", 0) >= 15 and (c.get("clippers") or 999) <= 80 and c.get("left", 0) >= 2000
            if not is_pick and not underrated and (pf < 0.6 or (pf < 0.8 and not trending)):
                continue                     # otherwise only strong niche fit or a rising topic: no noise
            if not is_pick and sum(1 for o in out if o["id"].startswith("join-")) >= 3:
                break                        # at most 3 join mails per run
            active = 0                           # owner 2026-12-18: a campaign >=90% spent, or gone from Discover, no longer uses a slot
            for f in (ROOT / "campaigns").glob("*/rules.yaml"):
                if f.parent.name.startswith("_") or "status: paused" in f.read_text():
                    continue
                nm = [n.lower() for n in (yaml.safe_load(f.read_text()).get("creator", {}).get("names") or [])]
                if any(any(n in x["title"].lower() for n in nm) and x.get("left_frac", 1) >= 0.10 for x in ranked):
                    active += 1
            if active >= 5 and not is_pick:      # capacity: max 5 campaigns that still have budget
                break
            if (is_pick or c.get("score", 0) >= 10) and not c.get("joined") and not c.get("opportunity_only"):
                p = c.get("parts") or {}
                out.append({"id": f"join-{c['slug']}", "title": f"New campaign: {c['title'][:60]} ({c.get('rate_text')}, ${c.get('left', 0):,.0f} left)",
                            "detail": f"{c.get('rate_text')} per 1K, ${c.get('left', 0):,.0f} left, {c.get('clippers')} "
                                      f"clippers, ~{p.get('days_left')} days of budget, niche fit {p.get('fit')}. "
                                      f"{'; '.join(c.get('why', []))}",
                            "fix": f"Why: {'trending now (' + '; '.join(w for w in c.get('why', []) if 'rising' in w) + ')' if trending else 'underrated (few clippers, real budget)' if underrated and pf < 0.8 else 'strong niche fit'}, ${c.get('left', 0):,.0f} budget left. Open {c.get('url') or 'https://contentrewards.com/c/discover?section=all'} , read the terms, "
                                   f"tap Join Campaign. That's all: rules, clips, posting and submitting are automatic. "
                                   f"We join at most 5 with budget left ({active} active now) so every campaign gets enough clips."})
    bf = ROOT / "state" / "blockers.json"            # cloud jobs that keep failing: ONE issue each once the helper's retries (3) did not fix it
    for name, b in (json.loads(bf.read_text()) if bf.exists() else {}).items():
        if b.get("attempts", 0) >= 3:
            out.append({"id": f"blocker-{name}", "title": f"Stuck: {name} ({b.get('step')})",
                        "detail": f"{b.get('attempts')} failed attempts, last error: {b.get('last_error', '')[:200]} ({b.get('at')})",
                        "fix": "Nothing to do unless it stays open: the weekly review reads this and the helper retries automatically. Details in state/blockers.json."})
    ym = ROOT / "state" / "youtube_manual.json"
    for y in (json.loads(ym.read_text()) if ym.exists() else []):
        if y.get("status") == "waiting":
            out.append({"id": f"yt-{y['id']}", "title": f"Upload to YouTube from your phone ({y['id']})",
                        "detail": f"1. Download the video (open in the GitHub app): {y['download']}\n"
                                  f"2. YouTube app > + > Short > pick the video.\n3. Title: {y['title']}\n"
                                  f"4. Description:\n{y['description']}\n5. Audience: No, not made for kids. "
                                  f"Visibility: Public.\n6. Thumbnail (optional, Shorts mostly use frame 0): "
                                  f"{y.get('thumbnail', 'keep the first frame')}",
                        "fix": "After uploading, paste the YouTube Shorts link as a COMMENT on this issue: the "
                               "autopilot submits it to Content Rewards and closes this issue."})
    cs = ROOT / "state" / "cr_status.json"
    if cs.exists() and not json.loads(cs.read_text()).get("logged_in", True):
        out.append({"id": "cr-login", "title": "Refresh the Content Rewards session on the Mac",
                    "detail": "The Content Rewards login (on the ARM server) is logged out, so draft upload and link submitting are paused. The Mac helper copies fresh cookies to the ARM when it is next open IF the Mac profile is still logged in.",
                    "fix": "Only if this stays open after the next Mac run: on the Mac, Terminal: cd ~/pro\\ edit/clipping-autopilot && .venv/bin/python "
                           "scripts/cr_helper.py --login  (log in in the window that opens)."})
    ys = ROOT / "state" / "yt_status.json"
    if ys.exists() and not json.loads(ys.read_text()).get("logged_in", True):
        out.append({"id": "yt-login", "title": "Refresh the YouTube Studio login on the Mac",
                    "detail": "The YouTube Studio session on the ARM server expired, so clip uploads to Scale Mindset Daily and their Content Rewards link submits are paused.",
                    "fix": "Mac Terminal: cd ~/pro\\ edit/clipping-autopilot && .venv/bin/python scripts/export_yt_session.py --list (pick the Chrome profile logged in to scalemindsetdaily), log in to studio.youtube.com in that profile, then "
                           ".venv/bin/python scripts/export_yt_session.py --profile \"Profile N\". Closes itself after the next successful ARM run."})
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
                f"the problem is gone._\n\nalert-id: {p['id']}" + ("\nseen-by: mac" if p.get("mac") else ""))
        if p["id"] in by_id:
            upd = datetime.fromisoformat(by_id[p["id"]]["updatedAt"].replace("Z", "+00:00"))
            if (now - upd).total_seconds() > 24 * 3600:
                gh("issue", "comment", str(by_id[p["id"]]["number"]), "--body", "Still happening. " + p["fix"])
        else:
            pre = "\U0001F514 JOIN NOW: " if p["id"].startswith("join-") else "\U0001F514 ACTION: " if p["id"].startswith(("submit-", "yt-", "cr-login")) else "[Clipping] "   # owner-action mails stand out in the inbox
            gh("issue", "create", "--title", f"{pre}{p['title']}", "--body", body, "--label", LABEL,
               "--assignee", OWNER)
            print(f"opened: {p['title']}")
    ym = ROOT / "state" / "youtube_manual.json"           # owner pasted a YouTube link as a comment -> submit it
    if ym.exists():
        yq = json.loads(ym.read_text())
        for y in yq:
            i = by_id.get(f"yt-{y['id']}")
            if y.get("status") != "waiting" or not i:
                continue
            com = gh("issue", "view", str(i["number"]), "--json", "comments", "-q", ".comments[].body")
            m = __import__("re").search(r"https://(?:www\.)?(?:youtube\.com/shorts/|youtu\.be/)[\w-]{11}", com or "")
            if m:
                y["status"], y["url"] = "uploaded", m.group(0)
                if y.get("kind") == "campaign":
                    sq_f = ROOT / "state" / "submit_queue.json"
                    sq = json.loads(sq_f.read_text()) if sq_f.exists() else []
                    sq.append({"id": y["id"] + "_yt", "campaign": y["campaign"], "hook": "", "caption": y["description"],
                               "links": {"youtube": y["url"]}, "posted_at": now.isoformat(timespec="minutes"),
                               "status": "pending"})
                    sq_f.write_text(json.dumps(sq, indent=1))
                current = [c for c in current if c["id"] != f"yt-{y['id']}"]
        ym.write_text(json.dumps(yq, indent=1))
    ids = {p["id"] for p in current}
    for tag, i in by_id.items():
        if not MAC and "seen-by: mac" in i["body"]:
            continue                                                         # GitHub and the server cannot see this Mac: only the Mac's own run may close it
        if tag not in ids and not tag.startswith(("watcher-", "ask-")):      # watcher issues are closed by scripts/watcher.py; ask-* are owner questions
            gh("issue", "close", str(i["number"]), "--comment", "Fixed: the autopilot no longer sees this problem.")
            print(f"closed: {i['title']}")
    print(f"{len(current)} owner alert(s) active")
    return 0


if __name__ == "__main__":
    sys.exit(main())
