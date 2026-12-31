#!/usr/bin/env python3
"""A brand has not answered for two days: no yes, no no, no change, no money. Then it gets one friendly message about everything of ours that waits (owner's order, 31 Dec 2026).
Again after four more days, three times at most, then the owner gets an alarm. Not when the brand wrote last (then we owe the answer: addons/submission_manager.py), not within two days of our own last message.
The server runs it twice a day (scripts/oracle_4h8_runner.py). Who was written to: state/brand_reminders.json.
  python scripts/brand_reminder.py --dry-run     say what would be written, send nothing"""
from __future__ import annotations

import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
SENT, JOINED = ROOT / "state" / "brand_reminders.json", ROOT / "state" / "campaigns" / "joined.json"
SILENT, AGAIN, MOST = 48, 96, 3          # hours, hours, messages


def when(x: str) -> datetime:
    return datetime.fromisoformat(x.replace("Z", "+00:00"))


def due(drafts: list[dict], posts: list[dict], threads: list[dict], camps: dict, sent: dict, now: datetime, skip=()) -> list[dict]:
    hours = lambda x: (now - when(x)).total_seconds() / 3600
    out = []
    for cid, c in camps.items():
        mine = [[x for x in rows if x["campaignId"] == cid and x["status"] == "pending" and not x.get("isDeleted") and hours(x["createdAt"]) >= SILENT] for rows in (drafts, posts)]
        waits = [x for rows in mine for x in rows]
        if not waits or c.get("open") is False or any(s.lower() in f"{c['name']} {c.get('brand', '')}".lower() for s in skip):
            continue
        t = max((t for t in threads if t["campaign_id"] == cid), key=lambda t: t["at"], default=None)
        if t and (t["theirs"] or hours(t["at"]) < SILENT):
            continue
        last = sent.get(cid)
        if last and all(when(x["createdAt"]) < when(last["at"]) for x in waits) and (hours(last["at"]) < AGAIN or last["n"] >= MOST or last["how"].startswith("not sure")):
            continue
        n, first = [f"{len(rows)} {what}{'s' * (len(rows) > 1)}" for rows, what in zip(mine, ("draft", "posted clip")) if rows], min(when(x["createdAt"]) for x in waits)
        new = not last or any(when(x["createdAt"]) >= when(last["at"]) for x in waits)
        out.append({"id": cid, "campaign_id": cid, "campaign": c["name"], "brand": c.get("brand", ""), "n": 1 if new else last["n"] + 1, "thread": t["id"] if t else "",
                    "text": f"Hi! {' and '.join(n)} from me for {c['name'].split('|')[0].strip()} {'are' if len(waits) > 1 else 'is'} waiting for your review, the first since {first.day} {first:%B}. "
                            + ("If time is short, a look at two or three is enough: tell me what to change and I will make all of them that way. " if len(mine[0]) > 2 else "Is there anything you want me to change? " if mine[0] else "Do you need anything else from me, for example audience statistics? ")
                            + "Thank you!"})
    return out


def main() -> int:
    import cr_helper as C
    from brand_chat import chat, threads
    from playwright.sync_api import sync_playwright
    import yaml
    dry, now = "--dry-run" in sys.argv, datetime.now(timezone.utc)
    book = json.loads(SENT.read_text()) if SENT.exists() else {}
    sent = book.setdefault("brands", {})
    if not dry and book.get("looked") and (now - when(book["looked"])).total_seconds() < 11 * 3600:
        return 0
    paused = (yaml.safe_load((ROOT / "config" / "pipeline.yaml").read_text()) or {}).get("paused") or []
    lock = C.my_turn()                                                  # one browser on the site at a time
    with sync_playwright() as p:
        pg = C.newpage(C.browser(p, headless=bool(os.environ.get("CR_STATE"))))
        if not C.logged_in(pg):
            print("brand reminder: not signed in to Content Rewards"); return 2
        pg.goto(f"{C.BASE}/c/drafts", wait_until="domcontentloaded"); pg.wait_for_timeout(5000)
        drafts, posts = C.drafts_on(pg), {}
        pg.on("response", lambda r: posts.update({x["id"]: x for x in r.json()["data"]}) if "/submission/submissions?" in r.url and r.ok else None)
        pg.goto(f"{C.BASE}/c/submissions", wait_until="domcontentloaded"); pg.wait_for_timeout(6000)
        ts = threads(pg)
        todo = due(drafts, list(posts.values()), ts, json.loads(JOINED.read_text())["campaigns"], sent, now, skip=[x.split("-")[0] for x in paused] + ["ryleeex"])
        print(f"brand reminder: {len(drafts)} drafts, {len(posts)} posts, {len(ts)} conversations, {len(todo)} silent brands")
        for x in todo:
            if dry:
                print(f"  {x['campaign']}: {x['text']}"); continue
            how = chat(pg, x, ts, True)
            sent[x["id"]] = {"campaign": x["campaign"], "at": now.isoformat(timespec="seconds"), "n": x["n"], "how": how}
            SENT.write_text(json.dumps(book, indent=1))
            print(f"  {x['campaign']}: {how}"); pg.wait_for_timeout(4000)
    if not dry:
        book["looked"] = now.isoformat(timespec="seconds"); SENT.write_text(json.dumps(book, indent=1))
    del lock
    return 0


if __name__ == "__main__":
    sys.exit(main())
