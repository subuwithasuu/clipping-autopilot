"""Weekly trend scout: find what short-form formats are going viral NOW and teach them to the edit planner.

1. Discover (official YouTube Data API, needs YOUTUBE_API_KEY): Shorts published in the last 14 days, US/English,
   across many niches (business, money, AI, tech, science, history, psychology, fitness, animation...), ranked by
   an outlier score = views per day relative to the channel's size. Big channels with average numbers are skipped;
   small channels that exploded are what we want (that's the format working, not the brand).
2. Watch (Gemini video understanding of public YouTube URLs): for the top outliers, Gemini breaks the video down:
   layout sequence with timings, what's on screen in the first 2 s, graphic and caption style, pacing, sound, why it
   holds attention, and a recipe in our engine's layout vocabulary (config/formats.yaml header).
3. Learn: group into formats, merge into config/formats.yaml (new formats added, seen-again formats boosted,
   unseen ones decay with the half-life), and write state/trends/<date>.md + .json.

Extra URLs (e.g. reels the owner liked, TikTok Creative Center picks found by the weekly Claude task) can be passed
with --urls; only public YouTube links can be watched by Gemini.

  python scripts/trend_scout.py                 # full weekly run
  python scripts/trend_scout.py --max-watch 4   # cheaper
  python scripts/trend_scout.py --urls https://youtube.com/shorts/ID ...
"""
from __future__ import annotations

import argparse
import json
import math
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "pipeline"))
FORMATS = ROOT / "config" / "formats.yaml"
OUT = ROOT / "state" / "trends"
YT = "https://www.googleapis.com/youtube/v3"
NICHES = ["podcast clips", "podcast clip business", "clipping viral shorts", "motion graphics explainer",
          "animated infographic shorts", "kinetic typography shorts", "business advice", "entrepreneur podcast", "money tips", "investing explained", "AI tools",
          "tech explained", "science explained", "history animation", "psychology facts", "self improvement",
          "sales tips", "marketing tips", "real estate", "fitness tips", "motivation speech", "animated explainer"]
LAYOUTS = ["speaker_full", "graphic_full", "kinetic_text", "speaker_card", "pip", "split", "other"]

try:
    from dotenv import load_dotenv
    load_dotenv(ROOT / ".env")
except ImportError:
    pass


def yt(path: str, **params) -> dict:
    params["key"] = os.environ["YOUTUBE_API_KEY"]
    try:
        with urllib.request.urlopen(f"{YT}/{path}?" + urllib.parse.urlencode(params), timeout=60) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        raise SystemExit(f"YouTube API {e.code}: {e.read().decode()[:300]}")


def iso_dur(s: str) -> float:
    m = re.match(r"PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", s or "")
    return sum(int(x or 0) * k for x, k in zip(m.groups(), (3600, 60, 1))) if m else 0


def discover(days: int, per_niche: int) -> list[dict]:
    since = (datetime.now(timezone.utc) - timedelta(days=days)).strftime("%Y-%m-%dT%H:%M:%SZ")
    ids = {}
    for q in NICHES:
        r = yt("search", part="id", type="video", videoDuration="short", order="viewCount", q=q,
               publishedAfter=since, regionCode="US", relevanceLanguage="en", maxResults=per_niche)
        for it in r.get("items", []):
            ids.setdefault(it["id"]["videoId"], q)
    vids = []
    idl = list(ids)
    for i in range(0, len(idl), 50):
        r = yt("videos", part="snippet,statistics,contentDetails", id=",".join(idl[i:i + 50]))
        vids += r.get("items", [])
    chans = {}
    cl = list({v["snippet"]["channelId"] for v in vids})
    for i in range(0, len(cl), 50):
        for c in yt("channels", part="statistics", id=",".join(cl[i:i + 50])).get("items", []):
            chans[c["id"]] = int(c["statistics"].get("subscriberCount", 0) or 0)
    now = datetime.now(timezone.utc)
    out = []
    for v in vids:
        dur = iso_dur(v["contentDetails"]["duration"])
        if not 8 <= dur <= 180:
            continue
        views = int(v["statistics"].get("viewCount", 0))
        age_d = max((now - datetime.fromisoformat(v["snippet"]["publishedAt"].replace("Z", "+00:00"))).total_seconds() / 86400, 0.5)
        subs = chans.get(v["snippet"]["channelId"], 0)
        outlier = (views / age_d) / math.sqrt(max(subs, 1000))      # fast growth on a small channel ranks highest
        out.append({"id": v["id"], "url": f"https://www.youtube.com/shorts/{v['id']}", "title": v["snippet"]["title"],
                    "channel": v["snippet"]["channelTitle"], "niche": ids[v["id"]], "views": views,
                    "subs": subs, "age_days": round(age_d, 1), "duration": dur, "outlier": round(outlier, 1)})
    out.sort(key=lambda x: x["outlier"], reverse=True)
    return out


