"""Weekly learning step: which clips won, which lost, and why. The next clips use the result.

Reads state/metrics.csv (from metrics.py) and campaigns/*/posted.csv. Writes:
  state/clip_scores.csv     one row per clip: views per platform, a relative score, its attributes
  state/learnings.md        short rules the moment picker and hook critic read before every new clip
  config/hooks.yaml         style_weights nudged toward the styles that win (slowly, bounded 0.5-2.0)
  state/report.md           the weekly table (it goes in the health email only when you need to act)

Needs at least MIN_CLIPS clips that are 48 h old before it changes anything. Until then it only reports.

  python scripts/learn.py
  python scripts/learn.py --no-ai     # skip the Gemini summary
"""
from __future__ import annotations

import argparse
import csv
import glob
import json
import os
import re
import statistics
import sys
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STATE = ROOT / "state"
HOOKS = ROOT / "config" / "hooks.yaml"
MIN_CLIPS = 3          # clips aged >= MATURE_H needed before anything changes
MATURE_H = 48
sys.path.insert(0, str(ROOT / "pipeline"))


def latest_metrics() -> dict:
    """(clip_id, platform) -> latest snapshot row."""
    best: dict = {}
    f = STATE / "metrics.csv"
    if not f.exists():
        return best
    for r in csv.DictReader(open(f, encoding="utf-8")):
        k = (r["clip_id"], r["platform"])
        if k not in best or r["checked_at"] > best[k]["checked_at"]:
            best[k] = r
    return best


def clip_attrs() -> dict:
    attrs = {}
    for f in glob.glob(str(ROOT / "campaigns" / "*" / "posted.csv")):
        for r in csv.DictReader(open(f, encoding="utf-8")):
            a = attrs.setdefault(r["clip_id"], {"campaign": Path(f).parent.name, **{
                k: r.get(k, "") for k in ("hook_style", "hook_text", "length_s", "posted_at", "source_video")}})
            a.setdefault("platforms", []).append(r["platform"])
    return attrs


def score_clips(metrics: dict, attrs: dict) -> list[dict]:
    """Relative score = mean over platforms of views / that platform's median views (1.0 = typical)."""
    per_plat = defaultdict(list)
    for (cid, plat), r in metrics.items():
        per_plat[plat].append(int(r["views"] or 0))
    med = {p: max(statistics.median(v), 1) for p, v in per_plat.items()}
    rows = []
    for cid, a in attrs.items():
        views = {p: int(metrics[(cid, p)]["views"] or 0) for p in a["platforms"] if (cid, p) in metrics}
        if not views:
            continue
        hours = max(float(metrics[(cid, p)]["hours_since_post"] or 0) for p in views)
        eng = sum(int(metrics[(cid, p)][k] or 0) for p in views for k in ("likes", "comments", "shares", "saves"))
        rows.append({"clip_id": cid, **{k: a[k] for k in ("campaign", "hook_style", "hook_text", "length_s", "posted_at")},
                     "hours": round(hours), "views_total": sum(views.values()),
                     **{f"views_{p}": v for p, v in views.items()},
                     "engagement_rate": round(eng / max(sum(views.values()), 1), 4),
                     "score": round(statistics.mean(v / med[p] for p, v in views.items()), 3)})
    rows.sort(key=lambda r: r["score"], reverse=True)
    return rows


def update_style_weights(rows: list[dict]) -> dict:
    mature = [r for r in rows if r["hours"] >= MATURE_H]
    txt = HOOKS.read_text()
    m = re.search(r"style_weights:\s*\{([^}]*)\}", txt)
    old = {k.strip(): float(v) for k, v in (p.split(":") for p in m.group(1).split(",") if ":" in p)}
    if len(mature) < MIN_CLIPS:
        return old
    overall = statistics.mean(r["score"] for r in mature) or 1
    by = defaultdict(list)
    for r in mature:
        by[r["hook_style"]].append(r["score"])
    new = dict(old)
    for style, scores in by.items():
        if style in new and len(scores) >= 2:            # one clip is luck, two is a hint
            target = statistics.mean(scores) / overall
            new[style] = round(min(2.0, max(0.5, 0.7 * old[style] + 0.3 * target)), 2)
    if new != old:
        body = ", ".join(f"{k}: {v}" for k, v in new.items())
        HOOKS.write_text(txt[:m.start()] + f"style_weights: {{ {body} }}" + txt[m.end():])
    return new


