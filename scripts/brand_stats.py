#!/usr/bin/env python3
"""A brand asks for our numbers in the Content Rewards chat: the server answers within two hours, without the Mac (the owner, 27 Dec 2026: "take the screen shot and send it to them", 1 Jan 2027: "every thing should happen without mac").
One picture and the same in words: our clips of that campaign with views and likes, read from YouTube's official interface in that minute. It says what it is and imitates no Studio page.
Countries and age are shown only in YouTube Studio on the Mac: the brand is told that they follow, the owner gets a mail, and addons/submission_manager.py sends them when the Mac is open.
Who got an answer: state/brand_stats.json (public, so never the brand's words).
  python scripts/brand_stats.py --dry-run     say what would be written, send nothing"""
from __future__ import annotations

import html
import json
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from brand_chat import chat, clips, threads, wanted  # noqa: E402

BOOK, MOST = ROOT / "state" / "brand_stats.json", 12
RECORDED = ROOT / "state" / "brand_recordings.json"      # brand -> page -> the day its audience recording went into the brand's own Whop chat
AUDIENCE = re.compile(r"(?i)analytic|insight|demograph|audience|geograph|countr|\btier|\bt1\b|recording|retention")
video = lambda url: (re.findall(r"(?:v=|shorts/|youtu\.be/)([\w-]{11})", url or "") or [""])[0]  # noqa: E731


def numbers(ids: list[str]) -> dict[str, dict]:
    """Title, day, views and likes of public videos, with the first of our keys that may read."""
    import requests
    import youtube_api_upload as yt
    for key in sorted((ROOT / "secrets" / "yt_tokens").glob("[!0-9]*.json")):       # the old files 933x_* may only upload
        try:
            r = requests.get("https://www.googleapis.com/youtube/v3/videos", {"part": "snippet,statistics", "id": ",".join(ids[:50])}, headers={"Authorization": f"Bearer {yt.creds(False, token_path=key).token}"}, timeout=30)
            if r.ok:
                return {x["id"]: {"title": x["snippet"]["title"], "day": x["snippet"]["publishedAt"][:10], "views": int(x["statistics"].get("viewCount", 0)), "likes": int(x["statistics"].get("likeCount", 0))} for x in r.json()["items"]}
        except (Exception, SystemExit) as e:  # noqa: BLE001 - the next key
            print(f"brand stats: {key.stem}: {type(e).__name__}")
    return {}


def picture(page, name: str, rows: list[dict]) -> str:
    out = ROOT / "work" / "stats" / "brand_stats.png"; out.parent.mkdir(parents=True, exist_ok=True); e = html.escape
    page.set_content(f"""<body style="margin:0;width:1080px;font:26px Arial;background:#fff;color:#111"><div style="padding:36px"><h1 style="font-size:40px;margin:0 0 6px">{e(name)}: our clips</h1><p style="color:#555;margin:0 0 22px">Views and likes from YouTube's official interface, other platforms as Content Rewards counts them. {datetime.now(timezone.utc):%d %B %Y, %H:%M} UTC</p>
<table style="width:100%;border-collapse:collapse">""" + "".join(f"""<tr style="border-top:1px solid #ddd"><td style="padding:10px 0;width:170px">{f'<img src="https://i.ytimg.com/vi/{r["video"]}/mqdefault.jpg" width=150>' if r["video"] else e(r["platform"])}</td><td>{e(r["title"])}<br><span style="color:#777;font-size:21px">{e(r["day"])} · {e(r["url"])}</span></td><td style="text-align:right;white-space:nowrap"><b>{r["views"]:,}</b> views<br><span style="color:#777">{r["likes"]}</span></td></tr>""" for r in rows) + "</table></div></body>")
    page.wait_for_timeout(2500); page.locator("body > div").screenshot(path=str(out)); return str(out)


def answer(page, ts: list[dict], posts: list[dict], camps: dict, really: bool = True) -> list[tuple[str, str, bool]]:
    """-> (campaign, what happened, does the brand want the audience page) for every question answered now."""
    done, out = json.loads(BOOK.read_text()) if BOOK.exists() else {}, []
    for x in wanted(ts, posts, done):
        mine = [p for p in posts if p["campaign_id"] == x["campaign_id"] and p["url"]]; live = numbers([v for p in mine if (v := video(p["url"]))])
        rows = sorted(({"video": v, "platform": p["platform"], "url": p["url"], **(live.get(v) or {"title": p["platform"].title() + " clip", "day": "", "views": p["views"], "likes": ""})} | ({"likes": f"{live[v]['likes']} likes"} if v in live else {}) for p in mine for v in [video(p["url"])]), key=lambda r: -r["views"])
        if not rows:
            how = "none of our clips is in the list"
        else:
            more, top = bool(AUDIENCE.search(x["text"])), rows[:MOST]
            asked = {f"{p['platform']} {p['page']}" for p in clips(x, posts)}; got = json.loads(RECORDED.read_text()).get(x["campaign"], {}) if RECORDED.exists() else {}; there = more and bool(asked) and asked <= set(got)
            text = f"Hi! Here are the numbers of our {len(rows)} clip{'s' * (len(rows) > 1)} for {x['campaign'].split('|')[0].strip()}, {sum(r['views'] for r in rows):,} views in all. " + " ".join(f"{k}. {r['title']}: {r['views']:,} views." for k, r in enumerate(top, 1)) \
                + " The picture shows the links and the time." + (f" The screen recording of the audience page is in your Whop support chat: {', '.join(f'{p} ({datetime.fromisoformat(got[p]):%-d %B})' for p in sorted(asked))}." if there else " The audience page with countries and age is a screen recording, I send it as soon as I am at my computer." if more else "")
            if not really:
                print(f"  {x['campaign']}: {text}"); continue
            how = chat(page, {"thread": x["id"], "campaign": x["campaign"], "brand": camps.get(x["campaign_id"], {}).get("brand", ""), "text": text, "files": [picture(page, x["campaign"], top)]}, ts, True)
        audience = bool(AUDIENCE.search(x["text"]))
        done[x["key"]] = {"campaign": x["campaign"], "thread": x["id"], "asked": x.get("at", ""), "at": datetime.now(timezone.utc).isoformat(timespec="minutes"), "how": how, "audience": audience, "tries": 2 if how.startswith("not sure") else done.get(x["key"], {}).get("tries", 0) + 1}
        BOOK.write_text(json.dumps(done, indent=1, ensure_ascii=False)); out.append((x["campaign"], how, audience and not (rows and there)))
    return out


def main() -> int:
    """3 = the owner has to help: the audience page is wanted, or the answer did not go out."""
    import cr_helper as C
    from playwright.sync_api import sync_playwright
    f, lock = ROOT / "data" / "cr_posts.json", C.my_turn()
    with sync_playwright() as p:
        page = C.newpage(C.browser(p, headless=bool(os.environ.get("CR_STATE"))))
        if not C.logged_in(page):
            print("brand stats: not signed in to Content Rewards"); return 2
        ts = threads(page); said = answer(page, ts, json.loads(f.read_text())["posts"] if f.exists() else [], json.loads((ROOT / "state" / "campaigns" / "joined.json").read_text())["campaigns"], "--dry-run" not in sys.argv)
    del lock
    print(f"brand stats: {len(ts)} conversations, {len(said)} questions answered"); [print(f"  {c}: {how}{', wants the audience page too' * a}") for c, how, a in said]
    return 3 if any(a or how != "sent" for _, how, a in said) else 0


if __name__ == "__main__":
    sys.exit(main())
