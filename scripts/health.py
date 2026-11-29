"""Health check for the clipping autopilot (same idea as the Pinterest one).

Runs every 6 h on GitHub (health.yml, works with the Mac off) and from the Claude task `clipping-health` on the
Mac (`--local` adds Mac-only checks). Writes state/health.json:

  {"checked": ..., "ok": bool, "issues": [{"id", "who": "auto" | "you", "title", "detail", "fix"}]}

who = "auto": Claude can fix it in code/workflows by itself.
who = "you":  needs the owner (a login, a key, a permission, a decision). Only these get emailed, plus "auto"
              issues Claude could not fix. Max one email per issue per day (dedupe is in the Claude task).

  python scripts/health.py            # print + write state/health.json
  python scripts/health.py --local    # on the Mac: also Ollama, venv, ffmpeg, the posting task
"""
from __future__ import annotations

import argparse
import csv
import glob
import json
import os
import shutil
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STATE = ROOT / "state"
REPO = os.environ.get("GITHUB_REPOSITORY") or "subuwithasuu/clipping-autopilot"
WORKFLOWS = {"post-clip.yml": "Post clip now", "metrics.yml": "Daily views", "learn.yml": "Weekly learning",
             "tick.yml": "Hourly tick", "trends.yml": "Weekly trend scout",
             "engage.yml": "Comment replies", "research.yml": "Research brain"}
EXPECT_MIN = {"metrics.yml": 26 * 60, "tick.yml": 4 * 60, "trends.yml": 8 * 24 * 60}       # alert if no run for this long (minutes)

try:
    from dotenv import load_dotenv
    load_dotenv(ROOT / ".env")
except ImportError:
    pass


def http_json(url: str, params: dict) -> dict:
    url += "?" + urllib.parse.urlencode(params)
    try:
        with urllib.request.urlopen(url, timeout=30) as r:
            return json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        return {"_error": e.code, "_body": e.read().decode(errors="replace")[:300]}


def gh_runs(workflow: str, n: int = 3) -> list[dict]:
    r = subprocess.run(["gh", "run", "list", "--repo", REPO, "--workflow", workflow, "-L", str(n),
                        "--json", "status,conclusion,createdAt,event,databaseId"],
                       capture_output=True, text=True, timeout=60)
    if r.returncode and "not found" in r.stderr:
        return []                                   # workflow not pushed yet
    if r.returncode:
        raise RuntimeError(r.stderr.strip()[:200])
    return json.loads(r.stdout or "[]")


