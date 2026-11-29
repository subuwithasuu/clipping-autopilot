"""Content Rewards helper: the browser steps, done by a plain script (no Claude usage).

Runs in its OWN Chrome profile (~/Library/Application Support/ClippingAutopilot/chrome-cr). The owner logs in
once with --login; no password is stored here. Owner allowed Content Rewards browser automation on 2026-11-28:
act slowly like a person (one page at a time, pauses), never click Join, never change settings.

  python scripts/cr_helper.py --login                 one-time login window (waits up to 30 min)
  python scripts/cr_helper.py submit                  submit every pending link in state/submit_queue.json
  python scripts/cr_helper.py drafts                  upload "ready" drafts + read statuses of pending ones
  python scripts/cr_helper.py discover                save the Discover "All campaigns" text -> campaign_scout
  python scripts/cr_helper.py inspect URL             save page text + screenshot (for fixing selectors)

Every step finds things by visible text/role (like a person reading the page). When something isn't found, it
saves state/cr_debug/<time>_<step>.png + .txt, marks the item "needs_fix", and health.py raises an issue, so the
weekly caretaker (or the owner) can fix the selector. Submissions older than 25 min that still fail are flagged
"urgent" so the owner gets the links by GitHub issue/email in time.
"""
from __future__ import annotations

import argparse
import json
import random
import re
import subprocess
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STATE = ROOT / "state"
PROFILE = Path.home() / "Library" / "Application Support" / "ClippingAutopilot" / "chrome-cr"
DEBUG = STATE / "cr_debug"
SUBMIT_Q = STATE / "submit_queue.json"
BASE = "https://contentrewards.com"


def log(m: str) -> None:
    print(f"{datetime.now():%H:%M:%S} {m}", flush=True)


def human_pause(a=1.5, b=3.5) -> None:
    time.sleep(random.uniform(a, b))


def load(p: Path, d):
    return json.loads(p.read_text()) if p.exists() else d


def browser(p, headless=False):
    PROFILE.mkdir(parents=True, exist_ok=True)
    return p.chromium.launch_persistent_context(str(PROFILE), channel="chrome", headless=headless,
                                                viewport={"width": 1400, "height": 950})


def debug(page, step: str) -> str:
    DEBUG.mkdir(parents=True, exist_ok=True)
    stem = DEBUG / f"{datetime.now():%Y%m%d-%H%M%S}_{step}"
    try:
        page.screenshot(path=str(stem) + ".png", full_page=True)
        Path(str(stem) + ".txt").write_text(page.locator("body").inner_text()[:20000])
    except Exception:  # noqa: BLE001
        pass
    return str(stem)


def logged_in(page) -> bool:
    page.goto(f"{BASE}/c/discover", wait_until="domcontentloaded")
    page.wait_for_timeout(4000)
    return "/login" not in page.url and "sign" not in page.url.lower()


def login() -> int:
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        ctx = browser(p)
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
        page.goto(f"{BASE}/c/discover")
        print("Log in to Content Rewards in this window (same account as always). Waiting up to 30 min.")
        for _ in range(180):
            if "/c/" in page.url and "login" not in page.url:
                time.sleep(3)
                ctx.close()
                print("logged in")
                return 0
            time.sleep(10)
        ctx.close()
    return 1


def submit_one(page, item: dict) -> dict:
    """Submit each live URL of one posted clip. Returns {url: "ok"|"exists"|"error: ..."}."""
    results = {}
    page.goto(f"{BASE}/c/drafts", wait_until="domcontentloaded")
    human_pause(3, 5)
    for plat, url in item["links"].items():
        if item.get("submitted", {}).get(plat) in ("ok", "exists"):
            results[plat] = item["submitted"][plat]
            continue
        try:
            card = None
            needle = (item.get("hook") or item.get("caption") or "")[:40]
            for text in (needle, item.get("campaign_title", ""), item["id"]):
                if text:
                    loc = page.get_by_text(text, exact=False).first
                    if loc.count():
                        card = loc.locator("xpath=ancestor::*[.//button][1]")
                        break
            scope = card if card is not None and card.count() else page
            btn = scope.get_by_role("button", name=re.compile(r"submit (link|post|clip)", re.I)).first
            if not btn.count():
                btn = page.get_by_role("button", name=re.compile(r"submit", re.I)).first
            btn.click()
            human_pause()
            box = page.get_by_role("textbox").filter(has_not_text="search").last
            box.fill(url)
            human_pause(1, 2)
            page.get_by_role("button", name=re.compile(r"^(submit|confirm|add|save)", re.I)).last.click()
            page.wait_for_timeout(4000)
            body = page.locator("body").inner_text().lower()
            if "already" in body and "submitted" in body:
                results[plat] = "exists"
            elif re.search(r"error|invalid|failed|not supported", body[-3000:]):
                results[plat] = "error: " + debug(page, f"submit_{plat}")
            else:
                results[plat] = "ok"
            page.keyboard.press("Escape")
            human_pause()
        except Exception as e:  # noqa: BLE001
            results[plat] = f"error: {str(e)[:120]} {debug(page, f'submit_{plat}')}"
    return results


