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
import contextlib
import csv
import fcntl
import glob
import json
import re
import os
import shutil
import sqlite3
import subprocess
import sys
import time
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
             "engage.yml": "Comment replies", "research.yml": "Research brain",
             "weekly-review.yml": "Weekly review", "grow.yml": "Grow animations"}
EXPECT_MIN = {"metrics.yml": 26 * 60, "tick.yml": 4 * 60, "trends.yml": 8 * 24 * 60, "weekly-review.yml": 9 * 24 * 60, "grow.yml": 3 * 24 * 60}       # alert if no run for this long (minutes)

try:
    from dotenv import load_dotenv
    load_dotenv(ROOT / ".env")
except ImportError:
    pass


def mac_expected() -> bool:
    """false in config/autopilot.yaml: the Mac may stay closed for weeks, so it is no news that it is off and that its own jobs did not run."""
    import yaml
    return bool((yaml.safe_load((ROOT / "config" / "autopilot.yaml").read_text()) or {}).get("mac_expected", True))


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


def loop_issues() -> list[dict]:
    """The loop (supervisor.py, this Mac only) mails the owner by itself. Here is what it cannot tell: that it has no mail login, or does not run."""
    out, data, home = [], ROOT / "data", Path.home()
    if (data / "clipping.db").exists():
        with contextlib.closing(sqlite3.connect(data / "clipping.db")) as c:
            unread = [i for (i,) in c.execute("SELECT id FROM reels WHERE status='waiting'") if (data / "outbox" / f"ask_{i}.eml").exists()]
            refused = c.execute("SELECT 1 FROM runs WHERE fails >= 3 AND (error LIKE 'SMTPAuthenticationError%' OR error LIKE '%[AUTHENTICATIONFAILED]%')").fetchone()
        if refused:
            out.append({"id": "loop-no-mail", "who": "you", "title": "Google refused the mail password of the clipping loop", "detail": "It cannot send you reels or read your answers.",
                        "fix": "Terminal: cd ~/\"pro edit/clipping-autopilot\" && ./start_autopilot.sh --setup. It asks for a new app password."})
        elif unread:
            out.append({"id": "loop-no-mail", "who": "you", "title": "Finished reels wait for your yes, but the loop has no mail login",
                        "detail": "Until it has one, every mail of the loop is only a file on your Mac.",
                        "fix": 'See the reels: Terminal, cd ~/"pro edit/clipping-autopilot" && ./start_autopilot.sh --status. To get them by mail run the same with --setup, it asks for everything once.'})
    if (home / "Library" / "LaunchAgents" / "com.scalemindsetdaily.autopilot.plist").exists():
        with open(data / "supervisor.lock", "a") as f:
            try:
                fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
                log = ROOT / "logs" / "launchd.log"
                said = (log.read_text().strip().splitlines() if log.exists() else [])[-1:] or ["it left no message"]
                out.append({"id": "loop-off", "who": "you", "title": "The clipping loop does not stay on", "detail": f"Its last message: {said[0][:200].replace(str(home), '~')}",
                            "fix": 'Terminal: cd ~/"pro edit/clipping-autopilot" && ./start_autopilot.sh. If the Mac asks whether Python may read your Documents folder, allow it.'})
            except BlockingIOError:
                pass                                # it runs
    return out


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

    def micro():                                    # daily read-only look at the Oracle micro server (Mac only: needs the ssh key)
        home = Path.home()
        ipf, key = home / "scripts" / "oracle_micro_ip.txt", home / ".ssh" / "oracle_free"
        stamp = ROOT / "work" / "micro_check.txt"
        if not (ipf.exists() and key.exists()) or (stamp.exists() and time.time() - stamp.stat().st_mtime < 20 * 3600):
            return
        r = subprocess.run(["ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=10", "-i", str(key), f"ubuntu@{ipf.read_text().strip()}",
                            "tail -1 ~/scripts/oracle_grab.log; echo ==; ls ~/scripts/oracle_ip.txt 2>/dev/null && echo ARM; echo ==; tail -3 ~/kick.log 2>/dev/null"],
                           capture_output=True, text=True, timeout=40)
        if r.returncode and not r.stdout:
            add("micro-unreachable", "you", "Oracle micro server unreachable", r.stderr[:150], "Check the instance in the Oracle console")
            return
        stamp.parent.mkdir(exist_ok=True); stamp.write_text(r.stdout)
        grab, arm, kick = (r.stdout.split("==\n") + ["", "", ""])[:3]
        if "ARM" in arm:
            add("arm-created", "you", "ARM server created, move jobs", "~/scripts/oracle_ip.txt exists on the micro server",
                "Tell the autopilot agent: the free ARM server is ready, move the render jobs there")
        m = re.match(r"(\d{4}-\d\d-\d\d \d\d:\d\d:\d\d)", grab.strip())
        if m and not re.search(r"^cr_on_arm: *true", (ROOT / "config" / "autopilot.yaml").read_text(), re.M) and (now - datetime.fromisoformat(m.group(1)).replace(tzinfo=timezone.utc)).total_seconds() > 3 * 3600:
            add("oracle-grab-dead", "you", "Oracle ARM grab script stopped", f"last log line {m.group(1)} UTC",
                "ssh to the micro server and restart ~/scripts/oracle_grab.py")
        if re.search(r"error|fail|denied|401|403", kick, re.I):
            add("micro-kick-errors", "you", "Micro server kicker has errors", kick.strip()[-200:], "ssh in and read ~/kick.log")

    def cloud_produce():
        runs = gh_runs("cloud-produce.yml", 2)
        if len(runs) == 2 and all(r["conclusion"] == "failure" for r in runs):
            add("cloud-produce-2x", "you", "Cloud produce failed twice in a row", f"runs {runs[0]['databaseId']}, {runs[1]['databaseId']}",
                "gh run view <id> --log-failed")

    def sources_failing():
        try:
            prod = json.loads((STATE / "production.json").read_text())
        except (OSError, ValueError):
            return
        for camp, v in prod.items():
            ss = (v.get("sources") or {}) if isinstance(v, dict) else {}
            bad = [k for k, x in ss.items() if x.get("status") in ("download_failed", "transcribe_failed") and str(x.get("url", "")).startswith("http")]
            if bad and all(x.get("status") in ("download_failed", "transcribe_failed", "exhausted") for x in ss.values()):
                add(f"sources-failing-{camp}", "you", f"No usable source video for {camp}",
                    "; ".join(f"{k}: {str(ss[k].get('error', ''))[:80]}" for k in bad[:3]),
                    "give the campaign a non-YouTube source (Twitch/Rumble/archive.org/Drive link) or run fetch_sources on the Mac")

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
        if hb.exists() and mac_expected():
            at = datetime.fromisoformat(json.loads(hb.read_text())["at"])
            import window                      # Mac is only expected on 16:30-04:30 IST (config mac_on_ist)
            age = window.silent_hours(at if at.tzinfo else at.replace(tzinfo=timezone.utc), now)
            if age > 3:
                ist = at.astimezone(timezone(timedelta(hours=5, minutes=30))).strftime("%H:%M")
                add("mac-helper-silent", "you", "Mac offline or asleep",
                    f"Mac was offline or asleep since {ist} IST ({age:.1f} h of the 16:30-04:30 window with no sign of life)",
                    "Open the lid, plug in the charger and check Wi-Fi. Nothing to type: the helper restarts itself within 30 min and this issue closes itself.")
            res = json.loads(hb.read_text()).get("results", {})
            ps = re.sub(r'"youtube[a-z_]*": *(false|"[^"]*")|youtube_fail\w*', "", str(res.get("post_and_submit", "")))   # YouTube is off until the API audit: never a posting failure
            if re.search(r"error|fail|traceback", ps, re.I) and "nothing_due" not in ps:
                add("posting-failing", "you", "Posting is failing", str(res["post_and_submit"])[:200],
                    "Run .venv/bin/python scripts/post_next.py --dry-run and read the error (Meta token? Content Rewards login?)")
            for k, v in res.items():
                if str(v).startswith("error"):
                    add(f"helper-{k}", "auto", f"Mac helper step '{k}' failed", str(v)[:200], "Check ~/Library/Logs/clipping-helper.log")
        ss = st / "session_status.json"           # last real outcome per session; one issue per expiry, closes itself when it flips to ok
        sess = json.loads(ss.read_text()) if ss.exists() else {}
        if sess.get("youtube", {}).get("status") == "expired":
            add("yt-cookies", "you", "YouTube cookies expired (spare account)", f"since {sess['youtube']['since']}: {sess['youtube'].get('why', '')[:120]}",
                "Open Chrome > Profile 2 > youtube.com, log in if asked, play any video for 10 s. The next Mac run (within 30 min, 17:00-04:00 IST) "
                "fetches again and this issue closes itself. Non-YouTube sources keep working meanwhile.")
        cr = st / "cr_status.json"
        if cr.exists() and json.loads(cr.read_text()).get("logged_in") is False:
            add("cr-login", "you", "Content Rewards login expired", "link submission and campaign reading are paused",
                "Mac Terminal: cd ~/pro\\ edit/clipping-autopilot && .venv/bin/python scripts/cr_helper.py --login (email + 6-digit code, not Google). "
                "Closes itself after the next successful run.")
        ex = st / "llm_exhausted.json"
        if ex.exists():
            at = datetime.fromisoformat(json.loads(ex.read_text())["at"].replace("Z", "+00:00"))
            if (now - at).total_seconds() < 6 * 3600:
                add("llm-exhausted", "you", "Every free AI provider is out of quota", json.loads(ex.read_text())["why"][:200],
                    "Wait for the daily quota reset, or add another free key (scripts/owner_setup.zsh)")
        pl = st / "produce_last.json"
        if pl.exists():
            x = json.loads(pl.read_text())
            if x.get("made") == 0 and x.get("qc_failed", 0) >= 3:
                add("qc-rejects-all", "you", "Quality check rejects every clip", f"last run: {x['qc_failed']} rejected, 0 passed ({x['at']})",
                    "Read the 'QC failed' lines in the Cloud produce log; the render or captions probably regressed")
        yp = st / "youtube_problem.txt"
        if yp.exists() and (now - datetime.fromisoformat(yp.read_text().split()[0])).days < 2:      # the date inside: on GitHub every file looks new
            txt = yp.read_text()
            add("youtube-upload", "you" if "LOGIN" in txt else "auto", "YouTube helper upload failed", txt[:200],
                "If it says LOGIN: run .venv/bin/python scripts/youtube_upload.py --login once. Otherwise fix the "
                "selectors in scripts/youtube_upload.py (the posting task uploaded that clip by hand)")
        ep = st / "engage_problem.txt"
        if ep.exists() and "must be granted" in ep.read_text() or (ep.exists() and "permission" in ep.read_text().lower()):
            add("engage-perms", "you", "Comment replies need 2 more permissions",
                "instagram_manage_comments + pages_manage_engagement", "zsh scripts/owner_setup.zsh meta")
        gq = json.loads((st / "growth_queue.json").read_text()) if (st / "growth_queue.json").exists() else []
        if gq and (now - datetime.strptime(max(x["created"] for x in gq)[:13], "%Y%m%d-%H%M").replace(tzinfo=timezone.utc)).days >= 3:
            add("growth-stalled", "you", "No new growth Reel for 3 days", "the cloud workflow growth-reel.yml keeps skipping (LLM quota, fact check or QC)",
                "Open Actions > Growth reel and read the last run's warning; usually free LLM quota, it recovers by itself.")
        for qn in ("post_queue.json", "growth_queue.json"):
            qq = json.loads((st / qn).read_text()) if (st / qn).exists() else []
            bad = [x["id"] for x in qq if x.get("status") == "post_failed"]
            if bad:
                add("post-failed", "you", "A clip could not be posted (2 tries)", ", ".join(bad[:4]),
                    "Open Actions > 'Post clip now' and read the failed run (Instagram/Facebook error). The clip stays queued as post_failed.")
        bad = [x for x in (json.loads((st / "draft_queue.json").read_text()) if (st / "draft_queue.json").exists() else []) if x.get("status") == "needs_fix"]
        if bad:
            add("draft-failed", "you", f"{len(bad)} draft(s) could not be sent to the brand", "; ".join(f"{x['id']}: {x.get('error', '')[:120]}" for x in bad[:4]),
                "Upload them by hand on the campaign's page (Submit clip > A new draft), or set the status back to ready in state/draft_queue.json for another try.")
        for qn in ("post_queue.json", "draft_queue.json"):
            q = json.loads((st / qn).read_text()) if (st / qn).exists() else []
            def created(x):
                t = datetime.fromisoformat(str(x.get("created") or "2026-01-01").replace("Z", "+00:00"))
                return t if t.tzinfo else t.replace(tzinfo=timezone.utc)
            stuck = [x["id"] for x in q if x.get("status", "").removeprefix("mac_") in ("ready", "approved", "pending", "draft_pending")
                     and (now - created(x)).days >= 4]
            if stuck:
                add(f"stuck-{qn}", "auto", f"{len(stuck)} item(s) waiting 4+ days in {qn}", ", ".join(stuck[:5]),
                    "Check the posting task runs (Scheduled > clipping-post-approved) and Content Rewards draft status")

    guard("autopilot", autopilot)
    guard("meta", meta_token)
    guard("gemini", gemini)
    guard("metrics", metrics_problems)
    guard("workflows", workflows)
    guard("cloud_produce", cloud_produce)
    guard("sources_failing", sources_failing)
    def scout_fresh():
        """Campaign scout must never go silent again (Dec 3-10: cr_helper discover failed quietly for 7 days): newest state/campaigns/ranking-<date>.md older than 36 h -> needs-you."""
        if not mac_expected():
            return
        fs = sorted((ROOT / "state" / "campaigns").glob("ranking-*.md"))
        age = (now.timestamp() - fs[-1].stat().st_mtime) / 3600 if fs else 9999
        if os.environ.get("GITHUB_ACTIONS"):          # in CI mtimes are checkout time: use the date in the file name
            d = datetime.strptime(fs[-1].stem.split("ranking-")[1], "%Y-%m-%d").replace(tzinfo=timezone.utc) if fs else None
            age = (now - d).total_seconds() / 3600 if d else 9999
        if age > 36:
            add("scout-stale", "you", "Campaign scout has not produced a ranking for over 36 hours", f"newest ranking is {age:.0f} h old: Mac `cr_helper.py discover` is failing (login expired / selector change?)",
                "Run `.venv/bin/python scripts/cr_helper.py discover` in the Mac window and read the error; log in to Content Rewards if asked")
    def trends_fresh():
        """Instagram trend viewing silently stopped Dec 5-18 (short Mac mode skipped it): its status stamp older than 10 days -> issue."""
        if not mac_expected():
            return
        f = ROOT / "state" / "ig_status.json"
        at = datetime.fromisoformat(json.loads(f.read_text()).get("at", "2000-01-01T00:00+00:00")) if f.exists() else None
        age = (now - at).total_seconds() / 86400 if at else 9999
        if age > 10:
            add("ig-trends-stale", "auto", f"Instagram trend pass has not run for {age:.0f} days", "state/ig_status.json is old: scripts/ig_trends.py is not running on the Mac (mac_helper step ig_trends)",
                "Mac helper must be open in the window; check ~/Library/Logs/clipping-helper.log for ig_trends lines")
    def unsubmitted():
        """Every posted link must be submitted to Content Rewards (owner saw 242 views / 3 submissions vs far more posted). For the program's keeper: a late link cannot be saved, and the daily study tells the owner."""
        sys.path.insert(0, str(ROOT / "scripts"))
        import audit_submissions
        miss = [m for m in audit_submissions.audit() if (now - datetime.fromisoformat(m["posted"])).days < 3]
        if miss:
            add("unsubmitted-links", "auto", f"{len(miss)} post(s) of the last 3 days earn nothing: Content Rewards never got their link",
                "; ".join(f"{m['campaign']}/{m['clip']} {m['platform']} ({m['why']})" for m in miss[:8]),
                "Too late for these: the site takes a link for 30 minutes only. Post with scripts/channels.py, ig_channels.py or post_next.py, they hand it in at once. Where the brand wants drafts first, the draft must cover the page that posts")
    guard("scout", scout_fresh)
    guard("ig_trends", trends_fresh)
    guard("unsubmitted", unsubmitted)
    guard("backlog", posting_backlog)
    if local:
        guard("mac", mac)
        guard("micro", micro)
        guard("loop", lambda: issues.extend(loop_issues()))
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
