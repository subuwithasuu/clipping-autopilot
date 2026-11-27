"""Pick the best clip moments with Gemini, following docs/editing-spec.md.

Usage: pick_moments.py TRANSCRIPT.json RULES.yaml OUT.json [--exclude MIN-MIN ...] [--n 3]
Output: list of moments with start/end, hook line, payoff, hook style, 3 hook-text options (truth-checked),
corrected caption words and key-word indices.
"""
import argparse
import json
import os
import re
import sys

import yaml
from dotenv import load_dotenv
from google import genai
from google.genai import types

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
load_dotenv(os.path.join(ROOT, ".env"))
MODELS = ["gemini-3.6-flash", "gemini-3.5-flash", "gemini-3.5-flash-lite", "gemini-flash-latest"]  # same as Pinterest


def ask(client, prompt, schema):
    last = None
    for m in MODELS:
        try:
            r = client.models.generate_content(
                model=m, contents=prompt,
                config=types.GenerateContentConfig(response_mime_type="application/json", response_schema=schema,
                                                   temperature=0.4))
            return json.loads(r.text)
        except Exception as e:  # noqa: BLE001 - try the next model
            last = e
            print(f"  {m} failed: {str(e)[:160]}", file=sys.stderr)
    raise SystemExit(f"Gemini failed: {last}")


