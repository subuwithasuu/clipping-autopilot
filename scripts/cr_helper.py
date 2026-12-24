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
import os
import random
import re
import subprocess
import sys
import time
import yaml
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STATE = ROOT / "state"
# CR_PROFILE_DIR / CR_CHANNEL let the same helper run on a Linux server (Oracle) with its own logged-in profile; CR_CHANNEL="" = bundled Chromium
PROFILE = Path(os.environ.get("CR_PROFILE_DIR") or Path.home() / "Library" / "Application Support" / "ClippingAutopilot" / "chrome-cr")
DEBUG = STATE / "cr_debug"
SUBMIT_Q = STATE / "submit_queue.json"
BASE = "https://contentrewards.com"


def log(m: str) -> None:
    print(f"{datetime.now():%H:%M:%S} {m}", flush=True)


def human_pause(a=1.5, b=3.5) -> None:
    time.sleep(random.uniform(a, b))


def load(p: Path, d):
    return json.loads(p.read_text()) if p.exists() else d


_CTXS: list = []


def newpage(ctx):
    """First page with short default timeouts: a missing control fails in 25 s (selector in the error) instead of hanging the Mac screen."""
    pg = ctx.pages[0] if ctx.pages else ctx.new_page()
    pg.set_default_timeout(25000); pg.set_default_navigation_timeout(45000)
    return pg


def browser(p, headless=False):
    ctx = _browser(p, headless)
    _CTXS.append(ctx)
    return ctx


def _browser(p, headless=False):
    if os.environ.get("CR_STATE"):                 # Oracle ARM server: saved login cookies (owner-approved 2026-12-05), no persistent Chrome profile
        return p.chromium.launch(headless=True).new_context(storage_state=os.environ["CR_STATE"], viewport={"width": 1400, "height": 950})
    PROFILE.mkdir(parents=True, exist_ok=True)
    ch = os.environ.get("CR_CHANNEL", "chrome")
    return p.chromium.launch_persistent_context(str(PROFILE), **({"channel": ch} if ch else {}), headless=headless or os.environ.get("CR_HEADLESS") == "1",
                                                viewport={"width": 1400, "height": 950})


def debug(page, step: str) -> str:
    DEBUG.mkdir(parents=True, exist_ok=True)
    stem = DEBUG / f"{datetime.now():%Y%m%d-%H%M%S}_{step}"
    try:
        page.screenshot(path=str(stem) + ".png", full_page=True)
        Path(str(stem) + ".txt").write_text(f"URL: {page.url}\n" + page.locator("body").inner_text()[:20000])
    except Exception:  # noqa: BLE001
        pass
    return str(stem)


def logged_in(page) -> bool:
    page.goto(f"{BASE}/c/campaigns", wait_until="domcontentloaded")    # needs login (Discover is public)
    page.wait_for_timeout(5000)
    ok = "/login" not in page.url and "sign" not in page.url.lower()
    (STATE / "cr_status.json").write_text(json.dumps({"logged_in": ok, "checked": datetime.now(timezone.utc)
                                                      .isoformat(timespec="minutes")}))
    return ok


