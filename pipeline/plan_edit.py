"""Edit planner: pick a trending format for this clip and lay out which layout plays when.

Gemini reads the clip's words (with output times), the format library (config/formats.yaml, best trend_score
first), the campaign's format rules (rules.yaml `format:` section) and what our own results taught us
(state/learnings.md), then returns segments anchored to word indexes, each with a layout and, where needed, a beat
graphic (same beat types as hf_panel.py). The plan is then checked and repaired in code:
  - first segment starts at word 0 and its first frame must read with sound off (kinetic_text or a hook card)
  - graphic_full <= 3.5 s and kinetic_text <= 2.8 s (then back to a face), segments >= 1.0 s
  - face on screen >= the campaign's minimum share (default 55%), else graphic segments turn into pip
  - layouts the campaign forbids are swapped for the closest allowed one
  - graphics may only restate what is said (prompt rule + numbers must appear in the words)

  python pipeline/plan_edit.py MOMENTS.json INDEX OUT_PLAN.json [--rules campaigns/x/rules.yaml]
(standalone use plans in source-word time; render.py calls plan(...) with the real output timeline)
"""
from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path

import yaml

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pick_moments import ask, best_of  # noqa: E402
from beat_stats import active_custom_beats as custom_beats, hint as beat_hint  # noqa: E402
from knowledge import digest  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
LAYOUTS = ["speaker_full", "speaker_card", "graphic_full", "kinetic_text", "pip", "split"]
FACE = {"speaker_full", "speaker_card", "pip", "split"}
BEAT_PROPS = {"type": {"type": "STRING", "enum": ["keyword", "stat", "compare", "flow", "checklist", "quote", "ranking", "timeline", "before_after", "icon", "annotate", *custom_beats()]},
              "kicker": {"type": "STRING"}, "text": {"type": "STRING"},
              "value": {"type": "NUMBER"}, "prefix": {"type": "STRING"}, "suffix": {"type": "STRING"},
              "items": {"type": "ARRAY", "items": {"type": "OBJECT", "properties": {
                  "label": {"type": "STRING"}, "value": {"type": "NUMBER"}}, "required": ["label"]}},
              "icon": {"type": "STRING"}, "accent_word": {"type": "STRING"}}
SCHEMA = {"type": "OBJECT", "properties": {
    "format_id": {"type": "STRING"}, "why": {"type": "STRING"},
    "segments": {"type": "ARRAY", "items": {"type": "OBJECT", "properties": {
        "from_word": {"type": "INTEGER"}, "layout": {"type": "STRING", "enum": LAYOUTS},
        "beat": {"type": "OBJECT", "properties": BEAT_PROPS, "required": ["type", "text"]},
        "reason": {"type": "STRING"}}, "required": ["from_word", "layout", "reason"]}}},
    "required": ["format_id", "why", "segments"]}


def campaign_format(rules: dict) -> dict:
    f = (rules or {}).get("format") or {}
    return {"allowed": f.get("allowed_layouts") or LAYOUTS, "face_min": float(f.get("face_min_share", 0.55)),
            "notes": f.get("notes", ""), "faceless": bool(f.get("faceless"))}


def library(n: int = 8) -> list[dict]:
    lib = yaml.safe_load((ROOT / "config" / "formats.yaml").read_text())["formats"]
    return sorted(lib, key=lambda f: f.get("trend_score", 0), reverse=True)[:n]


def numbers_said(words: list[str]) -> set[str]:
    return {re.sub(r"[^\d.]", "", w) for w in words if re.search(r"\d", w)} - {""}


def repair(segs: list[dict], words: list[dict], dur: float, cf: dict) -> list[dict]:
    """words: [{"i", "w", "s", "e"}] in output time. Returns a valid plan."""
    def t_of(wi, after=0.0):
        return next((x["s"] for x in words if x["i"] >= wi and x["s"] >= after), dur)

    said = numbers_said([x["w"] for x in words])
    out = []
    for s in sorted(segs, key=lambda s: s["from_word"]):
        lay = s["layout"] if s["layout"] in cf["allowed"] else (
            "pip" if "pip" in cf["allowed"] else "speaker_full")
        b = s.get("beat")
        if lay in {"graphic_full", "pip", "split", "speaker_card"} and not b:
            lay = "speaker_full"
        if lay in FACE and "speaker_full" not in cf["allowed"]:          # faceless reels: no speaker to show
            lay = "graphic_full" if b and "graphic_full" in cf["allowed"] else "kinetic_text"
        if b and b.get("value") is not None:                     # a number on screen must be a number that is said
            v = f"{float(b['value']):g}"
            if not any(v.replace(".0", "") in n or n in v for n in said):
                b["type"], b["value"] = "keyword", None
        out.append({**s, "layout": lay, "t": t_of(s["from_word"], out[-1]["t"] if out else 0.0)})
    if not out or out[0]["from_word"] != 0:
        out.insert(0, {"from_word": 0, "layout": "kinetic_text", "t": 0.0, "reason": "muted-readable hook"})
    out[0]["t"] = 0.0
    dedup = []
    for s in out:                                                  # >= 1.0 s per segment, no zero-length
        if dedup and s["t"] - dedup[-1]["t"] < 1.0:
            continue
        dedup.append(s)
    out = dedup
    for k, s in enumerate(out):                                    # cap full-screen non-face stretches
        end = out[k + 1]["t"] if k + 1 < len(out) else dur
        cap = {"graphic_full": 3.5, "kinetic_text": 2.8}.get(s["layout"])
        if cap and end - s["t"] > cap + 0.3:
            nxt = next((x["i"] for x in words if x["s"] >= s["t"] + cap), None)
            if nxt is not None:
                back = "speaker_full" if "speaker_full" in cf["allowed"] else "kinetic_text"
                if back != s["layout"]:
                    out.insert(k + 1, {"from_word": nxt, "layout": back, "t": t_of(nxt, s["t"]), "reason": "change"})

    def face_share():
        tot = 0.0
        for k, s in enumerate(out):
            end = out[k + 1]["t"] if k + 1 < len(out) else dur
            tot += (end - s["t"]) if s["layout"] in FACE else 0
        return tot / max(dur, 0.1)
    for s in sorted(out[1:], key=lambda s: s["layout"] != "graphic_full"):
        if face_share() >= cf["face_min"]:
            break
        if s["layout"] == "graphic_full" and "pip" in cf["allowed"]:
            s["layout"] = "pip"
    for s in out:
        s.pop("t", None)
    return out


