"""Top-clipper clip scout per campaign (official YouTube Data API only; IG/TikTok have no official public search, so they are not scraped).
Markers (handle / hashtag / CTA / keyword) come from config/campaign_scout.json. Score = marker strength x views / sqrt(age days + 1); confidence label.
Writes state/campaign_scout/<slug>.json + .md (top 10). Weekly workflow: .github/workflows/campaign-scout.yml. Usage: campaign_scout.py [slug]"""
import json
import math
import os
import sys
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KEY = os.environ.get("YOUTUBE_API_KEY", "")


def api(path: str, **p) -> dict:
    p["key"] = KEY
    with urllib.request.urlopen(f"https://www.googleapis.com/youtube/v3/{path}?" + urllib.parse.urlencode(p), timeout=30) as r:
        return json.load(r)


def strength(text: str, c: dict) -> tuple[int, list]:
    t, hits, s = text.lower(), [], 0
    for h in c["handles"]:
        if h.lower() in t: s += 3; hits.append(h); break
    for h in c["hashtags"]:
        if h.lower() in t: s += 2; hits.append(h); break
    for h in c["cta"]:
        if h.lower() in t: s += 1; hits.append(h); break
    for k in c["keywords"]:
        if k.lower() in t: s += 1; hits.append(k); break
    return s, hits


def scout(slug: str, c: dict) -> list[dict]:
    ids = {}
    for q in c["queries"]:
        for it in api("search", part="snippet", q=q, type="video", videoDuration="short", order="viewCount", maxResults=25).get("items", []):
            ids[it["id"]["videoId"]] = it
    out = []
    vs = list(ids)
    for i in range(0, len(vs), 50):
        for v in api("videos", part="snippet,statistics", id=",".join(vs[i:i + 50])).get("items", []):
            sn, views = v["snippet"], int(v["statistics"].get("viewCount", 0))
            st, hits = strength(sn["title"] + " " + sn.get("description", ""), c)
            if st < 3:                                   # needs the handle or hashtag+something: keywords alone are noise
                continue
            age = max((datetime.now(timezone.utc) - datetime.fromisoformat(sn["publishedAt"].replace("Z", "+00:00"))).days, 0)
            out.append({"id": v["id"], "url": f"https://youtube.com/shorts/{v['id']}", "channel": sn["channelTitle"], "title": sn["title"], "views": views, "age_days": age,
                        "markers": hits, "strength": st, "score": round(st * views / math.sqrt(age + 1), 1),
                        "confidence": "high" if st >= 5 else "medium", "payout_est_usd": round(min(views / 1000 * c["rate_per_1k"], c["cap_usd"]), 2)})
    return sorted(out, key=lambda x: -x["score"])[:10]


if __name__ == "__main__":
    cfg = json.loads((ROOT / "config" / "campaign_scout.json").read_text())
    for slug, c in cfg.items():
        if len(sys.argv) > 1 and sys.argv[1] != slug:
            continue
        top = scout(slug, c)
        d = ROOT / "state" / "campaign_scout"; d.mkdir(parents=True, exist_ok=True)
        (d / f"{slug}.json").write_text(json.dumps({"at": datetime.now(timezone.utc).isoformat(timespec="minutes"), "campaign": c["name"], "top": top, "note": "YouTube only (official API); cap check: payout_est capped at cap_usd"}, indent=1))
        (d / f"{slug}.md").write_text(f"# {c['name']} clip scout (YouTube)\n\n" + "\n".join(f"{i + 1}. {t['channel']} | {t['views']} views / {t['age_days']} d | {t['confidence']} {t['markers']} | ~${t['payout_est_usd']} | {t['url']} | {t['title'][:70]}" for i, t in enumerate(top)) + "\n")
        print(slug, len(top), "clips;", (top[0]["channel"], top[0]["views"]) if top else "none")
