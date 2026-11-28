"""Upload a Short to the Scale Mindset Daily channel through YouTube Studio in the helper's OWN Chrome profile.

Why a browser: API uploads stay locked to private until Google's audit. The helper Chrome profile is logged in
once by the owner (no password is ever stored here); if YouTube logs it out, --login opens the window and waits.
Selectors can change; on any failure the item stays queued with the error, health.py reports it, and the Claude
posting task can do that one upload in the owner's normal Chrome instead (fallback), so nothing stalls.

  python scripts/youtube_upload.py FILE.mp4 "Title" "Description"     -> prints the Shorts URL
  python scripts/youtube_upload.py --login                            -> one-time login window
"""
from __future__ import annotations

import argparse
import re
import sys
import time
from pathlib import Path

HOME = Path.home() / "Library" / "Application Support" / "ClippingAutopilot"
PROFILE = HOME / "chrome-youtube"
CHANNEL = "UCPtFNvqOb65MjT-De6d18dA"
UPLOAD = f"https://studio.youtube.com/channel/{CHANNEL}/videos/upload?d=ud"


def browser(p, headless=False):
    PROFILE.mkdir(parents=True, exist_ok=True)
    return p.chromium.launch_persistent_context(str(PROFILE), channel="chrome", headless=headless,
                                                viewport={"width": 1400, "height": 950})


def login() -> bool:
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


def upload(file: str, title: str, description: str, headless: bool = False) -> str:
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        ctx = browser(p, headless)
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
        page.goto(UPLOAD, wait_until="domcontentloaded")
        page.wait_for_timeout(4000)
        if "accounts.google" in page.url or "ServiceLogin" in page.url:
            ctx.close()
            raise RuntimeError("LOGIN")
        page.set_input_files("input[type=file]", file)
        title_box = page.locator("#title-textarea #textbox, ytcp-social-suggestions-textbox#title-textarea #textbox").first
        title_box.wait_for(timeout=120000)
        title_box.click(); page.keyboard.press("Meta+A"); page.keyboard.type(title[:100], delay=8)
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
        ctx.close()
    m = re.search(r"(?:youtu\.be/|shorts/|v=)([\w-]{11})", link or "")
    if not m:
        raise RuntimeError(f"published but no link found ({link!r})")
    return f"https://youtube.com/shorts/{m.group(1)}"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("file", nargs="?"); ap.add_argument("title", nargs="?"); ap.add_argument("description", nargs="?")
    ap.add_argument("--login", action="store_true"); ap.add_argument("--headless", action="store_true")
    a = ap.parse_args()
    if a.login:
        return 0 if login() else 1
    print(upload(a.file, a.title, a.description or a.title, a.headless))
    return 0


if __name__ == "__main__":
    sys.exit(main())