def cmd_submit(headless: bool) -> int:
    q = load(SUBMIT_Q, [])
    todo = [x for x in q if x.get("status") in ("pending", "retry")]
    if not todo:
        log("nothing to submit"); return 0
    from playwright.sync_api import sync_playwright
    now = datetime.now(timezone.utc)
    with sync_playwright() as p:
        ctx = browser(p, headless)
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
        if not logged_in(page):
            ctx.close()
            for x in todo:
                x["status"], x["error"] = "retry", "LOGIN"
            SUBMIT_Q.write_text(json.dumps(q, indent=1))
            log("LOGIN needed (run --login)"); return 2
        for x in todo:
            res = submit_one(page, x)
            x.setdefault("submitted", {}).update(res)
            bad = {k: v for k, v in x["submitted"].items() if not str(v).startswith(("ok", "exists"))}
            age_min = (now - datetime.fromisoformat(x["posted_at"].replace("Z", "+00:00"))).total_seconds() / 60
            x["status"] = "done" if not bad else ("urgent" if age_min > 25 else "retry")
            log(f"{x['id']}: {x['status']} {res}")
        ctx.close()
    SUBMIT_Q.write_text(json.dumps(q, indent=1))
    return 0


def cmd_discover(headless: bool) -> int:
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        ctx = browser(p, headless)
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
        if not logged_in(page):
            ctx.close(); log("LOGIN needed"); return 2
        page.goto(f"{BASE}/c/discover?section=all", wait_until="domcontentloaded")
        human_pause(4, 6)
        for _ in range(2):
            more = page.get_by_role("button", name=re.compile("load more", re.I))
            if not more.count():
                break
            more.first.click()
            human_pause(4, 7)
        text = page.locator("main").inner_text()
        ctx.close()
    f = ROOT / "work" / "discover.txt"
    f.parent.mkdir(exist_ok=True)
    f.write_text(text)
    py = str(ROOT / ".venv" / "bin" / "python")
    subprocess.run([py, "scripts/campaign_scout.py", "parse", str(f)], cwd=ROOT)
    subprocess.run([py, "scripts/campaign_scout.py", "score"], cwd=ROOT)
    return 0


def cmd_drafts(headless: bool) -> int:
    """Read draft statuses on the Drafts page; approved drafts move to the post queue. Uploading new drafts
    (file upload form) is attempted; on any mismatch the item is flagged needs_fix with a debug snapshot."""
    dq = load(STATE / "draft_queue.json", [])
    pending = [x for x in dq if x["status"] in ("ready", "draft_pending")]
    if not pending:
        log("no drafts to handle"); return 0
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        ctx = browser(p, headless)
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
        if not logged_in(page):
            ctx.close(); log("LOGIN needed"); return 2
        page.goto(f"{BASE}/c/drafts", wait_until="domcontentloaded")
        human_pause(3, 5)
        body = page.locator("main").inner_text()
        pq = load(STATE / "post_queue.json", [])
        for x in pending:
            if x["status"] == "draft_pending":
                seg = body[max(0, body.find(x["hook"][:30]) - 50): body.find(x["hook"][:30]) + 400] \
                    if x["hook"][:30] in body else ""
                low = seg.lower()
                if "approved" in low:
                    x["status"] = "moved"
                    pq.append({**x, "status": "approved"})
                elif "rejected" in low or "changes" in low:
                    x["status"], x["feedback"] = ("rejected" if "rejected" in low else "changes_requested"), seg[:300]
                continue
            try:                                     # status "ready": upload as a new draft
                page.get_by_role("button", name=re.compile(r"(new|submit|upload).*(draft|clip)", re.I)).first.click()
                human_pause()
                page.set_input_files("input[type=file]", x["file"])
                human_pause(3, 6)
                cap = page.get_by_role("textbox").last
                cap.fill(x["caption"])
                page.get_by_role("button", name=re.compile(r"^(submit|upload|save|send)", re.I)).last.click()
                page.wait_for_timeout(8000)
                x["status"], x["draft_submitted_at"] = "draft_pending", datetime.now(timezone.utc).isoformat(timespec="minutes")
            except Exception as e:  # noqa: BLE001
                x["status"], x["error"] = "needs_fix", f"{str(e)[:120]} {debug(page, 'draft_upload')}"
        ctx.close()
    (STATE / "draft_queue.json").write_text(json.dumps(dq, indent=1))
    (STATE / "post_queue.json").write_text(json.dumps(pq, indent=1))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", nargs="?", choices=["submit", "drafts", "discover", "inspect"])
    ap.add_argument("url", nargs="?")
    ap.add_argument("--login", action="store_true")
    ap.add_argument("--headless", action="store_true")
    a = ap.parse_args()
    if a.login:
        return login()
    if a.cmd == "submit":
        return cmd_submit(a.headless)
    if a.cmd == "drafts":
        return cmd_drafts(a.headless)
    if a.cmd == "discover":
        return cmd_discover(a.headless)
    if a.cmd == "inspect":
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            ctx = browser(p, a.headless)
            page = ctx.pages[0] if ctx.pages else ctx.new_page()
            page.goto(a.url or f"{BASE}/c/drafts", wait_until="domcontentloaded")
            page.wait_for_timeout(5000)
            print(debug(page, "inspect"))
            ctx.close()
        return 0
    ap.print_help()
    return 1


if __name__ == "__main__":
    sys.exit(main())
