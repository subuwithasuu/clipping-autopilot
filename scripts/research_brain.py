"""Research brain: turns weeks of trend data into conclusions the whole system uses.

Runs weekly on GitHub after the trend scout (research.yml), also fine to run by hand.
1. Topics: what people are watching/searching NOW, from official/public sources only:
   - Google Trends daily trending searches RSS (US, public feed)
   - YouTube "most popular" charts for US in Gaming, Entertainment, Education, Science & Tech, People, Howto
     (YouTube Data API, needs YOUTUBE_API_KEY)
   Momentum = how often a topic appears this week vs the weeks before (state/topics_history.json).
2. Conclusions: Gemini reads every state/trends/*.json (formats watched, hit-vs-flop contrasts), the web notes
   (state/trends/web-*.md), our own clip results (state/clip_scores.csv, state/postmortems.json) and the topic
   momentum, and writes:
     state/insights.md   durable conclusions with evidence counts + confidence (read by planner/critic/picker)
     state/topics.json   rising topics/games/memes with momentum (campaign scout gives a bonus to campaigns on them)
   The longer it runs, the more evidence each conclusion has; weak conclusions are marked as hypotheses.

  python scripts/research_brain.py
"""
from __future__ import annotations

import csv
import json
import os
import re
import sys
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STATE = ROOT / "state"
sys.path.insert(0, str(ROOT / "pipeline"))
CATS = {"20": "gaming", "24": "entertainment", "27": "education", "28": "science_tech", "22": "people",
        "26": "howto"}

try:
    from dotenv import load_dotenv
    load_dotenv(ROOT / ".env")
except ImportError:
    pass


