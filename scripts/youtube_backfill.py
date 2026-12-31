#!/usr/bin/env python3
"""Mac helper step (inside 16:30-04:30 IST): upload each POSTED clip that has no YouTube link yet to YouTube Studio through the helper Chrome
profile (scripts/youtube_upload.py: no login handled here, no credentials), then record the Shorts link in post_queue.json, posted.csv and
state/submit_queue.json (id <clip>_yt) so cr_helper.py submit sends it. Max 3 per IST day, one retry per clip, 60-120 s human-like gap.
Needs config youtube_studio_upload: true (owner approval, AGENTS.md exception). Default off.
  python scripts/youtube_backfill.py --dry-run     show what would be uploaded + run the read-only login check"""
from __future__ import annotations

import argparse
import copy
import csv
import json
import os
import random
import subprocess
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import merge_state  # noqa: E402
from post_next import allowed, by_hand, yt_caption  # noqa: E402
from youtube_upload import on_channel  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
STATE = ROOT / "state"
FIELDS = ["platform", "url", "posted_at", "clip_id", "source_video", "start_s", "end_s", "length_s", "hook_style", "hook_text", "ab_group",
          "music_track", "music_licence", "quality_gate"]
PY = sys.executable
MAX_PER_DAY = 3


def load(p: Path, d):
    return json.loads(p.read_text()) if p.exists() else d


def uploaded_today() -> int:
    ist = timezone(timedelta(hours=5, minutes=30))
    day, n, other = datetime.now(ist).date(), 0, by_hand()               # those go to other channels
    for f in (ROOT / "campaigns").glob("*/posted.csv"):
        if f.parent.name in other:
            continue
        for r in csv.DictReader(open(f, encoding="utf-8")):
            if r["platform"] == "youtube" and r.get("posted_at") and datetime.fromisoformat(r["posted_at"].replace("Z", "+00:00")).astimezone(ist).date() == day:
                n += 1
    return n


def record(x: dict, link: str) -> None:
    stamp = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    x["links"]["youtube"] = link
    with open(ROOT / "campaigns" / x["campaign"] / "posted.csv", "a", newline="", encoding="utf-8") as f:
        csv.DictWriter(f, fieldnames=FIELDS).writerow({"platform": "youtube", "url": link, "posted_at": stamp, "clip_id": x["id"], "source_video": x.get("source", ""),
            "start_s": x.get("start", ""), "end_s": x.get("end", ""), "length_s": "", "hook_style": x.get("hook_style", ""), "hook_text": x.get("hook", ""),
            "ab_group": "A", "music_track": "none", "music_licence": "none", "quality_gate": "pass"})
    sq = load(STATE / "submit_queue.json", [])
    sq.append({"id": x["id"] + "_yt", "campaign": x["campaign"], "hook": x.get("hook", ""), "caption": x["caption"], "links": {"youtube": link},
               "posted_at": stamp, "status": "pending"})
    (STATE / "submit_queue.json").write_text(json.dumps(sq, indent=1))
    # Content Rewards takes a link only within 30 min of posting: submit this one NOW, not at the end of the batch.
    subprocess.run([PY, str(ROOT / "scripts" / "cr_helper.py"), "submit"], cwd=ROOT, timeout=900)


def main() -> int:
    ap = argparse.ArgumentParser(); ap.add_argument("--dry-run", action="store_true"); ap.add_argument("--record", nargs=2, metavar=("ID", "URL"))
    a = ap.parse_args()
    import window
    cfg = yaml.safe_load((ROOT / "config" / "autopilot.yaml").read_text())
    api = bool(os.environ.get("YT_REFRESH_TOKEN") and cfg.get("youtube_api_backfill"))      # official API route: cloud/ARM, no browser (private until Google's audit passes)
    if not a.dry_run and (not (cfg.get("youtube_studio_upload") or api) or not window.inside("browser_jobs_ist")):
        print("youtube_backfill: off or outside the window"); return 0
    if os.environ.get("YT_STATE") and not Path(os.environ["YT_STATE"]).exists():
        print("youtube_backfill: no ~/yt_state.json yet"); return 0
    pq = load(STATE / "post_queue.json", []); was = copy.deepcopy(pq)
    cutoff = datetime.now(timezone.utc) - timedelta(days=14)
    todo = [x for x in pq if x.get("status") == "posted" and "youtube" not in x.get("links", {}) and not x.get("youtube") and x.get("yt_tries", 0) < 2 and x.get("campaign") and x["campaign"] not in by_hand() and allowed(x["campaign"], "youtube")
            and "youtube" in (x.get("accounts") or ["youtube"])                       # a draft the brand approved for Instagram only: its YouTube link would be refused
            and datetime.fromisoformat(x.get("posted_at", "2000-01-01T00:00:00Z").replace("Z", "+00:00")) > cutoff]
    room = MAX_PER_DAY - uploaded_today()
    if a.record:                       # recover a clip that was published but whose link was missed
        x = next(y for y in pq if y["id"] == a.record[0]); record(x, a.record[1]); x["yt_tries"] = x.get("yt_tries", 0) + 1
        (STATE / "post_queue.json").write_text(json.dumps(pq, indent=1)); print("recorded", a.record); return 0
    if a.dry_run:
        print(json.dumps({"would_upload": [x["id"] for x in todo[:max(room, 0)]], "room_today": room, "login_check": subprocess.run(
            [PY, "scripts/youtube_upload.py", "--check"], capture_output=True, text=True, timeout=180).stdout.strip()[-120:]})); return 0
    done = 0
    for x in todo[:max(room, 0)]:
        wd = ROOT / "work" / "release"; wd.mkdir(parents=True, exist_ok=True)
        mp4 = wd / f"{x['id']}.mp4"
        if not mp4.exists():
            subprocess.run(["gh", "release", "download", "clips", "--pattern", f"{x['id']}.mp4", "--dir", str(wd), "--clobber"], cwd=ROOT, capture_output=True)
        link = ""
        if mp4.exists():
            text = yt_caption(x)
            title = (text.strip().split("\n")[0])[:95]
            link = on_channel(title) if x.get("yt_tries") else ""        # the last try may have published it and only missed the link (2026-12-06): never upload it twice
            if not link:
                r = subprocess.run([PY, "scripts/youtube_api_upload.py" if api else "scripts/youtube_upload.py", str(mp4), title, text], capture_output=True, text=True, timeout=1600, cwd=ROOT)
                out = r.stdout.strip().splitlines()
                link = out[-1] if r.returncode == 0 and out and "youtube.com/shorts/" in out[-1] else ""
                if not link and "LOGIN" in (r.stderr + r.stdout):
                    print("youtube_backfill: logged out, stopping (yt-login issue opens)"); break
            for _ in range(0 if link else 9):                     # the step may break off after publishing, and Content Rewards takes the link for 30 minutes only: watch the channel for 3 minutes
                time.sleep(20)
                if link := on_channel(title):
                    break
            x["yt_tries"] = x.get("yt_tries", 0) + 1
            if not link:
                (STATE / "youtube_problem.txt").write_text(f"{datetime.now(timezone.utc).isoformat()} {x['id']}: {(r.stderr or r.stdout)[-300:]}")
        if link:
            record(x, link)
            done += 1
        was = merge_state.keep(STATE / "post_queue.json", was, pq)
        time.sleep(random.uniform(60, 120))
    print(f"youtube_backfill: {done} uploaded")
    return 0


if __name__ == "__main__":
    sys.exit(main())
