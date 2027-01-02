"""The support chat of Content Rewards: read every conversation, write one message. Used by addons/submission_manager.py (changes and statistics) and scripts/brand_reminder.py (two days of silence)."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SUPPORT = "https://contentrewards.com/c/support"
NUMBERS, ASK = re.compile(r"(?i)analytic|insight|demograph|audience|statistic|\bstats\b|geograph"), re.compile(r"(?i)\b(?:send|share|show|provide|need|attach|upload|submit|verify|check|see|record)|screen ?shot")
NAMES = {"youtube": "YouTube", "instagram": "Instagram", "facebook": "Facebook"}


def threads(page) -> list[dict]:
    """Every conversation with a brand, as the support page loads it for itself. theirs = the brand wrote last."""
    with page.expect_response(lambda r: r.url.split("?")[0].endswith("/platform/support-threads") and r.ok, timeout=40000) as got:
        page.goto(SUPPORT, wait_until="domcontentloaded", timeout=40000)
    rows = got.value.json()["data"]; page.wait_for_timeout(2500)
    out = []
    for t in rows:
        s = t.get("subject") or {}; clip = s.get("clip") or {}
        out.append({"id": t["id"], "campaign_id": t.get("campaignId") or "", "campaign": (s.get("campaignName") or "").strip(), "theirs": t.get("lastMessageRole") == "org", "count": int(t.get("messageCount") or 0), "at": t.get("lastMessageAt") or "",
                    "text": t.get("lastMessagePreview") or "", "ref": (re.findall(r"[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}", clip.get("videoUrl") or "") or [""])[0], "submission": s.get("id") or "" if s.get("type") == "submission" else "", "platform": clip.get("platform") or "", "url": clip.get("postUrl") or ""})
    return out


def chat(page, x: dict, ts: list[dict], really: bool) -> str:
    """Opens the brand's conversation and writes, with files when there are some. really=False: everything but the Send button."""
    t = next((t for t in ts if t["id"] == x.get("thread") or not x.get("thread") and t["campaign"].lower() == x["campaign"].strip().lower()), None)
    if t:
        page.goto(f"{SUPPORT}?case=chat%3A{t['id']}", wait_until="domcontentloaded", timeout=40000); page.wait_for_timeout(5000)
        if t["campaign"].lower() not in page.inner_text("body").lower():
            return "another conversation opened"
    else:                                                            # the first message to this brand: the pen above the list, then its name
        page.get_by_role("button", name="New message").first.click(); page.wait_for_timeout(2500)
        if (find := page.get_by_placeholder("Find agency")).count():      # the list shows only the first names
            find.first.fill(x.get("brand") or "-"); page.wait_for_timeout(2200)
        who = page.locator("[role=dialog], [role=menu]").last.get_by_text(x.get("brand") or "-", exact=True)
        if not who.count():
            return "this brand takes no messages on Content Rewards"
        who.first.click(); page.wait_for_timeout(4000)
    box, send = page.locator('textarea:visible, [contenteditable="true"]:visible').last, page.get_by_role("button", name="Send", exact=True).last
    if not box.count():
        return "no message box"
    if x.get("files"):
        page.locator('input[type="file"]').last.set_input_files(x["files"]); page.wait_for_timeout(3000)
    box.click(); page.keyboard.type(x["text"], delay=15)
    for _ in range(60):                                              # grey while the files are still going up
        if send.is_enabled():
            break
        page.wait_for_timeout(2000)
    else:
        return "the Send button stayed grey"
    if not really:
        page.screenshot(path=str(ROOT / "work" / "stats" / "dry_run.png")); page.goto("about:blank"); return "ready"
    send.click(); page.wait_for_timeout(8000)
    now = threads(page); n = next((n for n in now if t and n["id"] == t["id"]), None) or next((n for n in now if n["id"] not in {o["id"] for o in ts}), None)
    return "sent" if n and not n["theirs"] and n["count"] > (t or {"count": 0})["count"] else "not sure it went out"


def whop(campaign: str) -> str:
    """The brand's support chat on Whop, when our own rules.yaml names it (campaign: stats_chat): there it wants the recordings. Never an address out of a message."""
    import yaml
    for f in (ROOT / "campaigns").glob("*/rules.yaml"):
        c = (yaml.safe_load(f.read_text()) or {}).get("campaign")
        if isinstance(c, dict) and str(c.get("name", "")).strip().lower() == campaign.strip().lower():
            return c.get("stats_chat", "")
    return ""


def tail(url: str) -> str:
    return (re.findall(r"(?:v=|shorts/|youtu\.be/|reels?/|videos/)([\w-]+)", url) or [url])[0]


def wanted(ts: list[dict], posts: list[dict], done: dict) -> list[dict]:
    """Brands that ask for numbers and have no answer yet: in the chat, or in a rejection before any chat exists."""
    asks = [{**t, "key": f"stats:{t['id']}:{t['at']}"} for t in ts if t["theirs"]]
    asks += [{**p, "key": f"stats:{p['id']}", "id": "", "submission": p["id"], "text": p["reason"]} for p in posts if p.get("id") and p["status"] == "rejected" and p["id"] not in {t["submission"] for t in ts}]
    return [x for x in asks if NUMBERS.search(x["text"]) and ASK.search(x["text"]) and done.get(x["key"], {}).get("tries", 0) < 2 and done.get(x["key"], {}).get("how") != "sent"]


def clips(x: dict, posts: list[dict]) -> list[dict]:
    """The clip the brand asks about. When it names other platforms, or no clip: the best post of that campaign on each."""
    mine = sorted((p for p in posts if p["campaign_id"] == x["campaign_id"] and p["url"]), key=lambda p: p["views"])
    named = {n for n in NAMES if n in x["text"].lower()}
    this = next((p for p in mine if x["url"] and tail(p["url"]) == tail(x["url"])), None)
    if x["url"] and (not this or not named - {this["platform"]}):
        return [this] if this else []
    return list({**{p["platform"]: p for p in mine if p["platform"] in (named or NAMES)}, **({this["platform"]: this} if this else {})}.values())