def campaign_creators() -> list[dict]:
    """Joined, active campaigns and the name to search Shorts by (first of creator.names)."""
    out = []
    for f in sorted((ROOT / "campaigns").glob("*/rules.yaml")):
        r = yaml.safe_load(f.read_text()) or {}
        names = (r.get("creator") or {}).get("names") or []
        if f.parent.name.startswith("_") or not names or str(r.get("status", "")).startswith("paused"):
            continue
        own = [u.rstrip("/").split("/@")[-1].split("/")[0].lower() for u in (r.get("sources") or {}).get("allowed_channels") or [] if "/@" in u]
        out.append({"campaign": f.parent.name, "q": names[0], "own": own})
    return out


def competitors(days: int, per_campaign: int) -> list[dict]:
    """Other clippers' Shorts about each joined campaign's creator, most viewed first (the creator's own channel
    is skipped: we want what rival clippers do with the same source)."""
    since = (datetime.now(timezone.utc) - timedelta(days=days)).strftime("%Y-%m-%dT%H:%M:%SZ")
    out = []
    for c in campaign_creators():
        r = yt("search", part="snippet", type="video", videoDuration="short", order="viewCount", q=c["q"],
               publishedAfter=since, relevanceLanguage="en", maxResults=25)
        key = c["q"].lower().replace(" ", "").replace(".", "")
        ids = [it["id"]["videoId"] for it in r.get("items", [])
               if key not in it["snippet"]["channelTitle"].lower().replace(" ", "").replace(".", "")]
        if not ids:
            continue
        vids = yt("videos", part="snippet,statistics,contentDetails", id=",".join(ids)).get("items", [])
        rows = [{"campaign": c["campaign"], "id": v["id"], "url": f"https://www.youtube.com/shorts/{v['id']}",
                 "title": v["snippet"]["title"], "channel": v["snippet"]["channelTitle"],
                 "views": int(v["statistics"].get("viewCount", 0)), "duration": iso_dur(v["contentDetails"]["duration"]),
                 "published": v["snippet"]["publishedAt"][:10]}
                for v in vids if 8 <= iso_dur(v["contentDetails"]["duration"]) <= 180
                and not any(o and o in v["snippet"]["channelTitle"].lower().replace(" ", "") for o in c["own"])]
        rows.sort(key=lambda x: x["views"], reverse=True)
        out += rows[:per_campaign]
    return out


WATCH_SCHEMA = {"type": "OBJECT", "properties": {
    "format_name": {"type": "STRING"},
    "one_line": {"type": "STRING"},
    "segments": {"type": "ARRAY", "items": {"type": "OBJECT", "properties": {
        "from_s": {"type": "NUMBER"}, "to_s": {"type": "NUMBER"},
        "layout": {"type": "STRING", "enum": LAYOUTS}, "what": {"type": "STRING"}},
        "required": ["from_s", "to_s", "layout", "what"]}},
    "first_2s": {"type": "STRING"}, "hook_mechanic": {"type": "STRING"},
    "graphics_style": {"type": "STRING"}, "caption_style": {"type": "STRING"},
    "cuts_per_10s": {"type": "NUMBER"}, "sound": {"type": "STRING"},
    "why_it_holds": {"type": "STRING"},
    "fits_podcast_clips": {"type": "BOOLEAN"},
    "animation_idea": {"type": "STRING"}, "headline_pattern": {"type": "STRING"},
    "look": {"type": "STRING"},
    "recipe": {"type": "STRING"}},
    "required": ["format_name", "one_line", "segments", "first_2s", "hook_mechanic", "graphics_style",
                 "caption_style", "cuts_per_10s", "sound", "why_it_holds", "fits_podcast_clips", "recipe",
                 "animation_idea", "headline_pattern", "look"]}