def update_look_weights(rows: list[dict], field: str = "look", fname: str = "look_weights.json") -> dict:
    """Per campaign: nudge each look (pipeline/hf_clip.LOOKS) toward its score vs that campaign's mean, 0.5-2.0."""
    f = STATE / fname
    weights = json.loads(f.read_text()) if f.exists() else {}
    q = STATE / "post_queue.json"
    look_of = {x["id"]: x.get(field) for x in (json.loads(q.read_text()) if q.exists() else [])}
    by = defaultdict(lambda: defaultdict(list))
    for r in rows:
        if r["hours"] >= MATURE_H and look_of.get(r["clip_id"]):
            by[r["campaign"]][look_of[r["clip_id"]]].append(r["score"])
    for camp, looks in by.items():
        scores = [x for v in looks.values() for x in v]
        if len(scores) < MIN_CLIPS:
            continue
        overall = statistics.mean(scores) or 1
        cw = weights.setdefault(camp, {})
        for look, sc in looks.items():
            if len(sc) >= 2:                              # one clip is luck, two is a hint
                old = cw.get(look, 1.0)
                cw[look] = round(min(2.0, max(0.5, 0.7 * old + 0.3 * statistics.mean(sc) / overall)), 2)
    f.write_text(json.dumps(weights, indent=1))
    return weights


RETIRE_USES, RETIRE_BELOW = 6, 0.6


def update_beat_weights(rows: list[dict]) -> dict:
    """Per beat type (all campaigns): weight = mean clip score of clips using it vs overall, 0.5-2.0. A CUSTOM beat that lost after
    RETIRE_USES clips (weight < RETIRE_BELOW) is retired; winners get boosted. pipeline/beat_stats.py reads this."""
    f = STATE / "beat_weights.json"
    old = json.loads(f.read_text()) if f.exists() else {}
    beats_of = {}
    for qn in ("post_queue.json", "draft_queue.json"):
        q = STATE / qn
        beats_of.update({x["id"]: x.get("beats") or [] for x in (json.loads(q.read_text()) if q.exists() else [])})
    by = defaultdict(list)
    allsc = [r["score"] for r in rows if r["hours"] >= MATURE_H]
    for r in rows:
        if r["hours"] >= MATURE_H:
            for t in set(beats_of.get(r["clip_id"], [])):
                by[t].append(r["score"])
    if len(allsc) < MIN_CLIPS:
        return old
    overall = statistics.mean(allsc) or 1
    custom = set((ROOT / "pipeline" / "custom_beats").glob("*.json"))
    custom = {p.stem for p in custom}
    for t, sc in by.items():
        w = round(min(2.0, max(0.5, statistics.mean(sc) / overall)), 2)
        old[t] = {"w": w, "uses": len(sc), "retired": t in custom and len(sc) >= RETIRE_USES and w < RETIRE_BELOW}
    f.write_text(json.dumps(old, indent=1))
    return old


def ai_learnings(rows: list[dict]) -> str | None:
    try:
        from google import genai
        from pick_moments import ask
    except ImportError:
        return None
    if not os.environ.get("GEMINI_API_KEY"):
        return None
    schema = {"type": "OBJECT", "properties": {"rules": {"type": "ARRAY", "items": {"type": "OBJECT", "properties": {
        "rule": {"type": "STRING"}, "evidence": {"type": "STRING"}, "confidence": {"type": "STRING",
                                                                                 "enum": ["low", "medium", "high"]}},
        "required": ["rule", "evidence", "confidence"]}}}, "required": ["rules"]}
    prompt = f"""You coach a short-form clipping channel (business/mindset clips for US viewers on Instagram Reels,
Facebook Reels and YouTube Shorts). Below is every clip with its hook style, on-screen hook text, length and results.
score = views relative to a typical clip on the same platform (1.0 = typical, 2.0 = twice as many views).

Write at most 6 practical rules for the NEXT clips: what to do more of and what to stop. Base each one only on
this data and give the evidence (clip ids and numbers). With little data say so and mark confidence low. No generic
advice that the data does not show.

DATA:
{json.dumps(rows, indent=1)}"""
    try:
        res = ask(genai.Client(api_key=os.environ["GEMINI_API_KEY"]), prompt, schema)
    except SystemExit:
        return None
    return "\n".join(f"- {r['rule']} (evidence: {r['evidence']}; confidence {r['confidence']})" for r in res["rules"])


PM_SCHEMA = {"type": "OBJECT", "properties": {
    "first_2s": {"type": "STRING"}, "failure_reasons": {"type": "ARRAY", "items": {"type": "STRING"}},
    "biggest_problem": {"type": "STRING"}, "fix_rule": {"type": "STRING"}},
    "required": ["first_2s", "failure_reasons", "biggest_problem", "fix_rule"]}


