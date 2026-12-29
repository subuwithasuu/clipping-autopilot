"""Mac helper for the clipping autopilot: runs at login and every hour (launchd, scripts/install_mac_helper.sh).
It only does what needs this Mac (heavy video work, the helper Chrome for YouTube); GitHub does the rest.

Each run (a lock stops overlapping runs; every step is independent, so one failure never blocks the others):
  1. wait for network, git pull
  2. kick: if GitHub's hourly tick hasn't run for 2 h, start it (GitHub's own scheduler skips runs)
  3. produce: keep 4 checked clips ready per active campaign (scripts/produce.py)
  4. growth: keep 2 growth Reels ready (scripts/growth_reel.py), max 1 new per run
  5. youtube login check: if the helper Chrome is logged out, note it (health emails the owner, once a day)
  6. commit + push state, write a heartbeat (state/mac_heartbeat.json) so health.py can tell the helper is alive
Log: ~/Library/Logs/clipping-helper.log
Keeps the Mac awake (caffeinate -i -w <pid>) only for the length of a run; posting + submit run here (post_next.py,
cr_helper.py submit) in the posting windows.

  .venv/bin/python scripts/mac_helper.py            # one run
  .venv/bin/python scripts/mac_helper.py --no-produce
"""
from __future__ import annotations

import argparse
import fcntl
import json
import os
import re
import subprocess
import sys
import time
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
PY = str(ROOT / ".venv" / "bin" / "python")
REPO = "subuwithasuu/clipping-autopilot"
LOCK = Path.home() / "Library" / "Application Support" / "ClippingAutopilot" / "helper.lock"


def log(msg: str) -> None:
    print(f"{datetime.now():%Y-%m-%d %H:%M:%S} {msg}", flush=True)


def sh(args: list[str], timeout: int = 600, check: bool = False, env: dict | None = None) -> subprocess.CompletedProcess:
    return subprocess.run(args, capture_output=True, text=True, timeout=timeout, cwd=ROOT, check=check, env=env)


def network() -> bool:
    """Wait for the network with backoff (30 s -> 5 min) for as long as the Mac window lasts, then carry on with the SAME run.
    Never gives up after a fixed time: a Wi-Fi drop in the evening must not cost the whole night (owner 2026-12-04)."""
    sys.path.insert(0, str(ROOT / "scripts"))
    import window
    delay, warned = 30, False
    while True:
        try:
            urllib.request.urlopen("https://api.github.com", timeout=10)
            if warned:
                log("network is back")
            return True
        except Exception:  # noqa: BLE001
            if not warned:
                log("no network: waiting with backoff until it returns or the window ends"); warned = True
            if not window.inside("mac_on_ist"):
                return False
            time.sleep(delay)
            delay = min(delay * 2, 300)


def log_gap() -> str:
    """Why was there a gap since the last heartbeat? asleep (pmset shows a Sleep after it) vs offline/off. Logged at every run start."""
    try:
        last = datetime.fromisoformat(json.loads((ROOT / "state" / "mac_heartbeat.json").read_text())["at"])
        mins = (datetime.now(timezone.utc) - (last if last.tzinfo else last.replace(tzinfo=timezone.utc))).total_seconds() / 60
    except Exception:  # noqa: BLE001
        return "no previous heartbeat"
    if mins < 45:
        return f"gap {mins:.0f} min (normal)"
    try:
        out = sh(["pmset", "-g", "log"], timeout=60).stdout
    except subprocess.TimeoutExpired:               # slow just after a start: this is only a line for the log, the run goes on
        return f"gap {mins / 60:.1f} h since last heartbeat"
    since = last.astimezone().strftime("%Y-%m-%d %H:%M")
    slept = [ln for ln in out.splitlines() if re.match(r"\d{4}-\d\d-\d\d \d\d:\d\d", ln) and ln[:16] >= since
             and re.search(r"\bSleep\b|Clamshell Sleep", ln)]
    why = f"asleep (pmset: {len(slept)} sleep event(s), first {slept[0][:19]})" if slept else "no sleep event: Mac was off or helper not triggered"
    return f"gap {mins / 60:.1f} h since last heartbeat: {why}"


def beat(res: dict, phase: str) -> None:
    """Heartbeat after every step: a crash or sleep mid-run still shows how far it got."""
    f = ROOT / "state" / "mac_heartbeat.json"
    f.write_text(json.dumps({"at": datetime.now(timezone.utc).isoformat(timespec="minutes"), "phase": phase, "results": res}, indent=1))


