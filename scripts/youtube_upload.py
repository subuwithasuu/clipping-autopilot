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
UPLOAD = "videos/upload?d=ud"


PORT = 9226                                           # not 9223: another AI tool opens its own Chrome there, and each of us ended up in the other's
CDP = f"http://127.0.0.1:{PORT}"
CLIP_CHROME = Path.home() / ".cliphelper-chrome"      # dedicated REAL Chrome profile: the owner logs in + passes Google's 'Verify it's you' ONCE by hand


def set_file(page, sel, file):
    """Playwright refuses >50 MB over CDP; same-machine Chrome can take the path through DOM.setFileInputFiles instead."""
    try:
        page.set_input_files(sel, file)
    except Exception as e:  # noqa: BLE001
        if "50Mb" not in str(e):
            raise
        cdp = page.context.new_cdp_session(page)
        root = cdp.send("DOM.getDocument", {"depth": 0})["root"]["nodeId"]
        node = cdp.send("DOM.querySelector", {"nodeId": root, "selector": sel})["nodeId"]
        cdp.send("DOM.setFileInputFiles", {"files": [os.path.abspath(file)], "nodeId": node})


def chrome_up() -> bool:
    import urllib.request
    try:
        urllib.request.urlopen(CDP + "/json/version", timeout=3); return True
    except Exception:  # noqa: BLE001
        return False


def start_chrome() -> None:
    """Open the dedicated profile in real Chrome (no automation flags; only a local debugging port) and wait for the port."""
    import subprocess
    if chrome_up():
        return
    stop_chrome()                                     # left open on another port: a second start would only wake that one
    subprocess.Popen(["open", "-g", "-na", "Google Chrome", "--args", f"--user-data-dir={CLIP_CHROME}", f"--remote-debugging-port={PORT}",
                      "--no-first-run", "--no-default-browser-check", "https://studio.youtube.com"])
    for _ in range(30):
        if chrome_up():
            return
        time.sleep(1)
    raise RuntimeError("Chrome did not open the debugging port")


def stop_chrome() -> None:
    import subprocess
    subprocess.run(["pkill", "-f", f"user-data-dir={CLIP_CHROME}"], capture_output=True)


def studio(page, path: str = "") -> None:
    """Our channel in YouTube Studio. This Chrome is signed in to several Google accounts, and the plain address opens the one used last ("Oops, you don't have permission")."""
    for n in range(4):
        page.goto(f"https://studio.youtube.com/channel/{CHANNEL}/{path}{'&' if '?' in path else '?'}authuser={n}", wait_until="domcontentloaded")
        page.wait_for_timeout(5000)
        if "Oops" not in page.title():
            return


def on_channel(title: str) -> str:
    """The link of the newest Short with this title, read from the channel's public page. '' = none (yet)."""
    import subprocess
    yt = Path(__file__).resolve().parent.parent / ".venv" / "bin" / "yt-dlp"
    r = subprocess.run([str(yt), "--flat-playlist", "-I", "1:10", "--print", "%(id)s %(title)s", f"https://www.youtube.com/channel/{CHANNEL}/shorts"], capture_output=True, text=True, timeout=120)
    plain = lambda s: re.sub(r"\W+", "", s).lower()
    return next((f"https://youtube.com/shorts/{x[:11]}" for x in r.stdout.splitlines() if plain(x[12:]) == plain(title[:100])), "")