def login() -> int:
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        ctx = browser(p)
        page = newpage(ctx)
        page.goto(f"{BASE}/c/campaigns")
        print("Log in to Content Rewards in this window (same account as always). Waiting up to 30 min.")
        for _ in range(180):
            if "/c/campaigns" in page.url and "login" not in page.url and page.get_by_text("Joined").count():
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
    direct = None                       # campaigns without draft pre-approval: "Submit clip" on the campaign page opens the same link dialog
    try:
        import yaml
        rf = yaml.safe_load((ROOT / "campaigns" / item["campaign"] / "rules.yaml").read_text())
        if not (rf.get("workflow") or {}).get("drafts_need_preapproval") and (rf.get("campaign") or {}).get("url"):
            direct = rf["campaign"]["url"]
    except Exception:  # noqa: BLE001
        pass
    page.goto(direct or f"{BASE}/c/drafts", wait_until="domcontentloaded")
    human_pause(6, 9) if direct else human_pause(3, 5)
    for plat, url in item["links"].items():
        if item.get("submitted", {}).get(plat) in ("ok", "exists"):
            results[plat] = item["submitted"][plat]
            continue
        try:
            # Approved-draft cards each have a "Submit link" button; the hook text is burned into the video, so
            # pick the card by item["draft_index"] (0 = first card) when set, else the first one.
            cards = page.get_by_role("button", name=re.compile(r"^submit clip$" if direct else r"^submit link$", re.I))
            if not cards.count():
                results[plat] = "error: no submit button on " + (direct or "/c/drafts") + " " + debug(page, f"submit_{plat}")
                continue
            cards.nth(0 if direct else min(int(item.get("draft_index", 0)), cards.count() - 1)).click()
            human_pause(2, 3)
            dlg = page.get_by_role("dialog").last
            dlg.get_by_placeholder(re.compile(r"paste a link", re.I)).fill(url)
            human_pause(1, 2)
            dlg.get_by_role("checkbox").first.check()      # per-clip requirements box, part of the normal flow
            final = dlg.get_by_role("button", name=re.compile(r"^submit clip$", re.I))
            final.click()
            page.wait_for_timeout(5000)
            txt = dlg.inner_text().lower() if dlg.count() else ""
            if "already" in txt and "submitted" in txt:
                results[plat] = "exists"
            elif dlg.count() and final.count() and final.is_visible():     # dialog still open = not accepted
                results[plat] = "error: dialog stayed open: " + txt[-200:].replace("\n", " ")
            else:
                results[plat] = "ok"                        # dialog closed = accepted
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
        page = newpage(ctx)
        if not logged_in(page):
            ctx.close()
            for x in todo:
                x["status"], x["error"] = "retry", "LOGIN"
            SUBMIT_Q.write_text(json.dumps(q, indent=1))
            log("LOGIN needed (run --login)"); return 2
        for x in todo:
            if (now - datetime.fromisoformat(x["posted_at"].replace("Z", "+00:00"))).total_seconds() > 28 * 60 \
                    and not x.get("submitted"):
                x["status"] = "expired"      # Content Rewards only takes a link within 30 min of posting; retrying is pointless
                log(f"{x['id']}: expired (>28 min since posting), not submitted")
                continue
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
        page = newpage(ctx)
        if not logged_in(page):
            ctx.close(); log("LOGIN needed"); return 2
        page.goto(f"{BASE}/c/discover?section=all", wait_until="domcontentloaded")
        try:        # cards load slowly (skeletons first); wait for real content, not a fixed pause
            page.wait_for_function("[...document.querySelectorAll('main')].some(m => m.innerText.length > 1500)", timeout=45000)
        except Exception:  # noqa: BLE001
            pass
        for _ in range(2):
            more = page.get_by_role("button", name=re.compile("load more", re.I))
            if not more.count():
                break
            more.first.click()
            human_pause(4, 7)
        text = page.locator("main", has_text="All campaigns").last.inner_text()   # the page now has 2 <main>
        ctx.close()
    if len(text) < 1500:             # skeleton only: never overwrite a good snapshot, fail loudly (was silent for 9 days)
        log(f"discover: page text only {len(text)} chars, campaigns did not load"); return 3
    f = ROOT / "work" / "discover.txt"
    f.parent.mkdir(exist_ok=True)
    f.write_text(text)
    py = str(ROOT / ".venv" / "bin" / "python")
    subprocess.run([py, "scripts/campaign_rank.py", "parse", str(f)], cwd=ROOT)
    subprocess.run([py, "scripts/campaign_rank.py", "score"], cwd=ROOT)
    return 0


CREATE_RE = re.compile(r"(new|create|add|submit|upload|start)\W+(a\W+)?(new\W+)?(draft|clip|video|post)|^(\+|upload|create draft|new draft)", re.I)