def grow_anim() -> str:
    """Once a day on the Mac: grow_animations best-of-3 through OmniRoute (kimi/glm/deepseek answer in seconds; the free cloud tiers were overloaded/429)."""
    stamp = ROOT / "work" / "grow_anim.txt"
    if stamp.exists() and time.time() - stamp.stat().st_mtime < 20 * 3600:
        return "done today"
    stamp.parent.mkdir(exist_ok=True); stamp.write_text("x")
    r = sh([PY, "scripts/grow_animations.py", "--max", "3"], timeout=3600)
    built = [ln for ln in r.stdout.splitlines() if ln.startswith("built ")]
    return f"{len(built)} built: " + "; ".join(b[:60] for b in built) if built else (r.stdout.strip().splitlines() or ["-"])[-1][:150]


def keepalive() -> str:
    """Weekly low-volume visit so the spare YouTube profile's cookies do not go stale (inside the browser window only).
    Opens ONE background tab in Chrome 'Profile 2'; no clicks, no typing, no login automation."""
    stamp = ROOT / "work" / "keepalive.txt"
    if stamp.exists() and time.time() - stamp.stat().st_mtime < 7 * 86400:
        return "done this week"
    ck = os.environ.get("YT_COOKIES_BROWSER", "")
    prof = ck.split(":", 1)[1] if ck.startswith("chrome:") else ""
    if not prof:
        return "no cookie profile configured"
    sh(["open", "-g", "-a", "Google Chrome", "--args", f"--profile-directory={prof}", "https://www.youtube.com/"])
    stamp.parent.mkdir(exist_ok=True); stamp.write_text(prof)
    return f"opened youtube.com in {prof}"


def step(name: str, fn, results: dict) -> None:
    t0 = time.time()
    try:
        results[name] = fn() or "ok"
    except Exception as e:  # noqa: BLE001
        results[name] = f"error: {str(e)[:200]}"
    log(f"{name}: {results[name]} ({time.time() - t0:.0f}s)")
    try:
        beat(results, name)
    except OSError:
        pass


def kick() -> str:
    t = sh(["gh", "run", "list", "-R", REPO, "-w", "tick.yml", "-L", "1", "--json", "createdAt", "-q", ".[0].createdAt"]).stdout.strip()
    age_h = (datetime.now(timezone.utc) - datetime.fromisoformat(t.replace("Z", "+00:00"))).total_seconds() / 3600 if t else 99
    if age_h >= 2:
        sh(["gh", "workflow", "run", "tick.yml", "-R", REPO])
        return f"tick was {age_h:.1f} h old, started it"
    return f"tick fresh ({age_h:.1f} h)"


def fetch_sources(n: int = 3) -> str:
    r = sh([PY, "scripts/fetch_sources.py", "--max", str(n)], timeout=3 * 3600)
    return (r.stdout.strip().splitlines() or ["no output"])[-1]


def produce() -> str:
    # no `taskpolicy -b`: background QoS pinned it to efficiency cores -> 2.9 h per clip (2026-11-29). macOS throttles
    # a hot fanless Mac by itself; transcribe still caps at 3 threads.
    r = sh([PY, "scripts/produce.py"], timeout=8 * 3600)
    lines = r.stdout.strip().splitlines() or ["no output"]
    for ln in lines[:-1]:
        log(f"  produce| {ln}")          # per-stage timings, so speed can be measured from the log
    return lines[-1]


def growth() -> str:
    q = json.loads((ROOT / "state" / "growth_queue.json").read_text()) if (ROOT / "state" / "growth_queue.json").exists() else []
    ready = sum(1 for x in q if x["status"] == "ready")
    if ready >= 2:
        sh([PY, "scripts/growth_upload.py"], timeout=900)
        return f"{ready} growth reels ready"
    r = sh(["taskpolicy", "-b", PY, "scripts/growth_reel.py"], timeout=3600)
    sh([PY, "scripts/growth_upload.py"], timeout=900)       # growth files readable from cloud/ARM (post_next --growth-only is no longer Mac-only)
    return (r.stdout.strip().splitlines() or ["no output"])[-1]


