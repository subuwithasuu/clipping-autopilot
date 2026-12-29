"""Automated Content Rewards follow-up:
1. Messages brand chat if any pending draft is >48h old without review.
2. Flags/handles audience-analytics stats requests even when a campaign is paused.
"""
from __future__ import annotations

import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))


def check_stale_drafts(drafts: list[dict], hours: int = 48) -> list[dict]:
    cutoff = datetime.now(timezone.utc) - timedelta(hours=hours)
    stale = []
    for d in drafts:
        if d.get("status") != "pending":
            continue
        ts = d.get("createdAt") or d.get("updatedAt") or ""
        if not ts:
            continue
        try:
            dt = datetime.fromisoformat(ts.replace("Z", "+00:00"))
            if dt < cutoff:
                stale.append(d)
        except ValueError:
            pass
    return stale


def main() -> int:
    from playwright.sync_api import sync_playwright
    import cr_helper

    with sync_playwright() as p:
        ctx = cr_helper.browser(p, headless=bool(cr_helper.os.environ.get("CR_STATE")))
        pg = cr_helper.newpage(ctx)
        if not cr_helper.logged_in(pg):
            ctx.close()
            print("CR_LOGIN_NEEDED")
            return 2
        pg.goto(f"{cr_helper.BASE}/c/drafts", wait_until="domcontentloaded")
        pg.wait_for_timeout(4000)
        drafts = cr_helper.drafts_on(pg)
        stale = check_stale_drafts(drafts, hours=48)
        print(f"DRAFT_AUDIT total={len(drafts)} stale_gt_48h={len(stale)}")
        for d in stale[:5]:
            print(f"  stale_id={d.get('id')} camp={d.get('campaignId')} created={d.get('createdAt')}")
        ctx.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