def open_draft_form(page, campaign: str) -> None:
    """Find the control that opens the draft upload form: Drafts page first, then the campaign page; text/aria/role fallbacks, one retry.
    On failure the error lists every button/link text seen, so the next fix needs no guessing (the 2026-12-05 selector was never verified live)."""
    rules = yaml.safe_load((ROOT / "campaigns" / campaign / "rules.yaml").read_text())
    seen: list[str] = []
    for attempt in range(2):
        for url in (f"{BASE}/c/drafts", rules["campaign"]["url"]):
            page.goto(url, wait_until="domcontentloaded")
            page.wait_for_load_state("networkidle", timeout=15000) if attempt else None
            page.wait_for_timeout(4000)
            for loc in (page.get_by_role("button", name=CREATE_RE), page.get_by_role("link", name=CREATE_RE),
                        page.get_by_text(CREATE_RE), page.locator("[aria-label*=raft i], [aria-label*=pload i]")):
                if loc.count():
                    try:                                  # a hidden/unclickable match must not stop the other pages/controls from being tried
                        loc.first.click(timeout=8000)
                        human_pause()
                        nd = page.get_by_text(re.compile(r"^a new draft", re.I))      # campaign page: "Submit clip" opens a menu (new draft / approved drafts)
                        if not page.locator("input[type=file]").count() and nd.count():
                            nd.first.click(timeout=8000); human_pause(2, 3)
                        if page.locator("input[type=file]").count():
                            return
                    except Exception:  # noqa: BLE001
                        continue
            seen += [t.strip()[:30] for t in page.locator("button, a[href]").all_inner_texts() if t.strip()]
    raise RuntimeError("no draft-upload control found; controls seen: " + " | ".join(dict.fromkeys(seen))[:600])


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
        page = newpage(ctx)
        if not logged_in(page):
            ctx.close(); log("LOGIN needed"); return 2
        page.goto(f"{BASE}/c/drafts", wait_until="domcontentloaded")
        human_pause(3, 5)
        body = page.locator("main").last.inner_text()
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
                if not (ROOT / x["file"]).exists() and x.get("uploaded"):    # cloud-made clip lives in release `clips`
                    wd = ROOT / "work" / "release"; wd.mkdir(parents=True, exist_ok=True)
                    subprocess.run(["gh", "release", "download", "clips", "--pattern", f"{x['id']}.mp4", "--dir", str(wd), "--clobber"], cwd=ROOT, capture_output=True)
                    x["file"] = str(wd / f"{x['id']}.mp4")
                open_draft_form(page, x["campaign"])
                human_pause()
                page.set_input_files("input[type=file]", x["file"])
                dlg = page.locator("[role=dialog]").last
                dlg.get_by_text(re.compile(r"Ready to submit", re.I)).wait_for(timeout=60000)
                human_pause(1.0, 2.0)
                rf = yaml.safe_load((ROOT / "campaigns" / x["campaign"] / "rules.yaml").read_text()) or {}
                # account rows to tick, per campaign (rules.yaml workflow.draft_accounts); default = Scale Mindset Instagram + Facebook (YouTube row is the 2nd match; stays off until the API audit)
                for acct in (rf.get("workflow") or {}).get("draft_accounts") or ["scalemindsetdaily", "scale-mindset-daily"]:
                    dlg.get_by_text(acct, exact=True).first.click(timeout=8000)
                    human_pause(0.8, 1.5)
                cap = dlg.get_by_placeholder(re.compile(r"caption", re.I)).first
                if not cap.count():
                    cap = dlg.locator("textarea, [role=textbox], [contenteditable=true]").last
                cap.scroll_into_view_if_needed(timeout=8000)
                cap.click(timeout=8000)
                cap.fill(x["caption"])
                human_pause(0.5, 1.0)
                btn = dlg.get_by_role("button", name=re.compile(r"submit draft|^(submit|upload|save|send)", re.I)).last
                btn.scroll_into_view_if_needed(timeout=8000)
                if btn.is_disabled():
                    raise RuntimeError("submit button is still disabled after filling caption")
                btn.click()
                btn.wait_for(state="hidden", timeout=20000)
                human_pause(2.0, 3.0)
                x["status"], x["draft_submitted_at"] = "draft_pending", datetime.now(timezone.utc).isoformat(timespec="minutes")
            except Exception as e:  # noqa: BLE001
                x["status"], x["error"] = "needs_fix", f"{str(e)[:120]} {debug(page, 'draft_upload')}"
        ctx.close()
    (STATE / "draft_queue.json").write_text(json.dumps(dq, indent=1))
    (STATE / "post_queue.json").write_text(json.dumps(pq, indent=1))
    return 0