def watch(client, url: str) -> dict | None:
    from google.genai import types
    from pick_moments import MODELS
    prompt = f"""You are a short-form video analyst. Watch this viral Short closely and describe its FORMAT (the
editing pattern), not its topic. Break it into segments with times and pick each segment's layout from:
{', '.join(LAYOUTS)} (speaker_full = a person fills the frame; graphic_full = full-screen graphic/animation while a
voice continues; kinetic_text = full-screen animated words; speaker_card = person plus a floating card/graphic;
pip = graphic full screen with the person small in a corner; split = top/bottom halves; other = anything else,
describe it). Say exactly what is on screen in the first 2 s and the hook mechanic. Describe the graphics style
(motion, colours, type), caption style, cuts per 10 s, sound design and why it holds attention.
fits_podcast_clips = could this pattern be applied to a clip cut from a two-person business podcast, using only
the footage plus generated motion graphics (no new filming, no stock footage)?
recipe = one or two sentences in the layout words above, generic enough to reuse on another clip.
animation_idea = the single most eye-catching animation/visual metaphor in it (e.g. a Roblox-style town that grows as
money is mentioned, a race, a stack of coins, a map): what moves, how, and which spoken idea triggers it, described so a
developer can rebuild it with HTML/CSS/JS/SVG motion graphics (no stock footage). headline_pattern = the exact headline
formula on screen (words, position, how long it stays). look = fonts (name the closest Google Font), colours (hex),
outline/shadow, sticker/emoji use."""
    for m in MODELS[::-1]:          # lite models first: this runs on many videos
        try:
            r = client.models.generate_content(
                model=m, contents=types.Content(parts=[types.Part(file_data=types.FileData(file_uri=url)),
                                                       types.Part(text=prompt)]),
                config=types.GenerateContentConfig(response_mime_type="application/json",
                                                   response_schema=WATCH_SCHEMA, temperature=0.3))
            return json.loads(r.text)
        except Exception as e:  # noqa: BLE001
            print(f"  {m}: {str(e)[:120]}", file=sys.stderr)
            if "429" in str(e):
                time.sleep(20)
    return None


CONTRAST_SCHEMA = {"type": "OBJECT", "properties": {
    "hit_does": {"type": "STRING"}, "flop_does": {"type": "STRING"},
    "difference_that_matters": {"type": "STRING"}, "rule": {"type": "STRING"}},
    "required": ["hit_does", "flop_does", "difference_that_matters", "rule"]}


def flop_of(channel_id: str, hit_id: str) -> dict | None:
    """The same channel's weakest recent Short (>= 3 days old), to compare with its hit."""
    ch = yt("channels", part="contentDetails", id=channel_id).get("items", [])
    if not ch:
        return None
    up = ch[0]["contentDetails"]["relatedPlaylists"]["uploads"]
    ids = [i["contentDetails"]["videoId"] for i in
           yt("playlistItems", part="contentDetails", playlistId=up, maxResults=20).get("items", [])]
    ids = [i for i in ids if i != hit_id]
    if not ids:
        return None
    now = datetime.now(timezone.utc)
    vids = [v for v in yt("videos", part="statistics,contentDetails,snippet", id=",".join(ids)).get("items", [])
            if 8 <= iso_dur(v["contentDetails"]["duration"]) <= 180
            and (now - datetime.fromisoformat(v["snippet"]["publishedAt"].replace("Z", "+00:00"))).days >= 3]
    if len(vids) < 3:
        return None
    v = min(vids, key=lambda v: int(v["statistics"].get("viewCount", 0)))
    return {"id": v["id"], "url": f"https://www.youtube.com/shorts/{v['id']}",
            "views": int(v["statistics"].get("viewCount", 0)), "title": v["snippet"]["title"]}


def contrast(client, hit: dict, flop: dict) -> dict | None:
    from google.genai import types
    from pick_moments import MODELS
    prompt = f"""Two Shorts from the SAME channel. Video 1 got {hit['views']:,} views, video 2 got {flop['views']:,}.
Same creator, same audience, so the difference is mostly the video itself. Compare them: what does the hit do in its
first 2 seconds, structure, pacing, visuals, topic framing and ending that the flop doesn't? Give the single
difference that matters most and turn it into one reusable editing rule."""
    for m in MODELS[::-1]:
        try:
            r = client.models.generate_content(model=m, contents=types.Content(parts=[
                types.Part(file_data=types.FileData(file_uri=hit["url"])),
                types.Part(file_data=types.FileData(file_uri=flop["url"])), types.Part(text=prompt)]),
                config=types.GenerateContentConfig(response_mime_type="application/json",
                                                   response_schema=CONTRAST_SCHEMA, temperature=0.3))
            return json.loads(r.text)
        except Exception as e:  # noqa: BLE001
            print(f"  contrast {m}: {str(e)[:120]}", file=sys.stderr)
            if "429" in str(e):
                time.sleep(20)
    return None


