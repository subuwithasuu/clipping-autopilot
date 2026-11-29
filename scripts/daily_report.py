"""Once a day, after the night's last posting window (05:30 IST), one "work done" email (GitHub issue, label
daily-report, assigned to the owner): clips made, posted links, submissions, YouTube uploads waiting, problems."""
import csv
import json
import subprocess
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
S = ROOT / "state"
REPO, OWNER = "subuwithasuu/clipping-autopilot", "subuwithasuu"
IST = timezone(timedelta(hours=5, minutes=30))


def load(p, d):
    return json.loads(p.read_text()) if p.exists() else d


def main() -> int:
    now = datetime.now(IST)
    mark = S / "daily_report_last.txt"
    if now.hour < 5 or (now.hour == 5 and now.minute < 35) or (mark.exists() and mark.read_text() == now.date().isoformat()):
        return 0
    since = (now - timedelta(hours=24)).astimezone(timezone.utc)
    made = [x for q in ("post_queue.json", "draft_queue.json") for x in load(S / q, [])
            if x.get("created", "") and datetime.fromisoformat(x["created"].replace("Z", "+00:00")
                                                               if "+" in x["created"] or "Z" in x["created"]
                                                               else x["created"] + "+00:00") >= since]
    posted = []
    for f in (ROOT / "campaigns").glob("*/posted.csv"):
        for r in csv.DictReader(open(f, encoding="utf-8")):
            if r.get("posted_at") and datetime.fromisoformat(r["posted_at"].replace("Z", "+00:00")) >= since:
                posted.append(f"- {f.parent.name} / {r['platform']}: {r['url']}")
    subs = [x for x in load(S / "submit_queue.json", []) if x.get("posted_at", "") >= since.isoformat()[:16]]
    yt = [x for x in load(S / "youtube_manual.json", []) if x.get("status") == "waiting"]
    issues = subprocess.run(["gh", "issue", "list", "-R", REPO, "--label", "needs-you", "--json", "title", "-q",
                             ".[].title"], capture_output=True, text=True).stdout.strip().splitlines()
    body = [f"**Clips made (24 h):** {len(made)}", "", f"**Posted (24 h):** {len(posted)}", *posted, "",
            f"**Links submitted to Content Rewards:** {sum(1 for x in subs if x.get('status') == 'done')} done, "
            f"{sum(1 for x in subs if x.get('status') in ('retry', 'urgent'))} still trying", "",
            f"**YOUR job today: {len(yt)} YouTube upload(s)** (each has its own issue with video, title, description, "
            f"thumbnail):", *[f"- {y['title']} -> video {y['download']}" for y in yt], "",
            "**Other things that need you:**", *([f"- {t}" for t in issues if not t.startswith('[Clipping] Upload')]
                                                 or ["- nothing"])]
    subprocess.run(["gh", "label", "create", "daily-report", "-R", REPO, "--color", "0E8A16"], capture_output=True)
    subprocess.run(["gh", "issue", "create", "-R", REPO, "--title", f"[Clipping] Work done {now:%d %b}: "
                    f"{len(posted)} posts, {len(yt)} YouTube uploads for you", "--body", "\n".join(body),
                    "--label", "daily-report", "--assignee", OWNER], check=False)
    mark.write_text(now.date().isoformat())
    print("daily report sent")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