def fetch(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "clipping-research/1.0"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


def google_trends() -> list[dict]:
    try:
        root = ET.fromstring(fetch("https://trends.google.com/trending/rss?geo=US"))
    except Exception as e:  # noqa: BLE001
        print(f"google trends: {e}", file=sys.stderr)
        return []
    ns = {"ht": "https://trends.google.com/trending/rss"}
    out = []
    for it in root.iter("item"):
        t = it.findtext("title") or ""
        traffic = it.findtext("ht:approx_traffic", default="", namespaces=ns)
        out.append({"topic": t, "traffic": traffic, "source": "google_trends_us"})
    return out


def youtube_charts() -> list[dict]:
    key = os.environ.get("YOUTUBE_API_KEY")
    if not key:
        return []
    out = []
    for cid, name in CATS.items():
        url = "https://www.googleapis.com/youtube/v3/videos?" + urllib.parse.urlencode({
            "part": "snippet,statistics", "chart": "mostPopular", "regionCode": "US", "videoCategoryId": cid,
            "maxResults": 25, "key": key})
        try:
            items = json.loads(fetch(url)).get("items", [])
        except Exception as e:  # noqa: BLE001
            print(f"youtube chart {name}: {e}", file=sys.stderr)
            continue
        for v in items:
            out.append({"topic": v["snippet"]["title"], "tags": v["snippet"].get("tags", [])[:8],
                        "views": int(v["statistics"].get("viewCount", 0)), "category": name,
                        "source": "youtube_most_popular_us"})
    return out


TOPIC_SCHEMA = {"type": "OBJECT", "properties": {"topics": {"type": "ARRAY", "items": {"type": "OBJECT", "properties": {
    "name": {"type": "STRING"}, "kind": {"type": "STRING", "enum": ["game", "meme", "person", "event", "product",
                                                                   "format", "subject", "other"]},
    "domains": {"type": "ARRAY", "items": {"type": "STRING"}}, "evidence_count": {"type": "INTEGER"},
    "keywords": {"type": "ARRAY", "items": {"type": "STRING"}}},
    "required": ["name", "kind", "domains", "evidence_count", "keywords"]}}}, "required": ["topics"]}
INSIGHT_SCHEMA = {"type": "OBJECT", "properties": {
    "insights": {"type": "ARRAY", "items": {"type": "OBJECT", "properties": {
        "claim": {"type": "STRING"}, "applies_to": {"type": "STRING"}, "evidence": {"type": "STRING"},
        "weeks_seen": {"type": "INTEGER"}, "confidence": {"type": "STRING", "enum": ["hypothesis", "medium", "high"]}},
        "required": ["claim", "applies_to", "evidence", "weeks_seen", "confidence"]}},
    "stop_doing": {"type": "ARRAY", "items": {"type": "STRING"}},
    "experiments_next_week": {"type": "ARRAY", "items": {"type": "STRING"}}},
    "required": ["insights", "stop_doing", "experiments_next_week"]}


def main() -> int:
    from google import genai
    from pick_moments import ask
    client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    STATE.mkdir(exist_ok=True)

    # 1. topics + momentum
    raw = google_trends() + youtube_charts()
    print(f"{len(raw)} raw topic signals")
    topics = []
    if raw:
        res = ask(client, f"""Group these US trend signals (Google Trends searches and YouTube most-popular video
titles by category) into named topics: games, memes, people, events, products, video formats, subjects.
Merge duplicates, count how many signals support each, and give 3-6 search keywords per topic that would match a
clipping campaign's title (e.g. GTA 6 -> gta, gta 6, gta vi, rockstar). Ignore one-off news with no clip value.
SIGNALS: {json.dumps(raw[:220])}""", TOPIC_SCHEMA)
        topics = res["topics"]
    hist_f = STATE / "topics_history.json"
    hist = json.loads(hist_f.read_text()) if hist_f.exists() else {}
    for t in topics:
        h = hist.setdefault(t["name"].lower(), {"weeks": {}, "kind": t["kind"], "keywords": t["keywords"]})
        h["weeks"][today] = t["evidence_count"]
        h["keywords"] = sorted(set(h["keywords"]) | set(t["keywords"]))[:12]
    for name, h in hist.items():
        ws = sorted(h["weeks"].items())
        now = h["weeks"].get(today, 0)
        before = [c for d, c in ws if d != today][-4:]
        h["momentum"] = round((now + 1) / ((sum(before) / len(before) if before else 0) + 1), 2)
        h["weeks_seen"] = len(ws)
    hist_f.write_text(json.dumps(hist, indent=1))
    rising = sorted(((n, h) for n, h in hist.items() if h["weeks"].get(today)), key=lambda x: -x[1]["momentum"])
    (STATE / "topics.json").write_text(json.dumps(
        [{"name": n, "kind": h["kind"], "keywords": h["keywords"], "momentum": h["momentum"],
          "weeks_seen": h["weeks_seen"], "this_week": h["weeks"].get(today, 0)} for n, h in rising[:40]], indent=1))
    print("rising:", ", ".join(f"{n} x{h['momentum']}" for n, h in rising[:10]))

    # 2. conclusions from everything collected so far
    trend_files = sorted((STATE / "trends").glob("20*.json"))[-8:]
    watched = []
    for f in trend_files:
        d = json.loads(f.read_text())
        for w in d.get("watched", []):
            if w.get("analysis"):
                watched.append({"week": f.stem, "views": w.get("views"), "outlier": w.get("outlier"),
                                "format": w["analysis"].get("format_name"), "hook": w["analysis"].get("hook_mechanic"),
                                "why": w["analysis"].get("why_it_holds")})
        for c in d.get("contrasts", []):
            watched.append({"week": f.stem, "contrast": c})
    web = [f.read_text()[:2500] for f in sorted((STATE / "trends").glob("web-*.md"))[-4:]]
    ours = list(csv.DictReader(open(STATE / "clip_scores.csv"))) if (STATE / "clip_scores.csv").exists() else []
    pm = json.loads((STATE / "postmortems.json").read_text()) if (STATE / "postmortems.json").exists() else []
    old = (STATE / "insights.md").read_text()[:3000] if (STATE / "insights.md").exists() else "(none yet)"
    if not (watched or web or ours):
        print("not enough data for conclusions yet")
        return 0
    res = ask(client, f"""You are the head of research for a short-form clipping business (business/psychology
clips for paid campaigns; US audience; Instagram Reels, Facebook Reels, YouTube Shorts). Update the running list of
conclusions from ALL evidence below. Keep conclusions that are still supported (raise weeks_seen), drop ones the
data now contradicts, add new ones. Mark anything seen in fewer than 3 weeks or fewer than 5 examples as
"hypothesis". Each claim must be actionable for picking campaigns, choosing moments, writing hooks, editing format,
motion graphics or posting. Also list what to STOP doing and 2-4 experiments for next week (A/B ideas).

PREVIOUS CONCLUSIONS:
{old}

VIRAL SHORTS WATCHED (formats) + HIT vs FLOP CONTRASTS from the same channels:
{json.dumps(watched[-80:])}

WEB TREND NOTES (Instagram/TikTok roundups):
{json.dumps(web)}

OUR OWN CLIPS (score 1.0 = typical) + POST-MORTEMS OF OUR FLOPS:
{json.dumps(ours[-40:])}
{json.dumps(pm[-10:])}

RISING TOPICS (momentum > 1 = growing): {json.dumps([(n, h['momentum']) for n, h in rising[:15]])}""", INSIGHT_SCHEMA)
    lines = [f"# Insights (updated {today})", "",
             "Generated by scripts/research_brain.py from all trend data so far. Hypotheses are hints, not rules.", ""]
    for i in res["insights"]:
        lines.append(f"- [{i['confidence']}, {i['weeks_seen']} wk] {i['claim']} (for: {i['applies_to']}; "
                     f"evidence: {i['evidence']})")
    lines += ["", "## Stop doing"] + [f"- {x}" for x in res["stop_doing"]]
    lines += ["", "## Experiments next week"] + [f"- {x}" for x in res["experiments_next_week"]]
    (STATE / "insights.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines[:20]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
