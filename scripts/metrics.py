"""Collect views and engagement for every posted clip (official APIs only).

Reads campaigns/*/posted.csv and appends one snapshot row per post to state/metrics.csv:
  checked_at, campaign, clip_id, platform, url, hours_since_post, views, likes, comments, shares, saves, extra

- Instagram: Graph API media insights (needs the Page token to have instagram_manage_insights).
- Facebook: Graph API /{reel-id}/video_insights (needs read_insights / pages_read_engagement).
- YouTube: Data API v3 videos.list statistics (needs YOUTUBE_API_KEY, a free key; no OAuth).
Problems never crash the run. They are written to state/metrics_problems.json, which health.py reads.

  python scripts/metrics.py            # all posts younger than 30 days
  python scripts/metrics.py --dry-run  # print only, write nothing
"""
from __future__ import annotations

import argparse
import csv
import glob
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STATE = ROOT / "state"
METRICS = STATE / "metrics.csv"
PROBLEMS = STATE / "metrics_problems.json"
FIELDS = ["checked_at", "campaign", "clip_id", "platform", "url", "hours_since_post",
          "views", "likes", "comments", "shares", "saves", "extra"]

try:
    from dotenv import load_dotenv
    load_dotenv(ROOT / ".env")
except ImportError:
    pass

V = os.environ.get("META_GRAPH_VERSION", "v25.0")
G = f"https://graph.facebook.com/{V}"
TOKEN = os.environ.get("META_PAGE_TOKEN", "")
IG = os.environ.get("META_IG_USER_ID", "")
YT_KEY = os.environ.get("YOUTUBE_API_KEY", "")


class ApiError(Exception):
    pass


def get(url: str, params: dict) -> dict:
    url += ("&" if "?" in url else "?") + urllib.parse.urlencode(params)
    try:
        with urllib.request.urlopen(urllib.request.Request(url), timeout=60) as r:
            return json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        raise ApiError(f"{e.code}: {e.read().decode(errors='replace')[:300]}") from None
    except urllib.error.URLError as e:
        raise ApiError(str(e)) from None


def num(x) -> int:
    try:
        return int(float(x))
    except (TypeError, ValueError):
        return 0


def insights_to_dict(data: list) -> dict:
    out = {}
    for m in data or []:
        vals = m.get("values") or [{}]
        v = m.get("total_value", {}).get("value", vals[-1].get("value"))
        if isinstance(v, dict):                    # e.g. reactions by type
            v = sum(num(x) for x in v.values())
        out[m.get("name")] = v
    return out


_ig_media_cache: dict | None = None


def ig_media_by_shortcode() -> dict:
    """Map Instagram shortcode -> media id (and basic counts) for our own account."""
    global _ig_media_cache
    if _ig_media_cache is None:
        _ig_media_cache, url = {}, f"{G}/{IG}/media"
        params = {"fields": "id,permalink,like_count,comments_count", "limit": 100, "access_token": TOKEN}
        for _ in range(5):
            r = get(url, params)
            for m in r.get("data", []):
                sc = re.search(r"/(?:reel|p)/([^/?#]+)", m.get("permalink", ""))
                if sc:
                    _ig_media_cache[sc.group(1)] = m
            nxt = r.get("paging", {}).get("next")
            if not nxt:
                break
            url, params = nxt, {}
    return _ig_media_cache


def instagram(url: str) -> dict:
    sc = re.search(r"/(?:reel|p)/([^/?#]+)", url)
    media = ig_media_by_shortcode().get(sc.group(1)) if sc else None
    if not media:
        raise ApiError("post not found on our Instagram account")
    row = {"likes": num(media.get("like_count")), "comments": num(media.get("comments_count"))}
    try:
        ins = insights_to_dict(get(f"{G}/{media['id']}/insights", {
            "metric": "views,reach,likes,comments,shares,saved,ig_reels_avg_watch_time",
            "access_token": TOKEN}).get("data"))
        row.update({"views": num(ins.get("views")), "likes": num(ins.get("likes", row["likes"])),
                    "comments": num(ins.get("comments", row["comments"])), "shares": num(ins.get("shares")),
                    "saves": num(ins.get("saved")),
                    "extra": {"reach": num(ins.get("reach")),
                              "avg_watch_ms": num(ins.get("ig_reels_avg_watch_time"))}})
        try:                                       # share of viewers gone within 3 s: the hook number. Asked for alone, Meta still marks it as in development
            row["extra"]["skip_rate"] = insights_to_dict(get(f"{G}/{media['id']}/insights", {"metric": "reels_skip_rate", "access_token": TOKEN}).get("data")).get("reels_skip_rate")
        except ApiError:
            pass
    except ApiError as e:
        row["extra"] = {"insights_error": str(e)[:200]}
        raise ApiError(f"Instagram insights blocked ({e}); token may lack instagram_manage_insights") from None
    return row


