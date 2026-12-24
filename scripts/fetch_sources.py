"""Mac only: download campaign source videos (YouTube blocks GitHub IPs) and upload them to release `sources`
so the GitHub Action cloud-produce.yml can render clips without the Mac. File name: <campaign>__<videoid>.mp4 (<=720p, small).
  python scripts/fetch_sources.py [--max 3]      (mac_helper.py runs it when config/autopilot.yaml has cloud_production: true)
"""
import argparse
import json
import re
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from produce import active_campaigns, load, video_id  # noqa: E402
from sources import is_youtube  # noqa: E402


def session(name: str, status: str, why: str = "") -> None:
    """state/session_status.json: last real outcome per login/cookie session (only real attempts change it)."""
    f = ROOT / "state" / "session_status.json"
    d = json.loads(f.read_text()) if f.exists() else {}
    if d.get(name, {}).get("status") != status:
        d[name] = {"status": status, "since": __import__("datetime").datetime.now(__import__("datetime").timezone.utc).isoformat(timespec="minutes"), "why": why}
        f.write_text(json.dumps(d, indent=1))


def gh(*a) -> subprocess.CompletedProcess:
    return subprocess.run(["gh", *a], capture_output=True, text=True, cwd=ROOT)


def main() -> int:
    ap = argparse.ArgumentParser(); ap.add_argument("--max", type=int, default=3); ap.add_argument("--per", type=int, default=2)
    a = ap.parse_args(); n = a.max
    if gh("release", "view", "sources").returncode:
        gh("release", "create", "sources", "--title", "sources", "--notes", "campaign source videos for cloud production", "--prerelease")
    have = {a["name"] for a in json.loads(gh("release", "view", "sources", "--json", "assets").stdout or "{}").get("assets", [])}
    prod = load(ROOT / "state" / "production.json", {})
    done = 0
    for name, rules in active_campaigns(None):
        srcs = [u for u in (rules.get("sources") or {}).get("video_list", []) + (rules.get("sources") or {}).get("provided_files", [])
                if is_youtube(u)]                 # other hosts are downloaded by the cloud itself (scripts/sources.py)
        got = 0                                         # at most --per new sources per campaign per run
        for u in srcs:
            vid = video_id(u)
            if done >= n or got >= a.per or f"{name}__{vid}.mp4" in have:
                continue
            if (prod.get(name, {}).get("sources", {}).get(vid, {}).get("status")) == "exhausted":
                continue
            f = ROOT / "work" / f"{name}__{vid}.mp4"
            f.parent.mkdir(exist_ok=True)
            # first 30 min only: the cloud transcribes ~3x realtime
            ck = os.environ.get("YT_COOKIES_BROWSER")     # e.g. "chrome:Profile 2": a throwaway Google account's profile, never the main one
            r = subprocess.run([str(ROOT / ".venv" / "bin" / "yt-dlp"), *(["--cookies-from-browser", ck] if ck else []), "-f", "bv*[height<=720][ext=mp4]+ba[ext=m4a]/b[height<=720][ext=mp4]/b",
                                "--merge-output-format", "mp4", "--download-sections", "*0-1800", "-o", str(f), u], capture_output=True, text=True, timeout=3600)
            if r.returncode or not f.exists():
                if re.search(r"(?i)pass cookies|sign in to confirm|not a bot", r.stderr):
                    session("youtube", "expired", r.stderr[-150:])       # health.py opens ONE needs-you issue, closes it when this flips back
                print(f"download failed {vid}: {r.stderr[-150:]}"); continue
            session("youtube", "ok")
            up = gh("release", "upload", "sources", str(f), "--clobber")
            f.unlink(missing_ok=True)
            print(f"uploaded {name}__{vid}.mp4" if not up.returncode else f"upload failed: {up.stderr[-150:]}")
            done += up.returncode == 0
            got += up.returncode == 0
    # the cloud job decides what is exhausted from the repo copy: keep it current
    subprocess.run(["git", "add", "state/production.json"], cwd=ROOT)
    if subprocess.run(["git", "diff", "--cached", "--quiet"], cwd=ROOT).returncode:
        subprocess.run(["git", "commit", "-qm", "Mac: production state"], cwd=ROOT)
        subprocess.run(["git", "pull", "-q", "--rebase", "-X", "theirs", "--autostash"], cwd=ROOT)
        subprocess.run(["git", "push", "-q"], cwd=ROOT)
    print(f"fetch_sources: {done} new source(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