def run_checks(local: bool) -> list[dict]:
    now = datetime.now(timezone.utc)
    issues: list[dict] = []

    def add(id_, who, title, detail, fix):
        issues.append({"id": id_, "who": who, "title": title, "detail": detail, "fix": fix})

    def guard(name, fn):
        try:
            fn()
        except Exception as e:  # noqa: BLE001 - a broken check is itself worth a look
            add(f"check-{name}", "auto", f"Health check '{name}' crashed", str(e)[:300], "Fix scripts/health.py")

    def meta_token():
        tok = os.environ.get("META_PAGE_TOKEN")
        if not tok:
            if os.environ.get("GITHUB_ACTIONS"):
                add("meta-secret", "you", "Meta token missing in GitHub Secrets", "META_PAGE_TOKEN is empty",
                    "Run scripts/set_meta_secrets.py again")
            return
        v = os.environ.get("META_GRAPH_VERSION", "v25.0")
        r = http_json(f"https://graph.facebook.com/{v}/me", {"fields": "id,name", "access_token": tok})
        if "_error" in r:
            add("meta-token", "you", "Instagram/Facebook posting token stopped working",
                f"Graph API said {r['_error']}: {r['_body'][:150]}",
                "Open Graph API Explorer, make a new Page token, run scripts/set_meta_secrets.py (2 min)")

    def gemini():
        key = os.environ.get("GEMINI_API_KEY")
        if not key:
            return
        r = http_json("https://generativelanguage.googleapis.com/v1beta/models", {"key": key, "pageSize": 1})
        if r.get("_error") in (400, 401, 403):
            add("gemini-key", "you", "Gemini key rejected", r["_body"][:150], "Make a new key in AI Studio, zsh scripts/set_key.sh GEMINI_API_KEY")

    def metrics_problems():
        f = STATE / "metrics_problems.json"
        if not f.exists():
            return
        probs = json.loads(f.read_text()).get("problems", [])
        if any("YOUTUBE_API_KEY missing" in p["error"] for p in probs):
            add("yt-key", "you", "YouTube views can't be read yet",
                "No YOUTUBE_API_KEY, so the learning loop has no YouTube data",
                "Google Cloud console > APIs > enable YouTube Data API v3 > Credentials > API key; "
                "then: gh secret set YOUTUBE_API_KEY (docs/YOUR_TURN.md)")
        if any("instagram_manage_insights" in p["error"] or "must be granted" in p["error"] for p in probs):
            add("ig-insights", "you", "Instagram views can't be read",
                "The Page token can post but not read views (needs pages_read_engagement, read_insights, instagram_manage_insights)",
                "docs/YOUR_TURN.md > 'Let the autopilot read views' (about 3 min)")
        other = [p for p in probs if not any(k in p["error"] for k in ("YOUTUBE_API_KEY", "instagram_manage_insights", "must be granted"))]
        if other:
            add("metrics-errors", "auto", f"{len(other)} views lookups failed", json.dumps(other[:3])[:300],
                "Check scripts/metrics.py against the API error")

    def workflows():
        for wf, label in WORKFLOWS.items():
            runs = gh_runs(wf)
            if not runs:
                continue
            last = runs[0]
            if last["status"] == "completed" and last["conclusion"] == "failure":
                add(f"wf-{wf}", "auto", f"Workflow '{label}' failed", f"run {last['databaseId']} at {last['createdAt']}",
                    f"gh run view {last['databaseId']} --log-failed, then fix")
            age = (now - datetime.fromisoformat(last["createdAt"].replace("Z", "+00:00"))).total_seconds() / 60
            if wf in EXPECT_MIN and age > EXPECT_MIN[wf]:
                add(f"stale-{wf}", "auto", f"'{label}' hasn't run for {age / 60:.0f} h",
                    "GitHub skipped its schedule", f"gh workflow run {wf}; check the cron-job.org tick")

    def posting_backlog():
        for d in glob.glob(str(ROOT / "campaigns" / "*" / "drafts.csv")):
            camp = Path(d).parent
            drafts = list(csv.DictReader(open(d, encoding="utf-8")))
            posted = {r["clip_id"] for r in csv.DictReader(open(camp / "posted.csv", encoding="utf-8"))} \
                if (camp / "posted.csv").exists() else set()
            waiting = [i + 1 for i, r in enumerate(drafts) if r.get("status") == "approved"
                       and f"wojo_clip_{i + 1}" not in posted]
            last = max((r["posted_at"] for r in csv.DictReader(open(camp / "posted.csv", encoding="utf-8"))
                        if r.get("posted_at")), default="")
            if waiting and last:
                age_h = (now - datetime.fromisoformat(last.replace("Z", "+00:00"))).total_seconds() / 3600
                if age_h > 36:
                    add(f"backlog-{camp.name}", "auto", f"{len(waiting)} approved clip(s) waiting in {camp.name}",
                        f"last post {age_h:.0f} h ago; the daily posting task may not be running",
                        "Check the scheduled task clipping-post-approved and its last run")

    def mac():
        if not shutil.which("ffmpeg"):
            add("mac-ffmpeg", "auto", "ffmpeg missing on the Mac", "", "brew install ffmpeg")
        if not (ROOT / ".venv" / "bin" / "python").exists():
            add("mac-venv", "auto", "Python environment missing", ".venv not found", "Recreate .venv and pip install")
        try:
            urllib.request.urlopen("http://127.0.0.1:11434/api/tags", timeout=5)
        except Exception:  # noqa: BLE001
            add("mac-ollama", "auto", "Local model (Ollama) is down", "claude-mem falls back to Claude usage",
                "brew services restart ollama")

    def autopilot():
        st = ROOT / "state"
        hb = st / "mac_heartbeat.json"
        if hb.exists():
            at = datetime.fromisoformat(json.loads(hb.read_text())["at"])
            age = (now - (at if at.tzinfo else at.replace(tzinfo=timezone.utc))).total_seconds() / 3600
            if age > 30:
                add("mac-helper-silent", "you", "The Mac helper hasn't run for over a day",
                    f"last heartbeat {age:.0f} h ago", "Open the Mac and log in (it runs at login), or run "
                    "scripts/install_mac_helper.sh again")
            for k, v in json.loads(hb.read_text()).get("results", {}).items():
                if str(v).startswith("error"):
                    add(f"helper-{k}", "auto", f"Mac helper step '{k}' failed", str(v)[:200], "Check ~/Library/Logs/clipping-helper.log")
        yp = st / "youtube_problem.txt"
        if yp.exists() and (now - datetime.fromtimestamp(yp.stat().st_mtime, timezone.utc)).days < 2:
            txt = yp.read_text()
            add("youtube-upload", "you" if "LOGIN" in txt else "auto", "YouTube helper upload failed", txt[:200],
                "If it says LOGIN: run .venv/bin/python scripts/youtube_upload.py --login once. Otherwise fix the "
                "selectors in scripts/youtube_upload.py (the posting task uploaded that clip by hand)")
        ep = st / "engage_problem.txt"
        if ep.exists() and "must be granted" in ep.read_text() or (ep.exists() and "permission" in ep.read_text().lower()):
            add("engage-perms", "you", "Comment replies need 2 more permissions",
                "instagram_manage_comments + pages_manage_engagement", "zsh scripts/owner_setup.zsh meta")
        for qn in ("post_queue.json", "draft_queue.json"):
            q = json.loads((st / qn).read_text()) if (st / qn).exists() else []
            def created(x):
                t = datetime.fromisoformat(str(x.get("created") or "2026-01-01").replace("Z", "+00:00"))
                return t if t.tzinfo else t.replace(tzinfo=timezone.utc)
            stuck = [x["id"] for x in q if x.get("status") in ("ready", "approved", "draft_pending")
                     and (now - created(x)).days >= 4]
            if stuck:
                add(f"stuck-{qn}", "auto", f"{len(stuck)} item(s) waiting 4+ days in {qn}", ", ".join(stuck[:5]),
                    "Check the posting task runs (Scheduled > clipping-post-approved) and Content Rewards draft status")

    guard("autopilot", autopilot)
    guard("meta", meta_token)
    guard("gemini", gemini)
    guard("metrics", metrics_problems)
    guard("workflows", workflows)
    guard("backlog", posting_backlog)
    if local:
        guard("mac", mac)
    return issues


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--local", action="store_true")
    a = ap.parse_args()
    issues = run_checks(a.local)
    out = {"checked": datetime.now(timezone.utc).isoformat(timespec="minutes"), "where": "mac" if a.local else "github",
           "ok": not issues, "issues": issues}
    STATE.mkdir(exist_ok=True)
    (STATE / ("health.local.json" if a.local else "health.json")).write_text(json.dumps(out, indent=1) + "\n")
    print("OK" if not issues else f"{len(issues)} issue(s):")
    for i in issues:
        print(f"  [{i['who']}] {i['title']}: {i['detail']}\n        fix: {i['fix']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