def browser(p, headless=False):
    if os.environ.get("YT_REAL_CHROME"):             # Mac: drive the dedicated real Chrome over CDP (no Playwright-launched browser, no imported cookies)
        start_chrome()
        return p.chromium.connect_over_cdp(CDP).contexts[0]
    if os.environ.get("YT_STATE"):                  # Oracle ARM: saved Studio cookies (exported by export_yt_session.py), no Chrome profile
        st = json.loads(Path(os.environ["YT_STATE"]).read_text())
        for c in st["cookies"]:                      # Playwright accepts only -1 or a positive unix second
            e = c.get("expires")
            c["expires"] = int(e) if isinstance(e, (int, float)) and 0 < e < 2e10 else -1
        return p.chromium.launch(headless=True).new_context(storage_state=st, user_agent="Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0.0.0 Safari/537.36", viewport={"width": 1400, "height": 950})
    PROFILE.mkdir(parents=True, exist_ok=True)
    return p.chromium.launch_persistent_context(str(PROFILE), channel="chrome", ignore_default_args=["--use-mock-keychain", "--password-store=basic"],     # same cookie key as a normal Chrome: see cr_helper._browser
                                                headless=headless,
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


DEBUG = Path(__file__).resolve().parent.parent / "data" / "cr_debug"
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
            studio(page)
            if "accounts.google" in page.url or "ServiceLogin" in page.url or "Oops" in page.title():
                mark(False); return "NOT_LOGGED_IN"
            mark(True)
            return f"LOGGED_IN channel={CHANNEL in page.url} url={page.url[:80]} title={page.title()[:60]}"
        finally:
            ctx.close()


def _attach_studio_audio(page, video_id: str, genre_query: str) -> None:
    """Open YouTube Studio Editor for video_id, attach a licensed Audio Library track matching genre_query, and save."""
    page.goto(f"https://studio.youtube.com/video/{video_id}/editor", wait_until="domcontentloaded")
    page.wait_for_timeout(5000)
    # Click Audio '+' button in left/timeline controls
    for sel in [
        "button[aria-label*='Audio' i]",
        "ytcp-icon-button[aria-label*='Audio' i]",
        "[aria-label*='Add audio' i]",
        "ytve-audio-row button",
    ]:
        loc = page.locator(sel).first
        if loc.count():
            loc.click()
            page.wait_for_timeout(2000)
            break
    # Search in the Audio Library panel
    search = page.locator("input[placeholder*='Search' i], #search-input input, ytcp-audio-library input").first
    if search.count():
        search.click()
        search.fill(genre_query)
        page.keyboard.press("Enter")
        page.wait_for_timeout(3500)
        add_btn = page.locator("ytcp-button:has-text('Add'), button:has-text('Add')").first
        if add_btn.count():
            add_btn.click()
            page.wait_for_timeout(2500)
            # Lower the added music mix level so main speech/clip audio stays dominant (~12-15%)
            for mix_sel in [
                "button[aria-label*='Mix' i]",
                "ytcp-icon-button[aria-label*='Mix' i]",
                "[aria-label*='Adjust mix' i]",
                "ytve-audio-track-options button",
            ]:
                mix_btn = page.locator(mix_sel).first
                if mix_btn.count():
                    mix_btn.click()
                    page.wait_for_timeout(1200)
                    slider = page.locator("input[type='range'], tp-yt-paper-slider").first
                    if slider.count():
                        box = slider.bounding_box()
                        if box:
                            page.mouse.click(box["x"] + box["width"] * 0.14, box["y"] + box["height"] / 2)
                            page.wait_for_timeout(800)
                    break
            save_btn = page.locator("#save-button, ytcp-button:has-text('Save'), button:has-text('Save')").first
            if save_btn.count():
                save_btn.click()
                page.wait_for_timeout(2500)
                confirm = page.locator("ytcp-confirmation-dialog #confirm-button, ytcp-button:has-text('Save')").last
                if confirm.count():
                    confirm.click()
                    page.wait_for_timeout(4000)


def _set_public(page, video_id: str) -> None:
    """Switch an Unlisted video to Public in YouTube Studio Details."""
    page.goto(f"https://studio.youtube.com/video/{video_id}/edit", wait_until="domcontentloaded")
    page.wait_for_timeout(4000)
    vis = page.locator("#visibility-row, ytcp-video-metadata-visibility").first
    if vis.count():
        vis.click()
        page.wait_for_timeout(1500)
        pub = page.locator("tp-yt-paper-radio-button[name='PUBLIC']").first
        if pub.count():
            pub.click()
            page.wait_for_timeout(1000)
            done = page.locator("#save-button, ytcp-button:has-text('Done')").first
            if done.count():
                done.click()
                page.wait_for_timeout(1500)
            save = page.locator("#save, ytcp-button:has-text('Save')").first
            if save.count():
                save.click()
                page.wait_for_timeout(3000)


def upload(file: str, title: str, description: str, headless: bool = False, audio_genre: str | None = None) -> str:
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        ctx = browser(p, headless)
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
        page.set_default_timeout(30000)                           # a missing control fails in 30 s with its selector, never hangs
        try:
            return _upload(ctx, page, file, title, description, audio_genre=audio_genre)
        except Exception:
            try:
                DEBUG.mkdir(parents=True, exist_ok=True)
                page.screenshot(path=str(DEBUG / f"youtube_{int(time.time())}.png"))
            except Exception:  # noqa: BLE001
                pass
            raise
        finally:
            ctx.close()


def _upload(ctx, page, file: str, title: str, description: str, audio_genre: str | None = None) -> str:
    if True:
        studio(page, UPLOAD)
        page.wait_for_timeout(4000)
        if "accounts.google" in page.url or "ServiceLogin" in page.url:
            mark(False); raise RuntimeError("LOGIN")
        for _ in range(2):                                        # brand-account chooser can appear (account has 2 channels): pick ours, then reopen the upload page
            if page.get_by_text("Select a channel").count() or CHANNEL not in page.url:
                if page.get_by_text("Select a channel").count():
                    page.get_by_text("Scale Mindset Daily").first.click()
                    page.wait_for_timeout(4000)
                studio(page, UPLOAD)
                page.wait_for_timeout(5000)
        set_file(page, "input[type=file]", file)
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
        vis_name = "UNLISTED" if audio_genre else "PUBLIC"
        page.locator(f"tp-yt-paper-radio-button[name='{vis_name}']").first.click()
        link = ""
        html = ""
        for _ in range(60):                                       # the link appears once the id is assigned
            el = page.locator("a.ytcp-video-info, span.video-url-fadeable a").first
            if el.count():
                link = el.get_attribute("href") or el.inner_text()
                if link:
                    break
            page.wait_for_timeout(2000)
        done = False
        try:                                                      # Studio may reload itself after the click: the video is public, only the click never returns (2026-12-27)
            page.locator("#done-button").first.click()
            page.wait_for_timeout(5000)
            for _ in range(90):                                   # wait for "Video published" / processing
                if page.locator("ytcp-video-share-dialog, #close-button").count():
                    break
                page.wait_for_timeout(2000)
            html = page.content(); done = True
        except Exception as e:
            print(f"after Done: {str(e)[:200]}", file=sys.stderr)
    if not re.search(r"(?:youtu\.be/|shorts/|v=)([\w-]{11})", link or ""):      # the Done click can leave the id only in the share dialog
        link = (re.findall(r"youtube\.com/shorts/([\w-]{11})", html) or [""])[0]
    m = re.search(r"(?:youtu\.be/|shorts/|v=)([\w-]{11})", link or "")
    if m and audio_genre:
        try:
            _attach_studio_audio(page, m.group(1), audio_genre)
            _set_public(page, m.group(1))
        except Exception as e:
            print(f"audio_genre attach failed (leaving unlisted/retriable): {str(e)[:160]}", file=sys.stderr)
    for _ in range(0 if m and done else 6):                                 # it is public by now, so the channel page shows it within a minute or two
        page.wait_for_timeout(20000)
        if link := on_channel(title):
            return link
    if not (m and done):
        raise RuntimeError(f"published but no link found ({link!r})")
    return f"https://youtube.com/shorts/{m.group(1)}"


def main() -> int:
    global CHANNEL, PORT, CDP
    ap = argparse.ArgumentParser()
    ap.add_argument("file", nargs="?"); ap.add_argument("title", nargs="?"); ap.add_argument("description", nargs="?")
    ap.add_argument("--login", action="store_true"); ap.add_argument("--setup", action="store_true", help="open the dedicated real-Chrome profile for the owner's one-time login"); ap.add_argument("--headless", action="store_true")
    ap.add_argument("--check", action="store_true", help="read-only login/channel check, uploads nothing")
    ap.add_argument("--channel", help="override YouTube channel ID (UC...)")
    ap.add_argument("--cdp-port", type=int, help="override Chrome CDP port (e.g. 9331-9348)")
    ap.add_argument("--audio-genre", help="upload Unlisted, attach YouTube Studio Audio Library track matching genre, then publish Public")
    a = ap.parse_args()
    if a.channel:
        CHANNEL = a.channel
    if a.cdp_port:
        PORT = a.cdp_port
        CDP = f"http://127.0.0.1:{PORT}"
        os.environ["YT_REAL_CHROME"] = "1"
    import signal
    signal.signal(signal.SIGALRM, lambda *_: (_ for _ in ()).throw(TimeoutError("youtube_upload hard time limit (25 min)")))
    signal.alarm(1500)
    if a.setup:
        start_chrome(); print("Chrome opened (profile ~/.cliphelper-chrome). Log in to the Google account that owns Scale Mindset Daily, then upload any test video once and pass 'Verify it's you'. Then close the window."); return 0
    if a.check:
        print(check()); return 0
    if a.login:
        return 0 if login() else 1
    print(upload(a.file, a.title, a.description or a.title, a.headless, audio_genre=a.audio_genre))
    return 0


if __name__ == "__main__":
    sys.exit(main())
