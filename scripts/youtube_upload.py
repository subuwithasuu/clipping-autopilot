"""Upload a Short to the Scale Mindset Daily channel through YouTube Studio in the helper's OWN Chrome profile.

Why a browser: API uploads stay locked to private until Google's audit. The helper Chrome profile is logged in
once by the owner (no password is ever stored here); if YouTube logs it out, --login opens the window and waits.
Selectors can change; on any failure the item stays queued with the error, health.py reports it, and the Claude
posting task can do that one upload in the owner's normal Chrome instead (fallback), so nothing stalls.

  python scripts/youtube_upload.py FILE.mp4 "Title" "Description"     -> prints the Shorts URL
  --login is DEPRECATED (Google blocks automated browsers): log in in real Chrome, then scripts/export_yt_session.py
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
from pathlib import Path

HOME = Path.home() / "Library" / "Application Support" / "ClippingAutopilot"
PROFILE = HOME / "chrome-youtube"
CHANNEL = "UCPtFNvqOb65MjT-De6d18dA"
UPLOAD = f"https://studio.youtube.com/channel/{CHANNEL}/videos/upload?d=ud"


def browser(p, headless=False):
    if os.environ.get("YT_STATE"):                  # Oracle ARM: saved Studio cookies (exported by export_yt_session.py), no Chrome profile
        st = json.loads(Path(os.environ["YT_STATE"]).read_text())
        for c in st["cookies"]:                      # Playwright accepts only -1 or a positive unix second
            e = c.get("expires")
            c["expires"] = int(e) if isinstance(e, (int, float)) and 0 < e < 2e10 else -1
        return p.chromium.launch(headless=True).new_context(storage_state=st, user_agent="Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0.0.0 Safari/537.36", viewport={"width": 1400, "height": 950})
    PROFILE.mkdir(parents=True, exist_ok=True)
    return p.chromium.launch_persistent_context(str(PROFILE), channel="chrome", headless=headless,
                                                viewport={"width": 1400, "height": 950})


def login() -> bool:
    print("DEPRECATED: Google blocks this window. Log in to studio.youtube.com in real Chrome, then run scripts/export_yt_session.py"); return False


def _old_login() -> bool:
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        ctx = browser(p)
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
        page.goto(f"https://studio.youtube.com/channel/{CHANNEL}")
        print("Log in to the Google account that owns Scale Mindset Daily in this window (waiting up to 30 min).")
        for _ in range(180):
            if "studio.youtube.com/channel" in page.url and "accounts.google" not in page.url:
                time.sleep(3)
                ctx.close()
                return True
            time.sleep(10)
        ctx.close()
    return False


DEBUG = Path(__file__).resolve().parent.parent / "state" / "cr_debug"
STATUS = Path(__file__).resolve().parent.parent / "state" / "yt_status.json"


def mark(ok: bool) -> None:
    """health.py / alert_issues.py read this: logged_in false opens the needs-you issue (cookie expiry is never silent)."""
    STATUS.write_text(json.dumps({"logged_in": ok, "checked": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}))


def check(headless: bool = True) -> str:
    """Read-only: is the helper profile logged in and on the right channel? Uploads nothing."""
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        ctx = browser(p, headless)
        try:
            page = ctx.pages[0] if ctx.pages else ctx.new_page()
            page.set_default_timeout(25000)
            page.goto(f"https://studio.youtube.com/channel/{CHANNEL}", wait_until="domcontentloaded")
            page.wait_for_timeout(6000)
            if "accounts.google" in page.url or "ServiceLogin" in page.url:
                mark(False); return "NOT_LOGGED_IN"
            mark(True)
            return f"LOGGED_IN channel={CHANNEL in page.url} url={page.url[:80]} title={page.title()[:60]}"
        finally:
            ctx.close()


def upload(file: str, title: str, description: str, headless: bool = False) -> str:
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        ctx = browser(p, headless)
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
        page.set_default_timeout(30000)                           # a missing control fails in 30 s with its selector, never hangs
        try:
            return _upload(ctx, page, file, title, description)
        except Exception:
            try:
                DEBUG.mkdir(parents=True, exist_ok=True)
                page.screenshot(path=str(DEBUG / f"youtube_{int(time.time())}.png"))
            except Exception:  # noqa: BLE001
                pass
            raise
        finally:
            ctx.close()


def _upload(ctx, page, file: str, title: str, description: str) -> str:
    if True:
        page.goto(UPLOAD, wait_until="domcontentloaded")
        page.wait_for_timeout(4000)
        if "accounts.google" in page.url or "ServiceLogin" in page.url:
            mark(False); raise RuntimeError("LOGIN")
        for _ in range(2):                                        # brand-account chooser can appear (account has 2 channels): pick ours, then reopen the upload page
            if page.get_by_text("Select a channel").count() or CHANNEL not in page.url:
                if page.get_by_text("Select a channel").count():
                    page.get_by_text("Scale Mindset Daily").first.click()
                    page.wait_for_timeout(4000)
                page.goto(UPLOAD, wait_until="domcontentloaded")
                page.wait_for_timeout(5000)
        page.set_input_files("input[type=file]", file)
        page.wait_for_timeout(8000)
        if page.get_by_text("Verify that it's you").count():       # Google security challenge: never automated; the video stays a draft
            mark(False); raise RuntimeError("LOGIN: Google asks to verify it's you")
        title_box = page.locator("#title-textarea #textbox, ytcp-social-suggestions-textbox#title-textarea #textbox").first
        title_box.wait_for(timeout=120000)
        title_box.click(); page.keyboard.press("ControlOrMeta+A"); page.keyboard.type(title[:100], delay=8)
        desc = page.locator("#description-textarea #textbox").first
        desc.click(); desc.type(description[:4900], delay=2)
        page.locator("tp-yt-paper-radio-button[name='VIDEO_MADE_FOR_KIDS_NOT_MFK']").first.click()
        for _ in range(3):
            page.locator("#next-button").first.click()
            page.wait_for_timeout(1500)
        page.locator("tp-yt-paper-radio-button[name='PUBLIC']").first.click()
        link = ""
        for _ in range(60):                                       # the link appears once the id is assigned
            el = page.locator("a.ytcp-video-info, span.video-url-fadeable a").first
            if el.count():
                link = el.get_attribute("href") or el.inner_text()
                if link:
                    break
            page.wait_for_timeout(2000)
        page.locator("#done-button").first.click()
        page.wait_for_timeout(5000)
        for _ in range(90):                                       # wait for "Video published" / processing
            if page.locator("ytcp-video-share-dialog, #close-button").count():
                break
            page.wait_for_timeout(2000)
    m = re.search(r"(?:youtu\.be/|shorts/|v=)([\w-]{11})", link or "")
    if not m:
        raise RuntimeError(f"published but no link found ({link!r})")
    return f"https://youtube.com/shorts/{m.group(1)}"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("file", nargs="?"); ap.add_argument("title", nargs="?"); ap.add_argument("description", nargs="?")
    ap.add_argument("--login", action="store_true"); ap.add_argument("--headless", action="store_true")
    ap.add_argument("--check", action="store_true", help="read-only login/channel check, uploads nothing")
    a = ap.parse_args()
    import signal
    signal.signal(signal.SIGALRM, lambda *_: (_ for _ in ()).throw(TimeoutError("youtube_upload hard time limit (25 min)")))
    signal.alarm(1500)
    if a.check:
        print(check()); return 0
    if a.login:
        return 0 if login() else 1
    print(upload(a.file, a.title, a.description or a.title, a.headless))
    return 0


if __name__ == "__main__":
    sys.exit(main())