MERGE_SCHEMA = {"type": "OBJECT", "properties": {"formats": {"type": "ARRAY", "items": {"type": "OBJECT", "properties": {
    "id": {"type": "STRING"}, "name": {"type": "STRING"}, "when": {"type": "STRING"}, "recipe": {"type": "STRING"},
    "evidence": {"type": "ARRAY", "items": {"type": "STRING"}}, "matches_existing_id": {"type": "STRING"}},
    "required": ["id", "name", "when", "recipe", "evidence", "matches_existing_id"]}}}, "required": ["formats"]}


def merge(client, analyses: list[dict], lib: dict) -> dict:
    from pick_moments import ask
    today = datetime.now(timezone.utc).date()
    hl = float(lib.get("half_life_days", 21))
    for f in lib["formats"]:                         # decay everything first
        last = f.get("last_seen") or f.get("added") or str(today)
        age = (today - datetime.fromisoformat(str(last)).date()).days
        f["trend_score"] = round(float(f.get("trend_score", 0.5)) * 0.5 ** (min(age, 7) / hl), 3)
    usable = [a for a in analyses if a["analysis"] and a["analysis"].get("fits_podcast_clips")]
    if not usable:
        return lib
    prompt = f"""Existing format library (ids, names, recipes):
{json.dumps([{k: f[k] for k in ('id', 'name', 'recipe')} for f in lib['formats']], indent=1)}

This week's viral Shorts, analysed (views, outlier score = growth relative to channel size):
{json.dumps([{'url': a['url'], 'views': a.get('views'), 'outlier': a.get('outlier'), **{k: a['analysis'][k] for k in ('format_name', 'one_line', 'first_2s', 'hook_mechanic', 'graphics_style', 'recipe')}} for a in usable], indent=1)}

Group these videos into formats. For each format: if it is the same pattern as an existing one, set
matches_existing_id to that id (else ""); give a short snake_case id, a name, when to use it on a business podcast
clip, a reusable recipe in the layout words speaker_full / graphic_full / kinetic_text / speaker_card / pip / split,
and the URLs as evidence. Only formats that can be built from podcast footage plus motion graphics."""
    res = ask(client, prompt, MERGE_SCHEMA)["formats"]
    by_id = {f["id"]: f for f in lib["formats"]}
    for nf in res:
        strength = min(1.0, 0.15 * len(nf["evidence"]) + 0.2)
        old = by_id.get(nf["matches_existing_id"]) or by_id.get(nf["id"])
        if old:
            old["trend_score"] = round(min(1.0, old["trend_score"] + strength), 3)
            old["last_seen"] = str(today)
            old.setdefault("evidence", [])
            old["evidence"] = (nf["evidence"] + old["evidence"])[:8]
        else:
            lib["formats"].append({"id": nf["id"], "name": nf["name"], "trend_score": round(strength + 0.3, 3),
                                   "source": "trend_scout", "added": str(today), "last_seen": str(today),
                                   "when": nf["when"], "recipe": nf["recipe"], "evidence": nf["evidence"][:8]})
    lib["formats"].sort(key=lambda f: f["trend_score"], reverse=True)
    lib["formats"] = [f for f in lib["formats"] if f["trend_score"] >= 0.08 or f.get("source") == "seed"][:30]
    return lib


IDEAS = ROOT / "state" / "animation_ideas.json"