def post_and_submit() -> str:
    """US-evening posting window: post one due clip, then submit its links immediately (no Claude needed)."""
    r = sh([PY, "scripts/post_next.py"], timeout=2400)
    out = (r.stdout.strip().splitlines() or ["{}"])[-1]
    s = sh([PY, "scripts/cr_helper.py", "submit"], timeout=1200)   # also retries earlier failed submissions
    return f"post: {out[:160]} | submit: {(s.stdout.strip().splitlines() or ['-'])[-1][:120]}"


def drafts() -> str:
    r = sh([PY, "scripts/cr_helper.py", "drafts"], timeout=1800)
    return (r.stdout.strip().splitlines() or ["-"])[-1]


def discover_daily() -> str:
    f = ROOT / "work" / "discover.txt"
    if f.exists() and time.time() - f.stat().st_mtime < 20 * 3600:
        return "read today already"
    r = sh([PY, "scripts/cr_helper.py", "discover"], timeout=900)
    out = (r.stdout.strip().splitlines() or ["-"])[-1][:200]
    if r.returncode or out == "-":                  # never fail silently again: surface stderr's last line
        err = (r.stderr.strip().splitlines() or ["(no stderr)"])[-1][:200]
        return f"FAILED rc={r.returncode}: {err} | stdout: {out}"
    return out


def youtube_login() -> str:
    prof = Path.home() / "Library" / "Application Support" / "ClippingAutopilot" / "chrome-youtube"
    status = "never_logged_in" if not prof.exists() else "profile_present"
    (ROOT / "state" / "youtube_helper.json").write_text(json.dumps({"status": status,
                                                                    "checked": datetime.now(timezone.utc).isoformat(timespec="minutes")}))
    return status


def day_summary(day: str) -> str:
    """3 lines for the owner: clips posted today, links submitted, open needs-you issues (all local files + one gh count)."""
    ist = ZoneInfo("Asia/Kolkata")
    pq = json.loads((ROOT / "state" / "post_queue.json").read_text()) if (ROOT / "state" / "post_queue.json").exists() else []
    sq = json.loads((ROOT / "state" / "submit_queue.json").read_text()) if (ROOT / "state" / "submit_queue.json").exists() else []
    posted = [x for x in pq if x.get("posted_at") and datetime.fromisoformat(x["posted_at"].replace("Z", "+00:00")).astimezone(ist).strftime("%Y-%m-%d") == day]
    left = sum(1 for x in sq if x.get("status") == "pending")
    need = sh(["gh", "issue", "list", "-R", REPO, "--label", "needs-you", "--state", "open", "--json", "number", "-q", "length"]).stdout.strip() or "?"
    return f"Clips posted today: {len(posted)}\nLinks waiting to be submitted: {left}\nOpen needs-you issues: {need}"


def mac_done(res: dict, dry: bool = False, test: bool = False) -> str:
    """Short-window mode: ONE mail per IST day. 'Mac done, you can close the lid' + 3-line summary; after 20:30 IST with steps still failing: 'Mac still needed: reason, expected time'.
    The mail is a needs-you issue assigned to the owner (existing free channel). Logs MAC_DONE for launchd/pmset logic."""
    now = datetime.now(ZoneInfo("Asia/Kolkata"))
    day = now.strftime("%Y-%m-%d")
    bad = [k for k, v in res.items() if str(v).startswith("error")]
    if bad:
        if now.hour < 20 or (now.hour == 20 and now.minute < 30):
            return f"not done: {bad}"
        tag, title = f"mac-still-{day}", f"[Clipping] Mac still needed {day}: {', '.join(bad)[:60]}"
        body = f"Mac still needed: {', '.join(bad)} failed this run. Expected: next run in ~30 min, inside the window until 04:30 IST.\n\n{day_summary(day)}\n\nalert-id: {tag}"
    else:
        tag, title = f"mac-done-{day}", f"[Clipping] Mac done {day}: you can close the lid"
        body = f"Mac done, you can close the lid.\n\n{day_summary(day)}\n\nalert-id: {tag}"
        log("MAC_DONE")
    if test:                       # labelled proof run of the real path: own tag, no effect on the daily mail
        tag, title = "mac-done-TEST-" + now.strftime("%H%M%S"), "TEST " + title
        body = "TEST ONLY (proof run of the mail path, nothing was posted). " + body.replace(f"alert-id: mac-done-{day}", f"alert-id: {tag}")
    if dry:
        return title + "\n" + body
    if sh(["gh", "issue", "list", "-R", REPO, "--state", "all", "--label", "needs-you", "--search", f'"alert-id: {tag}" in:body', "--json", "number", "-q", "length"]).stdout.strip() not in ("", "0"):
        return "already told"
    r = sh(["gh", "workflow", "run", "mac-done.yml", "-R", REPO, "-f", f"tag={tag}", "-f", f"title={title}", "-f", f"body={body}"])   # bot-authored issue => GitHub mails the owner
    return "told owner (workflow)" if not r.returncode else f"error: dispatch {r.stderr.strip()[:80]}"


