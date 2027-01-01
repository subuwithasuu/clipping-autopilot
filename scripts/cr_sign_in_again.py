#!/usr/bin/env python3
"""Content Rewards wants a new sign-in for an Instagram page from time to time ("Sign in again" in its settings). Until then it takes no link of that page, so its posts earn nothing.
This opens the request in the page's own Chrome window on the Mac. The owner types the page's password, everything else goes by itself. The password is never read.
  .venv/bin/python scripts/cr_sign_in_again.py            every page of config/channels.yaml that needs it
  .venv/bin/python scripts/cr_sign_in_again.py --typed    the same, when the password was typed in that window a moment ago and only the last step failed
Windows: config/pipeline.yaml, "instagram <page>"."""
from __future__ import annotations

import re
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import cr_helper as C  # noqa: E402

GRAM, OURS = re.compile(r"https://(www|api)\.instagram\.com/.*"), re.compile(r"https://([\w.-]*\.)?contentrewards\.com/.*")
SPOT = """names => { const e = [...document.querySelectorAll('[role=button],button')].find(x => names.includes(x.textContent.trim().toLowerCase())); if (!e) return null; const r = e.getBoundingClientRect(); return [r.x + r.width / 2, r.y + r.height / 2] }"""


def up(port: int) -> bool:
    try:
        urllib.request.urlopen(f"http://127.0.0.1:{port}/json/version", timeout=1); return True
    except OSError:
        return False


def needs(g) -> dict:
    """{page: its button} for everything the site's settings mark with "Sign in again"."""
    g.goto(f"{C.BASE}/c/settings", wait_until="domcontentloaded"); g.wait_for_timeout(5000)
    t = g.get_by_role("tab", name="Accounts"); (t if t.count() else g.get_by_text("Accounts", exact=True)).first.click(); g.wait_for_timeout(4000)
    return {m[1]: b for b in g.get_by_text(re.compile("^sign in again$", re.I)).all() if (m := re.search(r"@([\w.]+)\s+Instagram", " ".join(b.locator("xpath=ancestor::*[contains(.,'@')][1]").inner_text().split())))}


def renew(p, c, g, page: str, folder: Path, port: int, wait: int = 1500) -> str:
    ask, back = [], []
    catch = lambda r: (ask.append(r.request.url), r.abort()); c.route(GRAM, catch); needs(g)[page].click()
    for _ in range(30):
        g.wait_for_timeout(500)
        if ask:
            break
    c.unroute(GRAM, catch)
    if not ask:
        return "the site did not open Instagram"
    if not up(port):
        subprocess.run(["open", "-na", "Google Chrome", "--args", f"--user-data-dir={folder}", f"--remote-debugging-port={port}", "--no-first-run", "--no-default-browser-check", "about:blank"])
        for _ in range(30):
            time.sleep(.5)
            if up(port):
                break
    w = p.chromium.connect_over_cdp(f"http://127.0.0.1:{port}").contexts[0].new_page(); w.route(OURS, lambda r: (back.append(r.request.url), r.abort())); calm = re.sub("&?force_reauth=[^&]*", "", ask[0]); w.goto(calm if "--typed" in sys.argv else ask[0], wait_until="domcontentloaded", timeout=40000); w.bring_to_front()
    pid = subprocess.run(["pgrep", "-f", f"MacOS/Google Chrome --user-data-dir={folder} "], capture_output=True, text=True).stdout.split()
    if pid:
        subprocess.run(["osascript", "-l", "JavaScript", "-e", f'ObjC.import("AppKit"); const a = $.NSRunningApplication.runningApplicationWithProcessIdentifier({pid[0]}); a.unhide; a.activateWithOptions(3)'], capture_output=True)
    end, last, again = time.time() + wait, 0.0, 0
    while time.time() < end and not back:
        w.wait_for_timeout(1000)
        try:
            if not w.locator("input[type=password]:visible").count() and time.time() - last > 5 and (s := w.evaluate(SPOT, ["continue", "allow", "save info", f"continue as {page}"])):
                w.mouse.click(*s); last = time.time()
            if again < 3 and w.url.startswith("http") and not re.search("/oauth/|/accounts/|/challenge/|contentrewards", w.url):      # after the password Instagram sometimes forgets where it was (2 Jan 2027): ask once more, without the password
                again += 1; w.goto(calm, wait_until="domcontentloaded", timeout=40000)
        except Exception:  # noqa: BLE001 - the page is changing
            pass
    w.close()
    if not back:
        return "nobody typed the password"
    g.goto(back[0], wait_until="domcontentloaded"); g.wait_for_timeout(6000); return "done" if page not in needs(g) else "the site still wants a sign-in"


def main() -> int:
    from playwright.sync_api import sync_playwright
    ours = yaml.safe_load((ROOT / "config" / "channels.yaml").read_text())["instagram"]; windows = yaml.safe_load((ROOT / "config" / "pipeline.yaml").read_text())["windows"]; bad = 0
    lock = C.my_turn()
    with sync_playwright() as p:
        c = C.browser(p, headless=True); g = C.newpage(c); g.set_default_timeout(15000); todo = [n for n in needs(g) if (ours.get(n) or {}).get("campaigns")]; print("need a new sign-in:", ", ".join(todo) or "none", flush=True)
        for n in todo:
            folder, port = windows[f"instagram {n}"][:2]; said = renew(p, c, g, n, Path.home() / "Library" / "Application Support" / "ClippingAutopilot" / folder, port); bad += said != "done"; print(f"@{n}: {said}", flush=True)
        C.look_sign_ins(g)                                                  # the server posts there again as soon as this list is pushed, or after its own look within the hour
    del lock
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
