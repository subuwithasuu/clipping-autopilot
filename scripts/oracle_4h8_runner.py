"""Oracle ARM 24/7 runner for the 10-day 4.8h-cadence schedule.

1. Pre-approval campaigns (parrot, psyopanime): runs `cr_helper.py drafts --headless` first to upload pending drafts
   and promote brand-approved drafts into `state/post_queue.json`.
2. Posting & <30-min CR link submission: posts due items (YouTube prioritized for Parrot), immediately runs
   `cr_helper.py submit --headless`, and calls `alert_issues.py` (GitHub `needs-you` email) on any failure.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
STATE = ROOT / "state"
PY = sys.executable


def run(cmd: list[str], timeout: int = 900) -> subprocess.CompletedProcess:
    try:
        return subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:                       # the steps after it, above all the alarms, must still run
        return subprocess.CompletedProcess(cmd, 124, "", f"{Path(cmd[1]).name} took too long, more than {timeout} s")


def alert_owner(issue_id: str, title: str, detail: str, fix: str) -> None:
    """Record a health issue and trigger alert_issues.py (GitHub issue -> email notification)."""
    hp = STATE / "health.json"
    data = json.loads(hp.read_text()) if hp.exists() else {"issues": []}
    issues = [i for i in data.get("issues", []) if i.get("id") != issue_id]
    issues.append({
        "id": issue_id,
        "who": "you",
        "title": title,
        "detail": detail,
        "fix": fix,
        "ts": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    })
    data["issues"] = issues
    hp.write_text(json.dumps(data, indent=2))
    run([PY, "scripts/alert_issues.py"], timeout=120)


def main() -> int:
    acfg = yaml.safe_load((ROOT / "config" / "autopilot.yaml").read_text()) or {}
    if not acfg.get("posting"):
        print("oracle_4h8_runner: posting is off in config/autopilot.yaml")
        return 0

    # 1. Pre-approval drafts: upload ready drafts & check for brand approvals
    dr = run([PY, "scripts/cr_helper.py", "drafts", "--headless"], timeout=900)
    if dr.returncode == 2:
        alert_owner(
            "cr-session-expired",
            "Content Rewards session expired on Oracle ARM",
            dr.stdout[-400:] + "\n" + dr.stderr[-400:],
            "Run scripts/export_cr_session.py from the Mac after logging in on Chrome 9223.",
        )
        return 2

    # 2. Dispatch due posts (IG+FB via Graph API + YouTube API when youtube_api_upload is enabled)
    pr = run([PY, "scripts/post_next.py"], timeout=900)
    if pr.stdout.strip():
        print(pr.stdout.strip().splitlines()[-1], flush=True)

    run([PY, "scripts/cr_helper.py", "submit", "--headless"], timeout=600)      # its link at once, before the other channels post; does nothing when no link waits

    # 2b. Every YouTube channel through the official API (config/channels.yaml)
    ch = run([PY, "scripts/channels.py"], timeout=1700)
    print((ch.stdout + ch.stderr[-300:]).strip(), flush=True)
    if ch.returncode == 3:
        alert_owner("yt-keys", "A YouTube channel needs a new sign-in", ch.stdout.strip().splitlines()[-1],
                    "Tell Claude or Antigravity: sign in to the YouTube channels again. They open the pages, you press Allow. If this comes every week: the Google app is still in test mode and must be published.")

    if ch.returncode == 4:
        alert_owner("yt-channel", "A YouTube channel does not take our reels", ch.stdout.strip().splitlines()[-1],
                    "Open YouTube Studio with this channel once: often it shows a notice. The other channels go on posting, and no reel is lost.")

    # 2c. Every Instagram page through the official API, as soon as it has a key (config/channels.yaml)
    ig = run([PY, "scripts/ig_channels.py"], timeout=1700)
    print((ig.stdout + ig.stderr[-300:]).strip(), flush=True)
    if ig.returncode == 3:
        alert_owner("ig-keys", "An Instagram page needs a new key", ig.stdout.strip().splitlines()[-1],
                    "In developers.facebook.com, our app, Instagram, Generate access tokens: press the button next to the page, then run `python scripts/ig_channels.py login` and paste the key.")

    if ig.returncode == 4:
        alert_owner("ig-page", "An Instagram page does not take our reels", ig.stdout.strip().splitlines()[-1],
                    "Open Instagram on your phone with this page. Often there is a question to answer, for example \"confirm it's you\". The other pages go on posting, and no reel is lost.")

    # 3. YouTube backfill (API backfill when youtube_api_backfill is enabled, else no-op)
    yb = run([PY, "scripts/youtube_backfill.py"], timeout=900)
    if yb.stdout.strip():
        print(yb.stdout.strip().splitlines()[-1], flush=True)

    # 4. Submit any pending links immediately (30-min rule)
    sr = run([PY, "scripts/cr_helper.py", "submit", "--headless"], timeout=900)
    if sr.returncode != 0:
        alert_owner(
            "cr-submit-error",
            "Content Rewards link submission failed on Oracle ARM",
            sr.stdout[-400:] + "\n" + sr.stderr[-400:],
            "Check state/submit_queue.json and submit any pending links on contentrewards.com/c/drafts.",
        )

    # 4a. Once a day: what the site really has (budgets, open or closed, every post and its verdict), also when the Mac is off
    f = STATE / "submitted.json"; read = json.loads(f.read_text()).get("read") if f.exists() else ""
    now = datetime.now(timezone.utc)
    if now.hour % 4 == 1 and (not read or now - datetime.fromisoformat(read) > timedelta(hours=20)):        # a page that does not load is not opened again every half hour
        lk = run([PY, "scripts/cr_helper.py", "look", "--headless"], timeout=600)
        print((lk.stdout + lk.stderr[-300:]).strip(), flush=True)

    # 4a2. Once an hour: has the owner joined a new campaign? GitHub sets it up from there (.github/workflows/new-campaign.yml)
    if now.minute < 30:
        nw = run([PY, "scripts/cr_helper.py", "rules", "--headless"], timeout=300)
        print((nw.stdout + nw.stderr[-300:]).strip(), flush=True)

    # 4a3. Content Rewards wants a new sign-in for one of our pages: nothing is posted there until then
    f = STATE / "cr_sign_in.json"; out = json.loads(f.read_text()) if f.exists() else {}; cfg = yaml.safe_load((ROOT / "config" / "channels.yaml").read_text())
    if gone := [f"@{n} on {p}" for p, k in (("Instagram", "instagram"), ("YouTube", "youtube")) for n, c in cfg[k].items() if c.get("campaigns") and c.get("handle", n).lower() in out.get(k, [])]:
        alert_owner("cr-sign-in", "Content Rewards wants a new sign-in for " + ", ".join(gone), "Its sign-in for this page has expired. It takes no link of it, so nothing is posted there until you have signed in again. All other pages go on.",
                    "On your phone: open contentrewards.com, Settings, Accounts. Next to the page press Sign in again and type the password of that Instagram page. No Mac needed. It posts again within the hour.")

    # 4b. A brand that has said nothing for two days gets one message (looks twice a day)
    br = run([PY, "scripts/brand_reminder.py"], timeout=600)
    print((br.stdout + br.stderr[-300:]).strip(), flush=True)

    # 4c. A brand asks for our numbers: answered within two hours, also when the Mac is closed
    if now.hour % 2 == 0 and now.minute >= 30:
        bs = run([PY, "scripts/brand_stats.py"], timeout=400)
        print((bs.stdout + bs.stderr[-300:]).strip(), flush=True)
        if bs.returncode == 3:
            alert_owner("brand-stats", "A brand wants to see your audience (countries, age)", bs.stdout.strip()[-400:],
                        "The numbers of our clips are sent already, if it says so above. The audience page can only be recorded on your Mac: open it for about 15 minutes, then it is recorded and sent by itself.")

    # 4d. Films that went out days ago: the originals stay in the GitHub release, here they would only fill the disk
    if os.environ.get("CR_STATE"):
        for f in (ROOT / "work" / "release").glob("*.mp4"):
            if datetime.now().timestamp() - f.stat().st_mtime > 3 * 86400:
                f.unlink()

    # 5. Run alert_issues.py so any urgent/stuck item emails the owner
    run([PY, "scripts/alert_issues.py"], timeout=120)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