def fmt(t):
    return f"{int(t // 60)}:{t % 60:05.2f}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("transcript"); ap.add_argument("rules"); ap.add_argument("out")
    ap.add_argument("--exclude", nargs="*", default=[], help="ranges in minutes, e.g. 16.3-17.45")
    ap.add_argument("--n", type=int, default=3)
    a = ap.parse_args()

    tr = json.load(open(a.transcript))
    rules = yaml.safe_load(open(a.rules))
    excl = [tuple(float(x) * 60 for x in r.split("-")) for r in a.exclude]
    words = [w for s in tr["segments"] for w in s["words"]
             if not any(lo <= w["s"] <= hi for lo, hi in excl)]
    segs = [s for s in tr["segments"] if not any(lo <= s["start"] <= hi for lo, hi in excl)]
    lines = "\n".join(f"[{fmt(s['start'])}-{fmt(s['end'])}] {s['text']}" for s in segs)
    clip = rules["clip"]

    client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
    moment_schema = {
        "type": "OBJECT",
        "properties": {"moments": {"type": "ARRAY", "items": {"type": "OBJECT", "properties": {
            "start": {"type": "NUMBER"}, "end": {"type": "NUMBER"},
            "hook_start": {"type": "NUMBER"}, "hook_end": {"type": "NUMBER"},
            "hook_line": {"type": "STRING"},
            "payoff_at": {"type": "NUMBER"}, "payoff_line": {"type": "STRING"},
            "speaker_is_guest": {"type": "BOOLEAN"},
            "hook_style": {"type": "STRING", "enum": ["cold_open", "bold_line", "open_loop"]},
            "hook_texts": {"type": "ARRAY", "items": {"type": "STRING"}},
            "title": {"type": "STRING"},
            "scores": {"type": "OBJECT", "properties": {
                "hook": {"type": "INTEGER"}, "complete_point": {"type": "INTEGER"}, "energy": {"type": "INTEGER"},
                "quotable": {"type": "INTEGER"}, "surprise": {"type": "INTEGER"}}},
            "why": {"type": "STRING"}},
            "required": ["start", "end", "hook_start", "hook_end", "hook_line", "payoff_at", "payoff_line",
                         "speaker_is_guest", "hook_style", "hook_texts", "title", "scores", "why"]}}},
        "required": ["moments"]}

    prompt = f"""You are a short-form editor clipping a business podcast for the guest's official clipping campaign.
Guest (the person we promote): Jason Wojo, founder of Wojo Media (paid ads agency). Host: William Stern.
Campaign rules: B2B brand, professional, no misleading edits or fake quotes, no heavy cursing, nothing that hurts
the guest's reputation. Audience: US entrepreneurs, coaches, agency owners.

Find the {a.n} best standalone clips ({clip['min_seconds']}-60 seconds, ideally 30-50s) where JASON WOJO is speaking.
Score each 1-10 on: hook strength of its single strongest line, complete point/story, energy, quotable line,
surprise (without being misleading).
For each clip:
- start/end in seconds: start at a sentence start, end right after the payoff (no trailing filler).
- hook_line: the single strongest sentence INSIDE the clip, with hook_start/hook_end seconds (2-5s long).
- payoff_at: the time the hook/question is answered inside the clip, and payoff_line.
- hook_style: use each of cold_open, bold_line, open_loop exactly once across the {a.n} clips, matching each clip:
  cold_open only if the hook line is at least 8s after start; open_loop only if the payoff is in the last 30%.
- hook_texts: 3 different on-screen hook texts, 5-10 words each, that match what is actually said
  (no invented numbers, claims or promises). Plain words, no emojis, no hashtags.
- title: short post caption (campaign style, e.g. "Most people will ignore this advice.").
Return the {a.n} clips best first.

TRANSCRIPT (timestamps m:ss.ss):
{lines}"""
    print("asking Gemini for moments...", file=sys.stderr)
    moments = ask(client, prompt, moment_schema)["moments"][: a.n]

    out = []
    for i, m in enumerate(moments):
        cw = [w for w in words if m["start"] - 0.3 <= w["s"] <= m["end"] + 0.3]
        if not cw:
            continue
        # snap to word boundaries
        m["start"], m["end"] = cw[0]["s"], cw[-1]["e"]
        # truth check + spelling fix + key words, in one call
        check_schema = {"type": "OBJECT", "properties": {
            "hook_checks": {"type": "ARRAY", "items": {"type": "OBJECT", "properties": {
                "text": {"type": "STRING"}, "faithful": {"type": "BOOLEAN"}, "strength": {"type": "INTEGER"},
                "reason": {"type": "STRING"}}}},
            "words": {"type": "ARRAY", "items": {"type": "STRING"}},
            "key_word_indices": {"type": "ARRAY", "items": {"type": "INTEGER"}},
            "misleading_risk": {"type": "STRING"}},
            "required": ["hook_checks", "words", "key_word_indices", "misleading_risk"]}
        wl = [w["w"] for w in cw]
        cprompt = f"""Clip transcript (word list, {len(wl)} words): {json.dumps(wl)}

1. For each hook text below, say if it is FAITHFUL to what is said in this clip (no overstatement, no invented
   facts), and rate its scroll-stopping strength 1-10: {json.dumps(m['hook_texts'])}
2. Return "words": the SAME {len(wl)} words in the same order, with spelling, capitalisation and punctuation
   fixed for on-screen captions (names: "Wojo", "Wojo Media", "William"). Never merge, split, add or drop words.
   Fillers like "um"/"uh" stay as they are (the editor removes them).
3. key_word_indices: up to 8 indices of words worth highlighting (numbers, money, strong verbs, key nouns).
4. misleading_risk: "none" or a one-line note if this clip could be read out of context."""
        chk = ask(client, cprompt, check_schema)
        fixed = chk["words"] if len(chk["words"]) == len(wl) else wl
        good = [h for h in chk["hook_checks"] if h.get("faithful")]
        if not good:
            print(f"  clip {i+1}: no faithful hook text, skipped", file=sys.stderr)
            continue
        best = max(good, key=lambda h: h.get("strength", 0))
        m.update({
            "hook_text": best["text"], "hook_checks": chk["hook_checks"],
            "misleading_risk": chk["misleading_risk"],
            "words": [{"w": f, "s": w["s"], "e": w["e"], "p": w["p"]} for f, w in zip(fixed, cw)],
            "key_words": [k for k in chk["key_word_indices"] if 0 <= k < len(cw)],
            "spelling_fixed": len(chk["words"]) == len(wl),
        })
        if not (m["start"] <= m["payoff_at"] <= m["end"] + 0.5):
            m["payoff_warning"] = "payoff outside clip"
        out.append(m)
        print(f"clip {i+1}: {fmt(m['start'])}-{fmt(m['end'])} ({m['end']-m['start']:.0f}s) {m['hook_style']}: "
              f"\"{m['hook_text']}\"", file=sys.stderr)
    json.dump(out, open(a.out, "w"), indent=1)


if __name__ == "__main__":
    main()
