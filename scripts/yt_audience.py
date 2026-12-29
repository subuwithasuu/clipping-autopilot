#!/usr/bin/env python3
"""Mac helper step: read-only copy of YouTube Studio > Audience > Top geographies (28 days) into state/audience.json (history, one row per day).
Uses the owner's logged-in helper Chrome profile (YT_REAL_CHROME). Needed because Content Rewards campaigns (Perplexity) want 40%+ US views.
  python scripts/yt_audience.py"""
import json
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
F = ROOT / "state" / "audience.json"


def read() -> dict:
    os.environ.setdefault("YT_REAL_CHROME", "1")
    sys.path.insert(0, str(ROOT / "scripts"))
    import youtube_upload as yu
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        ctx = yu.browser(p, True)
        pg = next((x for x in ctx.pages if "studio.youtube.com" in x.url), None) or ctx.new_page()
        old = pg.viewport_size
        pg.set_viewport_size({"width": 1400, "height": 1800})
        try:
            yu.studio(pg, "analytics/tab-audience/period-default")
            pg.wait_for_timeout(3000)
            if "accounts.google" in pg.url or "Oops" in pg.title():
                yu.mark(False)
                raise RuntimeError("NOT_LOGGED_IN")
            pg.get_by_text("Audience", exact=True).first.click(timeout=8000)
            pg.wait_for_timeout(8000)
            head = pg.get_by_text("Top geographies").first
            txt = ""
            for n in range(2, 14):                              # climb to the card that holds the rows
                t = head.locator(f"xpath=ancestor::*[{n}]").inner_text(timeout=4000)
                if "%" in t:
                    txt = t; break
            rows = re.findall(r"^(.+)\n(\d+(?:\.\d+)?)%$", txt, re.M)
            if not rows:
                raise RuntimeError("no geography rows: " + txt[:100].replace("\n", " "))
            yu.mark(True)                                       # nothing else renews this file, so one old "logged out" kept asking for a login
            return {c.strip(): float(v) for c, v in rows}
        finally:
            pg.set_viewport_size(old or {"width": 1280, "height": 800})


def main() -> int:
    h = json.loads(F.read_text()) if F.exists() else []
    day = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    if any(x["day"] == day for x in h) and "--force" not in sys.argv:
        print("done today"); return 0
    import youtube_upload as yu
    was_open = yu.chrome_up()
    try:
        geo = read()
    finally:
        if not was_open:
            yu.stop_chrome()
    h = [x for x in h if x["day"] != day] + [{"day": day, "youtube": geo, "us_pct": geo.get("United States", 0.0)}]
    F.write_text(json.dumps(h[-120:], indent=1))
    print(f"US {geo.get('United States', 0.0)}% (target 40%); top: " + ", ".join(f"{k} {v}%" for k, v in list(geo.items())[:3]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