def facebook(url: str) -> dict:
    vid = re.search(r"/(?:reel|videos)/(\d+)", url)
    if not vid:
        raise ApiError("cannot read the reel id from the URL")
    ins = insights_to_dict(get(f"{G}/{vid.group(1)}/video_insights", {"access_token": TOKEN}).get("data"))
    views = ins.get("blue_reels_play_count") or ins.get("fb_reels_total_plays") or ins.get("post_video_views")
    social = ins.get("post_video_social_actions") or {}
    return {"views": num(views),
            "likes": num(ins.get("post_video_likes_by_reaction_type") or (social.get("LIKE") if isinstance(social, dict) else 0)),
            "comments": num(social.get("COMMENT") if isinstance(social, dict) else 0),
            "shares": num(social.get("SHARE") if isinstance(social, dict) else 0),
            "saves": 0,
            "extra": {"reach": num(ins.get("post_impressions_unique")),
                      "avg_watch_ms": num(ins.get("post_video_avg_time_watched"))}}


def youtube(url: str) -> dict:
    if not YT_KEY:
        raise ApiError("YOUTUBE_API_KEY missing")
    vid = re.search(r"(?:shorts/|v=|youtu\.be/)([\w-]{11})", url)
    if not vid:
        raise ApiError("cannot read the video id from the URL")
    items = get("https://www.googleapis.com/youtube/v3/videos",
                {"part": "statistics", "id": vid.group(1), "key": YT_KEY}).get("items", [])
    if not items:
        raise ApiError("video not found (private or deleted?)")
    s = items[0]["statistics"]
    return {"views": num(s.get("viewCount")), "likes": num(s.get("likeCount")),
            "comments": num(s.get("commentCount")), "shares": 0, "saves": 0, "extra": {}}


FETCH = {"instagram": instagram, "facebook": facebook, "youtube": youtube}


def posted_rows() -> list[dict]:
    rows = []
    for f in sorted(glob.glob(str(ROOT / "campaigns" / "*" / "posted.csv"))):
        camp = Path(f).parent.name
        if camp.startswith("_"):
            continue
        for r in csv.DictReader(open(f, encoding="utf-8")):
            if r.get("url"):
                rows.append({**r, "campaign": camp})
    return rows


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--max-age-days", type=float, default=30)
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    now = datetime.now(timezone.utc)
    out, problems = [], []
    for r in posted_rows():
        try:
            t = datetime.fromisoformat(r["posted_at"].replace("Z", "+00:00"))
        except (KeyError, ValueError):
            continue
        hours = (now - t).total_seconds() / 3600
        if hours > a.max_age_days * 24:
            continue
        fn = FETCH.get(r["platform"])
        if not fn:
            continue
        try:
            if r["platform"] != "youtube" and not TOKEN:
                raise ApiError("META_PAGE_TOKEN missing")
            m = fn(r["url"])
        except ApiError as e:
            problems.append({"platform": r["platform"], "clip_id": r["clip_id"], "error": str(e)[:300]})
            print(f"  {r['platform']:9} {r['clip_id']}: {e}", file=sys.stderr)
            continue
        row = {"checked_at": now.strftime("%Y-%m-%dT%H:%MZ"), "campaign": r["campaign"], "clip_id": r["clip_id"],
               "platform": r["platform"], "url": r["url"], "hours_since_post": round(hours, 1),
               "views": m.get("views", 0), "likes": m.get("likes", 0), "comments": m.get("comments", 0),
               "shares": m.get("shares", 0), "saves": m.get("saves", 0),
               "extra": json.dumps(m.get("extra", {}), separators=(",", ":"))}
        out.append(row)
        print(f"  {r['platform']:9} {r['clip_id']}: {row['views']} views, {row['likes']} likes ({hours:.0f} h)")
    accounts = {"checked": now.isoformat(timespec="minutes")}
    try:                                  # our own follower counts: country-paid campaigns need IG >= 100
        if TOKEN and IG:
            ig = get(f"{G}/{IG}", {"fields": "followers_count,media_count", "access_token": TOKEN})
            accounts["instagram"] = {"followers": num(ig.get("followers_count")), "posts": num(ig.get("media_count"))}
        page = os.environ.get("META_PAGE_ID", "")
        if TOKEN and page:
            fb = get(f"{G}/{page}", {"fields": "followers_count,fan_count", "access_token": TOKEN})
            accounts["facebook"] = {"followers": num(fb.get("followers_count") or fb.get("fan_count"))}
    except ApiError as e:
        problems.append({"platform": "accounts", "clip_id": "-", "error": str(e)[:300]})
    if YT_KEY:
        try:
            ch = get("https://www.googleapis.com/youtube/v3/channels",
                     {"part": "statistics", "id": "UCPtFNvqOb65MjT-De6d18dA", "key": YT_KEY}).get("items", [{}])[0]
            accounts["youtube"] = {"followers": num(ch.get("statistics", {}).get("subscriberCount"))}
        except (ApiError, IndexError) as e:
            problems.append({"platform": "accounts", "clip_id": "-", "error": str(e)[:300]})
    print("accounts:", accounts)
    if a.dry_run:
        print(json.dumps(problems, indent=1))
        return 0
    STATE.mkdir(exist_ok=True)
    (STATE / "accounts.json").write_text(json.dumps(accounts, indent=1))
    STATE.mkdir(exist_ok=True)
    new = not METRICS.exists()
    with open(METRICS, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        if new:
            w.writeheader()
        w.writerows(out)
    PROBLEMS.write_text(json.dumps({"checked": now.isoformat(timespec="minutes"), "problems": problems}, indent=1))
    print(f"saved {len(out)} rows, {len(problems)} problems")
    return 0


if __name__ == "__main__":
    sys.exit(main())