def save_ideas(analyses: list[dict], today: str) -> None:
    """Keep the best viral animation ideas (newest first, max 40) so the planner can borrow them (pipeline/knowledge.py)."""
    old = json.loads(IDEAS.read_text()) if IDEAS.exists() else []
    seen = {i["url"] for i in old}
    new = [{"date": today, "url": a["url"], "views": a.get("views"), "outlier": a.get("outlier"),
            **{k: a["analysis"].get(k, "") for k in ("animation_idea", "headline_pattern", "look", "first_2s", "format_name")}}
           for a in analyses if a.get("analysis") and a["analysis"].get("animation_idea") and a["url"] not in seen]
    IDEAS.write_text(json.dumps(old + new, indent=1))   # library only grows (scripts/grow_animations.py works through it)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--days", type=int, default=14)
    ap.add_argument("--per-niche", type=int, default=10)
    ap.add_argument("--max-watch", type=int, default=10)
    ap.add_argument("--urls", nargs="*", default=[])
    ap.add_argument("--no-merge", action="store_true")
    ap.add_argument("--contrasts", type=int, default=3, help="hit-vs-flop comparisons per run")
    ap.add_argument("--rivals", type=int, default=3, help="top rival-clipper Shorts watched per joined campaign")
    ap.add_argument("--rivals-only", action="store_true", help="only the competitor scan (no niche discovery)")
    a = ap.parse_args()
    from google import genai
    client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
    cands = []
    rivals = competitors(30, a.rivals) if os.environ.get("YOUTUBE_API_KEY") and a.rivals else []
    for rv in rivals:                               # what rival clippers of OUR campaigns do, every run
        print(f"rival {rv['campaign']}: {rv['views']:,} {rv['channel']} {rv['url']}", file=sys.stderr)
        rv["analysis"] = watch(client, rv["url"])
    if a.rivals_only:
        a.max_watch, a.contrasts, a.no_merge = 0, 0, True
    elif os.environ.get("YOUTUBE_API_KEY"):
        cands = discover(a.days, a.per_niche)
        print(f"found {len(cands)} recent Shorts; top outliers:")
        for c in cands[:a.max_watch]:
            print(f"  {c['outlier']:>8} {c['views']:>10} views {c['subs']:>9} subs  {c['niche']:<20} {c['title'][:60]}")
    else:
        print("YOUTUBE_API_KEY missing: only --urls are watched", file=sys.stderr)
    picks = [{"url": u, "source": "manual"} for u in a.urls] + cands[:a.max_watch]
    analyses = []
    for p in picks:
        print(f"watching {p['url']}", file=sys.stderr)
        p["analysis"] = watch(client, p["url"])
        analyses.append(p)
        if p["analysis"]:
            print(f"  -> {p['analysis']['format_name']}: {p['analysis']['recipe'][:140]}")
    contrasts = []
    if cands and a.contrasts:                      # hit vs the same channel's flop: what actually made the difference
        for c in cands[:a.contrasts * 2]:
            if len(contrasts) >= a.contrasts:
                break
            try:
                vid = yt("videos", part="snippet", id=c["id"])["items"][0]
                fl = flop_of(vid["snippet"]["channelId"], c["id"])
            except (SystemExit, IndexError, KeyError):
                fl = None
            if not fl or fl["views"] * 5 > c["views"]:
                continue
            print(f"contrast: {c['views']:,} vs {fl['views']:,} ({c['channel']})", file=sys.stderr)
            r = contrast(client, c, fl)
            if r:
                contrasts.append({"hit": c["url"], "hit_views": c["views"], "flop": fl["url"], "flop_views": fl["views"],
                                  "niche": c["niche"], **r})
                print(f"  rule: {r['rule']}")
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"{today}.json").write_text(json.dumps({"candidates": cands[:40], "watched": analyses,
                                                   "contrasts": contrasts, "rivals": rivals}, indent=1))
    analyses += [rv for rv in rivals if rv["analysis"]]   # rivals also feed the format library
    save_ideas(analyses, today)
    if not a.no_merge and analyses:
        lib = yaml.safe_load(FORMATS.read_text())
        lib = merge(client, analyses, lib)
        header = FORMATS.read_text().split("half_life_days")[0]
        FORMATS.write_text(header + yaml.safe_dump({"half_life_days": lib.get("half_life_days", 21),
                                                    "formats": lib["formats"]}, sort_keys=False, width=110))
    lines = [f"# Trend scout {today}", "", "| format | views | outlier | first 2 s | url |", "|---|---|---|---|---|"]
    lines += [f"| {x['analysis']['format_name']} | {x.get('views', '')} | {x.get('outlier', '')} | "
              f"{x['analysis']['first_2s'][:80]} | {x['url']} |" for x in analyses if x["analysis"]]
    if rivals:
        lines += ["", "## Rival clippers in our campaigns", "", "| campaign | views | channel | cuts/10s | first 2 s | captions | url |",
                  "|---|---|---|---|---|---|---|"]
        lines += [f"| {r['campaign']} | {r['views']} | {r['channel']} | {(r['analysis'] or {}).get('cuts_per_10s', '')} | "
                  f"{(r['analysis'] or {}).get('first_2s', '')[:70]} | {(r['analysis'] or {}).get('caption_style', '')[:60]} | {r['url']} |"
                  for r in rivals]
    (OUT / f"{today}.md").write_text("\n".join(lines) + "\n")
    try:
        sys.path.insert(0, str(ROOT / "scripts")); import brain
        brain.log("trend", f"scouted {len(cands)} candidates", "picker: use trending formats/hooks", to="style")
    except Exception:  # noqa: BLE001 - the conductor must never break a stage
        pass
    print(f"saved state/trends/{today}.md")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as e:  # noqa: BLE001 - Gemini (the only video-watching model) out of quota must not fail the scheduled run
        if re.search(r"429|RESOURCE_EXHAUSTED|503|UNAVAILABLE|quota", str(e)):
            print(f"skipped: Gemini quota/outage ({str(e)[:120]})"); sys.exit(0)
        raise