def postmortems(rows: list[dict]) -> None:
    """Gemini watches our weakest mature YouTube Shorts and says why they didn't travel (state/postmortems.json)."""
    try:
        from google import genai
        from google.genai import types
        from pick_moments import MODELS
    except ImportError:
        return
    if not os.environ.get("GEMINI_API_KEY"):
        return
    pmf = STATE / "postmortems.json"
    done = json.loads(pmf.read_text()) if pmf.exists() else []
    seen = {p["clip_id"] for p in done}
    urls = {}
    for f in glob.glob(str(ROOT / "campaigns" / "*" / "posted.csv")):
        for r in csv.DictReader(open(f, encoding="utf-8")):
            if r["platform"] == "youtube":
                urls[r["clip_id"]] = r["url"]
    mature = [r for r in rows if r["hours"] >= MATURE_H and r["clip_id"] in urls and r["clip_id"] not in seen]
    flops = [r for r in mature if r["score"] < 0.7][:3]
    kb = (ROOT / "docs" / "knowledge" / "viewer-psychology-and-motion.md").read_text().split("## 6.")[-1][:1500] \
        if (ROOT / "docs" / "knowledge" / "viewer-psychology-and-motion.md").exists() else ""
    client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
    for r in flops:
        prompt = f"""This is our own Short. It got {r['views_total']} views in {r['hours']} h, a score of {r['score']}
(1.0 = our typical clip). Watch it like a cold US viewer and explain why it did NOT travel. Use this checklist of
common failure reasons: {kb}
Give the first 2 s as a viewer experiences them, all failure reasons that apply, the biggest one, and one rule
that would fix it next time."""
        for m in MODELS[::-1]:
            try:
                res = client.models.generate_content(model=m, contents=types.Content(parts=[
                    types.Part(file_data=types.FileData(file_uri=urls[r["clip_id"]])), types.Part(text=prompt)]),
                    config=types.GenerateContentConfig(response_mime_type="application/json", response_schema=PM_SCHEMA))
                done.append({"clip_id": r["clip_id"], "score": r["score"], "views": r["views_total"],
                             **json.loads(res.text)})
                print(f"post-mortem {r['clip_id']}: {done[-1]['biggest_problem']}")
                break
            except Exception as e:  # noqa: BLE001
                print(f"  {m}: {str(e)[:100]}", file=sys.stderr)
    pmf.write_text(json.dumps(done[-60:], indent=1))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-ai", action="store_true")
    a = ap.parse_args()
    try:
        from dotenv import load_dotenv
        load_dotenv(ROOT / ".env")
    except ImportError:
        pass
    STATE.mkdir(exist_ok=True)
    rows = score_clips(latest_metrics(), clip_attrs())
    if rows:
        keys = sorted({k for r in rows for k in r}, key=lambda k: list(rows[0]).index(k) if k in rows[0] else 99)
        with open(STATE / "clip_scores.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=keys)
            w.writeheader()
            w.writerows(rows)
    weights = update_style_weights(rows)
    looks = update_look_weights(rows)
    update_beat_weights(rows)
    update_look_weights(rows, "sound", "sound_weights.json")   # same learning for sound profiles (pipeline/sound.PROFILES)
    if not a.no_ai:
        postmortems(rows)
    mature = [r for r in rows if r["hours"] >= MATURE_H]
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")

    table = ["| clip | style | hook | hours | views | score |", "|---|---|---|---|---|---|"]
    table += [f"| {r['clip_id']} | {r['hook_style']} | {r['hook_text'][:50]} | {r['hours']} | {r['views_total']} | "
              f"{r['score']} |" for r in rows]
    (STATE / "report.md").write_text(f"# Clip report {today}\n\n" + "\n".join(table) +
                                     f"\n\nHook style weights: {weights}\nLook weights per campaign: {looks}\n")

    if len(mature) < MIN_CLIPS:
        body = (f"Not enough data yet ({len(mature)} of {MIN_CLIPS} clips are {MATURE_H} h old). "
                "Use the editing spec as written.")
    else:
        body = (None if a.no_ai else ai_learnings(rows)) or "(AI summary unavailable this week; see the table.)"
    (STATE / "learnings.md").write_text(
        f"# What our results say (updated {today}, {len(mature)} mature clips)\n\n"
        "Read before picking moments and writing hooks. Data beats taste; low-confidence rules are hints only.\n\n"
        f"{body}\n\nHook style weights now: {weights}\n")
    print((STATE / "report.md").read_text())
    print((STATE / "learnings.md").read_text())
    return 0


if __name__ == "__main__":
    sys.exit(main())