RULES_SCHEMA = {"type": "OBJECT", "properties": {
    "folder": {"type": "STRING"}, "name": {"type": "STRING"},
    "creator_name": {"type": "STRING"}, "creator_about": {"type": "STRING"},
    "names": {"type": "ARRAY", "items": {"type": "STRING"}},
    "rate_per_1k_usd": {"type": "NUMBER"}, "budget_total_usd": {"type": "NUMBER"}, "budget_left_usd": {"type": "NUMBER"},
    "min_payout_usd": {"type": "NUMBER"}, "max_payout_per_clip_usd": {"type": "NUMBER"},
    "platforms_allowed": {"type": "ARRAY", "items": {"type": "STRING"}},
    "pays_countries": {"type": "ARRAY", "items": {"type": "STRING"}},
    "drafts_need_preapproval": {"type": "BOOLEAN"},
    "video_list": {"type": "ARRAY", "items": {"type": "STRING"}},
    "provided_files": {"type": "ARRAY", "items": {"type": "STRING"}},
    "authorising_text": {"type": "STRING"},
    "min_seconds": {"type": "NUMBER"}, "max_seconds": {"type": "NUMBER"},
    "required_mentions": {"type": "ARRAY", "items": {"type": "STRING"}},
    "required_hashtags": {"type": "ARRAY", "items": {"type": "STRING"}},
    "caption_rules": {"type": "STRING"},
    "banned_styles": {"type": "ARRAY", "items": {"type": "STRING"}},
    "allowed_layouts": {"type": "ARRAY", "items": {"type": "STRING", "enum": [
        "speaker_full", "speaker_card", "graphic_full", "kinetic_text", "pip", "split"]}},
    "face_min_share": {"type": "NUMBER"}, "style_notes": {"type": "STRING"},
    "questions_for_owner": {"type": "ARRAY", "items": {"type": "STRING"}}},
    "required": ["folder", "name", "creator_name", "creator_about", "names", "rate_per_1k_usd", "platforms_allowed",
                 "drafts_need_preapproval", "video_list", "provided_files", "authorising_text", "min_seconds",
                 "max_seconds", "required_mentions", "required_hashtags", "caption_rules", "banned_styles",
                 "allowed_layouts", "face_min_share", "style_notes", "questions_for_owner"]}


