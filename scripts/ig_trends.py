#!/usr/bin/env python3
"""Weekly READ-ONLY Instagram trend pass on the Mac (owner approved 2026-12-04). Opens instagram.com/reels in its own Chrome profile
(~/Library/Application Support/ClippingAutopilot/chrome-ig, the owner logs in there once), watches up to 8 reels slowly, takes 4 screenshots of
each and lets a free vision model turn them into animation ideas (scripts/scout_ideas.py --frames). Never likes, follows, comments or posts.
Runs only inside the browser window (config browser_jobs_ist), at most once per 6 days.  .venv/bin/python scripts/ig_trends.py [--login]"""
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
        if not window.inside("browser_jobs_ist"):
            return print("outside browser window") or 0
        if STAMP.exists() and time.time() - STAMP.stat().st_mtime < 6 * 86400:
            return print("done this week") or 0
    PROFILE.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        ctx = p.chromium.launch_persistent_context(str(PROFILE), channel="chrome", headless=not login, viewport={"width": 430, "height": 900})
        pg = ctx.pages[0] if ctx.pages else ctx.new_page()
        hit429 = []
        pg.on("response", lambda r: hit429.append(1) if r.status == 429 and "instagram.com" in r.url else None)
        pg.goto("https://www.instagram.com/reels/", wait_until="domcontentloaded")
        if login:
            input("Log in to Instagram in the window, then press Enter here... ")
            status("ok"); ctx.close(); return 0
        pg.wait_for_timeout(6000)
        if pg.locator("input[name=username]").count() or "login" in pg.url:
            status("logged_out"); ctx.close(); return print("not logged in") or 0
        status("ok")
        seen = 0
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
