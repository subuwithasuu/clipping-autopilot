#!/usr/bin/env python3
"""Weekly READ-ONLY Instagram trend pass on the Mac (owner approved 2026-12-04). Opens instagram.com/reels in its own Chrome profile
(~/Library/Application Support/ClippingAutopilot/chrome-ig, login optional: without it the pass reads public pages as a guest), watches up to 8 reels slowly, takes 4 screenshots of
each and lets a free vision model turn them into animation ideas (scripts/scout_ideas.py --frames). Never likes, follows, comments or posts.
Runs any time the Mac is on (config trend_jobs_ist, owner 2026-12-18), at most once per 6 days.  .venv/bin/python scripts/ig_trends.py [--login]"""
from __future__ import annotations

import json
import random
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
PROFILE = Path.home() / "Library" / "Application Support" / "ClippingAutopilot" / "chrome-ig"
STAMP, STATUS = ROOT / "work" / "ig_trends.txt", ROOT / "state" / "ig_status.json"
MAX_REELS = 8
GUEST_PAGES = [f"https://www.instagram.com/explore/tags/{t}/" for t in ("podcastclips", "businesspodcast", "entrepreneurmindset")]   # public pages; edit freely


def status(s: str) -> None:
    STATUS.write_text(json.dumps({"status": s, "backoff_until": 0, "at": datetime.now(timezone.utc).isoformat(timespec="minutes")}))


def main() -> int:
    from playwright.sync_api import sync_playwright
    login = "--login" in sys.argv
    try:                                                   # owner limit: stop on any 429 and back off 24 h
        if time.time() < json.loads(STATUS.read_text()).get("backoff_until", 0) and not login:
            return print("backing off after a 429") or 0
    except Exception:  # noqa: BLE001
        pass
    if not login:
        import window
        if not window.inside("trend_jobs_ist"):
            return print("outside trend window") or 0
        if STAMP.exists() and time.time() - STAMP.stat().st_mtime < 6 * 86400:
            return print("done this week") or 0
    PROFILE.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        ctx = p.chromium.launch_persistent_context(str(PROFILE), channel="chrome", ignore_default_args=["--use-mock-keychain", "--password-store=basic"],     # same cookie key as a normal Chrome: see cr_helper._browser
                                                    headless=not login, viewport={"width": 430, "height": 900})
        pg = ctx.pages[0] if ctx.pages else ctx.new_page()
        hit429 = []
        pg.on("response", lambda r: hit429.append(1) if r.status == 429 and "instagram.com" in r.url else None)
        pg.goto("https://www.instagram.com/reels/", wait_until="domcontentloaded")
        if login:
            input("Log in to Instagram in the window, then press Enter here... ")
            status("ok"); ctx.close(); return 0
        pg.wait_for_timeout(6000)
        guest = bool(pg.locator("input[name=username]").count() or "login" in pg.url)
        seen = 0
        if guest:                       # no login (owner does not want to log in again): read public pages only, same limits
            status("guest")
            links: list[str] = []
            for tgt in GUEST_PAGES:
                pg.goto(tgt, wait_until="domcontentloaded"); pg.wait_for_timeout(random.randint(6000, 10000))
                if hit429:
                    break
                links += [h for h in pg.eval_on_selector_all("a[href*='/reel/'], a[href*='/p/']", "e => e.map(x => x.href)") if h not in links]
            if not links:
                ctx.close(); return print("guest mode: login wall, no public reels visible (nothing to do)") or 0
            for url in links[:MAX_REELS]:
                pg.goto(url, wait_until="domcontentloaded"); pg.wait_for_timeout(5000)
                if hit429:
                    break
                d = ROOT / "work" / "ig_frames" / url.rstrip("/").split("/")[-1]
                d.mkdir(parents=True, exist_ok=True)
                for k in range(4):
                    pg.screenshot(path=str(d / f"{k}.jpg"), type="jpeg", quality=70)
                    pg.wait_for_timeout(1200)
                subprocess.run([sys.executable, str(ROOT / "scripts" / "scout_ideas.py"), "--frames", str(d), url], cwd=ROOT)
                seen += 1
                pg.wait_for_timeout(random.randint(8000, 15000))
            if hit429:
                STATUS.write_text(json.dumps({"status": "rate_limited", "backoff_until": time.time() + 86400}))
                ctx.close(); return print("429: stopping, backing off 24 h") or 0
            ctx.close(); STAMP.parent.mkdir(exist_ok=True); STAMP.write_text(str(seen))
            return print(f"ig trends (guest): {seen} public reel(s) analysed") or 0
        status("ok")
        for _ in range(MAX_REELS):
            url = pg.url
            if "/reel/" in url:
                d = ROOT / "work" / "ig_frames" / url.rstrip("/").split("/")[-1]
                d.mkdir(parents=True, exist_ok=True)
                for k in range(4):
                    pg.screenshot(path=str(d / f"{k}.jpg"), type="jpeg", quality=70)
                    pg.wait_for_timeout(1200)
                subprocess.run([sys.executable, str(ROOT / "scripts" / "scout_ideas.py"), "--frames", str(d), url], cwd=ROOT)
                seen += 1
            if hit429:
                STATUS.write_text(json.dumps({"status": "rate_limited", "backoff_until": time.time() + 86400}))
                ctx.close(); return print("429: stopping, backing off 24 h") or 0
            pg.keyboard.press("ArrowDown")                    # next reel, human pace (limit: >= 3 s between actions)
            pg.wait_for_timeout(random.randint(8000, 15000))
        ctx.close()
    STAMP.parent.mkdir(exist_ok=True); STAMP.write_text(str(seen))
    print(f"ig trends: {seen} reel(s) analysed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