def plan(moment: dict, timeline: list[dict], dur: float, rules: dict | None = None, client=None) -> dict:
    """timeline: output-time words [{"i", "w", "s", "e", "key"}] from render.py."""
    from google import genai
    cf = campaign_format(rules or {})
    client = client or genai.Client(api_key=os.environ["GEMINI_API_KEY"])
    lf = ROOT / "state" / "learnings.md"
    learned = lf.read_text()[:2500] if lf.exists() else "(no results yet)"
    try:
        import ref_learn
        learned += "\n" + ref_learn.read(["animation", "graphics", "craft", "sound", "hook"], 1500)     # owner's reference reels (scripts/ref_intake.py)
    except Exception:  # noqa: BLE001
        pass
    words = " ".join(f"[{x['i']}|{x['s']:.1f}s]{x['w']}" for x in timeline)
    fmts = "\n".join(f"- {f['id']} (trend {f.get('trend_score', 0):.2f}): {f['name']}. When: {f.get('when', '')}. "
                     f"Recipe: {f['recipe']}" for f in library())
    extra = "".join(f"; {k} = {v.get('when_to_use', '')}" for k, v in custom_beats().items()) + beat_hint()
    prompt = f"""You are the lead editor of a viral short-form channel. Plan the edit of this {dur:.1f}s vertical clip
cut from a business podcast. Pick ONE format from the library (prefer high trend scores, but the content must fit)
and lay it out as segments. Each segment starts at a word index and lasts until the next segment.

LAYOUTS: speaker_full (face fills frame) | speaker_card (face + a small graphic card, for one number or keyword) |
graphic_full (full-screen animated graphic while the voice continues; 1.5-3.5s) | kinetic_text (full-screen
animated words of what is being said; best for the first 1-2.5s hook or one punchline) | pip (graphic with the
speaker small in a corner; for lists/steps/comparisons that take longer) | split (top graphic, bottom face).
Allowed by this campaign: {', '.join(cf['allowed'])}. Face must be on screen at least {cf['face_min']:.0%} of the time.
{cf['notes']}

RULES
- Frame 0 must hook with sound off: start with kinetic_text of the hook line, or a strong graphic/speaker_card.
- Change something every 2-4s. Never more than 3.5s of graphic_full in a row.
- Put graphics exactly where the idea is SAID (word index), so picture and voice match.
- Graphics restate ONLY what is said: no invented numbers, names, or claims. stat/compare values must be numbers
  spoken in the clip. Keep text short (keyword <= 4 words, quote <= 9 words, list items <= 4 words).
- DOPAMINE LOOP (storytelling): prefer moments that run stakes -> big question -> head fake -> payoff; hooks should open the stakes or the question, never give the payoff away. Time graphics to follow that arc.
- End on the face (speaker_full) for the last line so the loop back to the start feels natural.
- Beat types: keyword, stat (value/prefix/suffix), compare (items with values), flow (2-4 steps),
  checklist (2-4 items), quote, ranking/timeline (2-4 items), before_after (2 items: before, after),
  annotate (text + accent_word, hand-drawn circle/arrow on it), icon (icon = money|rocket|clock|chart|lock|fire|warning|spark){extra}. accent_word = one word of the text to colour.

FORMAT LIBRARY (live trends, updated weekly):
{fmts}

RESEARCH-BACKED RULES:
{digest()}

WHAT OUR OWN RESULTS TAUGHT US:
{learned}

HOOK TEXT: "{moment.get('hook_text', '')}"
CLIP WORDS [index|time]word:
{words}"""
    res = best_of(client, prompt, SCHEMA, "plan the edit (format + segments) of one viral clip",
                  valid=lambda r: isinstance(r, dict) and bool(r.get("segments")) and "format_id" in r)
    segs = repair(res["segments"], timeline, dur, cf)
    return {"format_id": res["format_id"], "why": res["why"], "segments": segs}


def main() -> int:
    import argparse
    from dotenv import load_dotenv
    load_dotenv(ROOT / ".env")
    ap = argparse.ArgumentParser()
    ap.add_argument("moments"); ap.add_argument("index", type=int); ap.add_argument("out")
    ap.add_argument("--rules")
    a = ap.parse_args()
    m = json.load(open(a.moments))[a.index]
    t0 = m["words"][0]["s"]
    tl = [{"i": i, "w": w["w"], "s": w["s"] - t0, "e": w["e"] - t0, "key": i in m.get("key_words", [])}
          for i, w in enumerate(m["words"])]
    rules = yaml.safe_load(open(a.rules)) if a.rules else {}
    p = plan(m, tl, tl[-1]["e"], rules)
    json.dump(p, open(a.out, "w"), indent=1)
    print(f"format {p['format_id']}: {p['why']}")
    for s in p["segments"]:
        print(f"  [{s['from_word']:>3}] {s['layout']:<13} {(s.get('beat') or {}).get('type', ''):<9} "
              f"{(s.get('beat') or {}).get('text', '')[:50]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