def git_pull():
    """Pull without ever leaving a half-done rebase. Mac and ARM both write state/: pull.sh keeps what each side added."""
    r = sh(["bash", "scripts/pull.sh"])
    if r.returncode:
        sh(["git", "rebase", "--abort"])
    return r


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-produce", action="store_true")
    ap.add_argument("--force", action="store_true", help="run outside the Mac window (manual test)")
    a = ap.parse_args()
    sys.path.insert(0, str(ROOT / "scripts"))
    import window
    if not a.force and not window.inside("mac_on_ist"):   # owner 2026-12-05: the Mac does NOTHING outside mac_on_ist (no jobs, no keep-awake)
        subprocess.run(["pkill", "-f", "caffeinate -i -t"], capture_output=True)   # drop a leftover bridge so the Mac can sleep
        log("outside the Mac window (config mac_on_ist): skipped, nothing started"); return 0
    import signal                                    # a stuck step must not hold the lock for ever (the next tick would only log "previous run still going")
    signal.signal(signal.SIGALRM, lambda *_: os._exit(3))
    signal.alarm(6 * 3600)
    LOCK.parent.mkdir(parents=True, exist_ok=True)
    lock = open(LOCK, "w")
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        log("previous run still going"); return 0
    sys.path.insert(0, str(ROOT / "scripts"))
    import power
    awake = power.keep_awake(os.getpid())   # no idle sleep while this run works (produce/post/submit/...); ends with it
    log(f"caffeinate -i held (pid {awake.pid})" if awake else "caffeinate missing: Mac may sleep mid-run")
    log(f"bridge: {power.bridge_to_next_run()}")   # renew now too, so an early exit (no network, crash) can't let it sleep
    log(f"gap: {log_gap()}")
    if not network():
        log("no network until the window ended"); return 0
    import yaml
    beat({}, "start")
    sw = yaml.safe_load((ROOT / "config" / "autopilot.yaml").read_text())
    res: dict = {}
    step("pull", lambda: git_pull().stderr.strip()[:120] or "ok", res)
    step("kick", kick, res)
    step("blockers", lambda: (sh([PY, "scripts/blockers.py"]).stdout.strip() or "none")[:200], res)   # re-dispatch stuck cloud jobs (no Claude)
    on_ac, res["power"] = power.ok()        # heavy work only on charger or battery > 60%
    import window
    browser_ok = window.inside("browser_jobs_ist")    # account-touching jobs only 17:00-04:00 IST
    short = bool(sw.get("mac_short"))      # owner 2026-12-05: Mac only fetches YouTube sources + does the Content Rewards batch; cloud does the rest
    if sw.get("cloud_production") and sw.get("production"):   # GitHub renders; the Mac only fetches sources (YouTube blocks GitHub IPs)
        if browser_ok:
            step("fetch_sources", lambda: fetch_sources(8 if short else 3), res)
        else:
            res["fetch_sources"] = "outside browser window"
    elif not a.no_produce and sw.get("production") and on_ac:
        step("produce", produce, res)
    if sw.get("growth_build") and on_ac and not short:
        step("growth", growth, res)
    arm = bool(sw.get("cr_on_arm"))                   # Content Rewards browser steps run on the Oracle ARM server (scripts/arm_cr.sh)
    if arm and browser_ok:
        cs = json.loads((ROOT / "state" / "cr_status.json").read_text()) if (ROOT / "state" / "cr_status.json").exists() else {}
        if cs.get("logged_in") is False:                # ARM cookies expired: export fresh ones (cookies only, no network)
            step("export_cr_session", lambda: (sh([PY, "scripts/export_cr_session.py"]).stdout.strip() or "failed")[:120], res)
    if sw.get("posting") and not arm:
        step("post_and_submit", post_and_submit, res)
    if sw.get("youtube_studio_upload") and browser_ok:        # runs right after posting; each YT link is submitted inside backfill (30-min rule); owner-approved (AGENTS.md): dedicated real-Chrome profile ~/.cliphelper-chrome, logged in once by the owner
        def yt_backfill():
            import youtube_upload
            try:
                return (sh([PY, "scripts/youtube_backfill.py"], timeout=3 * 1800, env={**os.environ, "YT_REAL_CHROME": "1"}).stdout.strip().splitlines() or ["-"])[-1][:200]
            finally:
                youtube_upload.stop_chrome()
        step("youtube_backfill", yt_backfill, res)
    if sw.get("posting") and not arm and browser_ok:
        step("drafts", drafts, res)                     # Content Rewards browser job: only 17:00-04:00 IST
    if browser_ok:                                                      # owner's reference reels: download new links with the Mac's own IP (cloud IPs get bot checks), the cloud analyses them
        step("ref_fetch", lambda: (sh([PY, "scripts/ref_intake.py", "fetch"], timeout=900).stdout.strip().splitlines() or ["-"])[-1][:160], res)
    step("ref_analyse", lambda: (sh([PY, "scripts/ref_intake.py", "run"], timeout=2400, env={**os.environ, "REF_INBOX_ONLY": "1", "REF_BATCH": "15"}).stdout.strip().splitlines() or ["-"])[-1][:160], res)   # learning loop: downloaded reels -> notes/recipes (JSON only)
    if sw.get("campaign_scout", True) and browser_ok:
        step("discover", discover_daily, res)
        step("new_campaign_rules", lambda: (sh([PY, "scripts/cr_helper.py", "rules"], timeout=1200).stdout.strip()
                                            .splitlines() or ["-"])[-1], res)
    if window.inside("trend_jobs_ist"):                                 # any time the Mac is on (owner 2026-12-18); runs in short mode too (it was skipped since Dec 5); logged in -> full pass, otherwise guest mode (ig_trends.py decides)
        step("ig_trends", lambda: (sh([PY, "scripts/ig_trends.py"], timeout=900).stdout.strip().splitlines() or ["-"])[-1], res)
    if browser_ok and sw.get("youtube_studio_upload") is not None:     # read-only YouTube audience (US share vs the 40% campaign rule), once a day
        step("yt_audience", lambda: (sh([PY, "scripts/yt_audience.py"], timeout=300, env={**os.environ, "YT_REAL_CHROME": "1"}).stdout.strip().splitlines() or ["-"])[-1][:160], res)
    if browser_ok:
        step("keepalive", keepalive, res)
    if short and browser_ok:
        step("mac_done", lambda: mac_done(res), res)
    step("youtube_login", youtube_login, res)
    step("health", lambda: (sh([PY, "scripts/health.py", "--local"]).stdout.strip().splitlines() or ["-"])[0], res)
    step("daily_report", lambda: (sh([PY, "scripts/daily_report.py"]).stdout.strip() or "not yet"), res)
    step("alerts", lambda: (sh([PY, "scripts/alert_issues.py"]).stdout.strip().splitlines() or ["-"])[-1], res)
    (ROOT / "state" / "mac_heartbeat.json").write_text(json.dumps(
        {"at": datetime.now(timezone.utc).isoformat(timespec="minutes"), "results": res}, indent=1))
    sh(["git", "add", "state/", "campaigns/", "pipeline/custom_beats/"])
    if sh(["git", "diff", "--cached", "--quiet"]).returncode:
        sh(["git", "-c", "user.name=subuwithasuu", "-c", "user.email=subuwithasuu@users.noreply.github.com",
            "commit", "-q", "-m", "mac helper: state"])
        # a rebase cut off mid-way blocked every push from 2026-12-21: drop a stale one (only when still on a branch), undo a failed one
        if (ROOT / ".git" / "rebase-merge").exists() and not sh(["git", "symbolic-ref", "-q", "HEAD"]).returncode:
            sh(["git", "rebase", "--quit"])
        git_pull()
        sh(["git", "push", "-q"])
    if window.inside("mac_on_ist", datetime.now(timezone.utc) + timedelta(minutes=40)):
        log(f"bridge: {power.bridge_to_next_run()}")
    else:
        subprocess.run(["pkill", "-f", " ".join(power.BRIDGE)], capture_output=True)
        log("bridge: not renewed, the next run falls outside the Mac window")
    if awake:
        awake.terminate()
    log("run done")
    return 0


if __name__ == "__main__":
    sys.exit(main())