def cmd_rules(headless: bool) -> int:
    """Joined campaigns without campaigns/<folder>/rules.yaml: read the campaign page, Gemini writes the rules.
    The owner joining = approval (owner rule 2026-11-28), so production starts on the next Mac-helper run."""
    import yaml
    sys.path.insert(0, str(ROOT / "pipeline"))
    from pick_moments import ask
    from google import genai
    known = set()
    for f in (ROOT / "campaigns").glob("*/rules.yaml"):
        known.add(((yaml.safe_load(f.read_text()) or {}).get("campaign") or {}).get("url", "").rstrip("/").split("/")[-1])
    from playwright.sync_api import sync_playwright
    made = 0
    with sync_playwright() as p:
        ctx = browser(p, headless)
        page = newpage(ctx)
        if not logged_in(page):
            ctx.close(); log("LOGIN needed"); return 2
        page.goto(f"{BASE}/c/campaigns", wait_until="domcontentloaded")
        human_pause(4, 6)
        hrefs = {h.split("?")[0].rstrip("/") for h in page.eval_on_selector_all(
            "a[href*='/c/campaigns/']", "els => els.map(e => e.href)")}
        n_cards = page.get_by_text(re.compile(r"^view campaign$", re.I)).count()
        for i in range(min(n_cards, 12)):            # cards are buttons: open each one like a person would
            page.goto(f"{BASE}/c/campaigns", wait_until="domcontentloaded")
            human_pause(3, 5)
            btns = page.get_by_text(re.compile(r"^view campaign$", re.I))
            if btns.count() <= i:
                break
            btns.nth(i).click()
            page.wait_for_timeout(4000)
            hrefs.add(page.url.split("?")[0].rstrip("/"))
        new = [h for h in hrefs if re.search(r"/c/campaigns/[0-9a-f-]{20,}$", h) and h.split("/")[-1] not in known]
        client = genai.Client(api_key=__import__("os").environ["GEMINI_API_KEY"])
        for url in new[:3]:
            page.goto(url, wait_until="domcontentloaded")
            human_pause(4, 6)
            if "Joined" not in page.locator("main").last.inner_text():
                continue
            for b in page.get_by_text(re.compile(r"^show more$", re.I)).all()[:3]:
                try:
                    b.click(); human_pause(1, 2)
                except Exception:  # noqa: BLE001
                    pass
            text = page.locator("main", has_text="All campaigns").last.inner_text()   # the page now has 2 <main>[:15000]
            links = [h for h in page.eval_on_selector_all("a[href]", "els => els.map(e => e.href)")
                     if re.search(r"youtu|twitch\.tv|rumble\.com|archive\.org|drive\.google|dropbox|docs\.google", h)]
            docs_text = ""                       # briefs in public Google Docs often hold the rules + source videos
            for h in links:
                m = re.search(r"docs\.google\.com/document/d/([\w-]+)", h)
                if m:
                    try:
                        import urllib.request
                        with urllib.request.urlopen(f"https://docs.google.com/document/d/{m.group(1)}/export?format=txt",
                                                    timeout=30) as resp:
                            docs_text += "\n--- BRIEF DOC ---\n" + resp.read().decode("utf-8", "replace")[:12000]
                    except Exception as e:  # noqa: BLE001
                        log(f"brief doc not readable: {e}")
            r = ask(client, f"""This is the page of a Content Rewards clipping campaign the owner just joined. Fill the
fields for our clipping pipeline (we clip their long-form videos into short vertical clips for Instagram Reels,
Facebook Reels and YouTube Shorts; TikTok is impossible for us). Use ONLY what the page says; quote the exact text
that allows clipping in authorising_text; put anything unclear in questions_for_owner. folder = short lowercase
slug (e.g. jason-wojo). allowed_layouts: drop split unless required; drop graphic_full/kinetic_text if the brief
demands the person/product on screen all the time; face_min_share 0.55 default, higher if they want the
person/product visible. video_list = source video links the page gives (only those).
Source videos are often listed in the brief doc: put every YouTube link there in video_list (not docs, not
frame.io/drive folders; list those in provided_files instead).
PAGE TEXT: {text}
LINKS ON PAGE: {links[:60]}
{docs_text}""", RULES_SCHEMA)
            folder = re.sub(r"[^a-z0-9-]+", "-", r["folder"].lower()).strip("-")[:40] or "campaign"
            d = ROOT / "campaigns" / folder
            if (d / "rules.yaml").exists():
                folder += "-2"; d = ROOT / "campaigns" / folder
            d.mkdir(parents=True, exist_ok=True)
            rules = {
                "campaign": {"name": r["name"], "url": url, "joined_on": datetime.now().strftime("%Y-%m-%d"),
                             "approved_by_owner": True, "created_by": "cr_helper rules (Gemini) - check once"},
                "creator": {"name": r["creator_name"], "about": r["creator_about"], "names": r["names"]},
                "format": {"allowed_layouts": r["allowed_layouts"], "face_min_share": r["face_min_share"],
                           "notes": r["style_notes"]},
                "payout": {"rate_per_1k_views_usd": r["rate_per_1k_usd"], "budget_total_usd": r.get("budget_total_usd"),
                           "budget_left_usd": r.get("budget_left_usd"), "min_payout_usd": r.get("min_payout_usd"),
                           "max_payout_per_clip_usd": r.get("max_payout_per_clip_usd"),
                           "pays_countries": r.get("pays_countries", [])},
                "sources": {"video_list": r["video_list"], "provided_files": r["provided_files"],
                            "authorising_text": r["authorising_text"]},
                "platforms_allowed": r["platforms_allowed"],
                "workflow": {"drafts_need_preapproval": r["drafts_need_preapproval"], "submit_link_after_posting": True},
                "audience": {"target": "US / tier-1 viewers"},
                "clip": {"min_seconds": r["min_seconds"] or 15, "max_seconds": r["max_seconds"] or 90,
                         "required_mentions": r["required_mentions"], "required_hashtags": r["required_hashtags"],
                         "caption_style": r["caption_rules"], "banned_styles": r["banned_styles"],
                         "hook_styles_allowed": ["cold_open", "bold_line", "open_loop"]},
                "questions_for_owner": r["questions_for_owner"]}
            (d / "rules.yaml").write_text(yaml.safe_dump(rules, sort_keys=False, allow_unicode=True, width=110))
            (d / "posted.csv").write_text((ROOT / "campaigns" / "_template" / "posted.csv").read_text())
            if not r["video_list"] and not r["provided_files"]:
                rules["status"] = "paused"
                (d / "rules.yaml").write_text(yaml.safe_dump(rules, sort_keys=False, allow_unicode=True, width=110))
            log(f"rules written: campaigns/{folder}/rules.yaml ({len(r['video_list'])} source videos)")
            made += 1
        ctx.close()
    log(f"{made} new campaign(s) set up")
    return 0


