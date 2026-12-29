"""Viral format finder (official YouTube Data API only): for each campaign (config/campaign_scout.json) and growth niche query, take the top Shorts by views/age,
cluster them by hook type + length bucket + title traits, rank clusters by median views/day -> state/formats/<slug>.md. IG/TikTok: no official public search, not scraped.
Weekly via .github/workflows/campaign-scout.yml. Usage: format_finder.py"""
import json
import math
import re
import statistics as st
import sys
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import campaign_scout as cs  # noqa: E402

ROOT = cs.ROOT
GROWTH = {"growth-business-mindset": ["business story shorts", "money mindset shorts", "startup lesson shorts", "founder story pricing"],
          # one entry per joined campaign, named like its folder: core/research.py reads them for moment length and headline patterns
          "boxabl": ["tiny house tour shorts", "prefab house factory shorts", "foldable house shorts"],
          "inkitt-candyjar": ["microdrama romance shorts", "vertical drama scene shorts"],
          "gorka-studio-stylit-ai": ["mom text prank shorts", "nothing to wear outfit shorts", "closet makeover shorts"],
          "studio-organic": ["how everyday things work shorts", "animated science explained shorts"]}


def secs(iso: str) -> int:
    m = re.match(r"PT(?:(\d+)M)?(?:(\d+)S)?", iso or "")
    return int(m.group(1) or 0) * 60 + int(m.group(2) or 0) if m else 0


def hook_type(t: str) -> str:
    t = t.lower()
    if "?" in t: return "question"
    if re.search(r"\d", t): return "number/stat"
    if re.search(r"\b(never|stop|don'?t|worst|mistake|secret|nobody)\b", t): return "contrarian/warning"
    if re.search(r"\b(how|why)\b", t): return "how/why"
    if re.search(r"\b(tried|stole|stealing|fired|lost|won|built|made)\b", t): return "story/event"
    return "statement"


def collect(queries: list[str]) -> list[dict]:
    ids = {}
    for q in queries:
        for it in cs.api("search", part="snippet", q=q, type="video", videoDuration="short", order="viewCount", maxResults=25).get("items", []):
            ids[it["id"]["videoId"]] = 1
    out, vs = [], list(ids)
    for i in range(0, len(vs), 50):
        for v in cs.api("videos", part="snippet,statistics,contentDetails", id=",".join(vs[i:i + 50])).get("items", []):
            sn = v["snippet"]; age = max((datetime.now(timezone.utc) - datetime.fromisoformat(sn["publishedAt"].replace("Z", "+00:00"))).days, 1)
            d = secs(v["contentDetails"]["duration"]); views = int(v["statistics"].get("viewCount", 0))
            if d > 75: continue
            out.append({"url": f"https://youtube.com/shorts/{v['id']}", "title": sn["title"], "channel": sn["channelTitle"], "views": views, "vpd": views / age, "secs": d,
                        "hook": hook_type(sn["title"]), "len": "<20s" if d < 20 else "20-40s" if d < 40 else "40-75s", "emoji": bool(re.search(r"[\U0001F300-\U0001FAFF]", sn["title"])),
                        "tags": len(re.findall(r"#\w+", sn["title"] + sn.get("description", "")))})
    return out


def report(slug: str, name: str, rows: list[dict]) -> None:
    cl = defaultdict(list)
    for r in rows:
        cl[(r["hook"], r["len"], "emoji" if r["emoji"] else "no-emoji")].append(r)
    ranked = sorted(((st.median(x["vpd"] for x in v), k, v) for k, v in cl.items() if len(v) >= 2), reverse=True)[:6]
    d = ROOT / "state" / "formats"; d.mkdir(parents=True, exist_ok=True)
    lines = [f"# Viral formats: {name} (YouTube Shorts, {len(rows)} clips, {datetime.now(timezone.utc):%Y-%m-%d})", "", "Rank = median views/day of the cluster (hook type, length, emoji).", ""]
    for i, (m, k, v) in enumerate(ranked, 1):
        top = sorted(v, key=lambda x: -x["views"])[:3]
        lines.append(f"{i}. {k[0]} | {k[1]} | {k[2]} | n={len(v)} | median {int(m)} views/day")
        lines += [f"   - {t['views']} views, {t['secs']}s: {t['title'][:70]} {t['url']}" for t in top]
    (d / f"{slug}.md").write_text("\n".join(lines) + "\n")
    print(slug, len(rows), "clips,", len(ranked), "formats")


if __name__ == "__main__":
    cfg = json.loads((ROOT / "config" / "campaign_scout.json").read_text())
    for slug, c in cfg.items():
        report(slug, c["name"], collect(c["queries"]))
    for slug, q in GROWTH.items():
        report(slug, slug, collect(q))