def main() -> int:
    import signal
    signal.signal(signal.SIGALRM, lambda *_: (_ for _ in ()).throw(TimeoutError("cr_helper hard time limit (30 min)")))
    signal.alarm(1800)                            # whatever hangs, this process ends in 30 min and the finally below closes the browser
    try:
        return _main()
    finally:
        for c in _CTXS:
            try:
                c.close()
            except Exception:  # noqa: BLE001
                pass


def cmd_formats(headless: bool) -> int:
    """Read-only: 'Formats to follow' text of each joined campaign page -> state/format_to_follow/<slug>.md (text + counts only, no media saved). 17:00-04:00 IST only."""
    import yaml
    from playwright.sync_api import sync_playwright
    out = ROOT / "state" / "format_to_follow"
    out.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        ctx = browser(p, headless)
        page = newpage(ctx)
        if not logged_in(page):
            ctx.close(); log("LOGIN needed"); return 2
        for f in sorted((ROOT / "campaigns").glob("*/rules.yaml")):
            url = ((yaml.safe_load(f.read_text()) or {}).get("campaign") or {}).get("url", "")
            if not url:
                continue
            page.goto(url, wait_until="domcontentloaded")
            human_pause(5, 8)
            text = page.locator("main").last.inner_text()
            i = text.lower().find("formats to follow")
            block = text[i:i + 2500] if i >= 0 else "(no 'Formats to follow' section found)"
            extra = ""
            btn = page.get_by_text(re.compile(r"watch all", re.I))
            if i >= 0 and btn.count():
                try:
                    btn.first.click(); human_pause(3, 5)
                    vids = page.eval_on_selector_all("video", "els => els.map(e => [Math.round(e.duration || 0), e.videoWidth, e.videoHeight])")
                    extra = f"\n\nvideos in viewer: {len(vids)} (duration s, w, h): {vids[:12]}\nviewer text: {page.locator('body').inner_text()[:1200]}"
                except Exception as e:  # noqa: BLE001
                    extra = f"\n\nviewer not opened: {str(e)[:100]}"
            (out / f"{f.parent.name}.md").write_text(f"# Formats to follow: {f.parent.name}\n\n{block}{extra}\n")
            log(f"formats read: {f.parent.name}")
            human_pause(6, 10)
        ctx.close()
    return 0


def _main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", nargs="?", choices=["submit", "drafts", "discover", "inspect", "rules", "formats"])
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
    if a.cmd == "formats":
        return cmd_formats(a.headless)
    if a.cmd == "rules":
        try:
            from dotenv import load_dotenv
            load_dotenv(ROOT / ".env")
        except ImportError:
            pass
        return cmd_rules(a.headless)
    if a.cmd == "inspect":
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            ctx = browser(p, a.headless)
            page = newpage(ctx)
            page.goto(a.url or f"{BASE}/c/drafts", wait_until="domcontentloaded")
            page.wait_for_timeout(5000)
            print(debug(page, "inspect"))
            ctx.close()
        return 0
    ap.print_help()
    return 1


if __name__ == "__main__":
    sys.exit(main())
