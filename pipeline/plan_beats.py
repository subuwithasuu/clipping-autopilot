"""Plan animated graphic beats for one clip (docs/motion-graphics-guide.md).

Usage: plan_beats.py MOMENTS.json INDEX OUT_BEATS.json
Each beat is anchored to a word index of the clip, so the renderer can map it to output time after cuts.
"""
import json
import os
import sys

from dotenv import load_dotenv
from google import genai

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pick_moments import ask  # noqa: E402  (same model list + retry)
from beat_stats import active_custom_beats as custom_beats, hint as beat_hint  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
load_dotenv(os.path.join(ROOT, ".env"))

SCHEMA = {"type": "OBJECT", "properties": {"beats": {"type": "ARRAY", "items": {"type": "OBJECT", "properties": {
    "start_word": {"type": "INTEGER"},
    "type": {"type": "STRING", "enum": ["keyword", "stat", "compare", "flow", "checklist", "quote", "ranking", "timeline", "before_after", "icon", "annotate", *custom_beats()]},
    "kicker": {"type": "STRING"},
    "text": {"type": "STRING"},
    "value": {"type": "NUMBER"}, "prefix": {"type": "STRING"}, "suffix": {"type": "STRING"},
    "items": {"type": "ARRAY", "items": {"type": "OBJECT", "properties": {
        "label": {"type": "STRING"}, "value": {"type": "NUMBER"}}, "required": ["label"]}},
    "icon": {"type": "STRING"}, "accent_word": {"type": "STRING"}},
    "required": ["start_word", "type", "text"]}}}, "required": ["beats"]}


def main():
    moments, idx, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]
    m = json.load(open(moments))[idx]
    words = [w["w"] for w in m["words"]]
    numbered = " ".join(f"[{i}]{w}" for i, w in enumerate(words))
    dur = m["words"][-1]["e"] - m["words"][0]["s"]
    n = max(4, min(12, round(dur / 3)))
    custom = "".join(f"- {k}: {v.get('when_to_use', '')} (text, items[].label)\n" for k, v in custom_beats().items()) + beat_hint()
    prompt = f"""You design the animated top-panel graphics for a vertical business podcast clip (speaker in the
bottom half). Brand: professional B2B. Every graphic must restate ONLY what is said (no invented numbers or claims).

Clip words with indices: {numbered}
Hook text for the opening: "{m['hook_text']}"

Make about {n} beats, one every 2-3 seconds of speech, in order, each starting at the word index where its idea
is spoken. Beat 0 starts at word 0 and is a "keyword" beat showing the hook (text <= 6 words, kicker <= 5 words).
Types:
- keyword: 1-4 big words (text) + optional small kicker line above.
- stat: a single number that is SAID (value, prefix like "$", suffix like "M" or "%" or "/mo"), text = short label.
- compare: 2-3 items with label + numeric value that are SAID (e.g. $1M-$3M vs $3M-$7M), text = title.
- flow: 2-4 short steps (items[].label, <= 3 words each), text = title. For cause->effect or a process.
- checklist: 2-4 short points (items[].label), text = title.
- quote: the punchiest line as said, <= 9 words (text).
- annotate: the ONE key phrase said (text <= 5 words) with a hand-drawn circle/underline/arrow on accent_word (set it).
- ranking: 2-4 ranked items SAID in order (items[].label), text = title.
- timeline: 2-4 stages over time (items[].label), text = title.
- before_after: exactly 2 items: items[0] = before, items[1] = after, text = title.
- icon: one symbol for a said idea; icon = money|rocket|clock|chart|lock|fire|warning|spark, text = short caption.
{custom}accent_word: one word of the text to colour (optional).
Prefer stat/compare/flow when the speech has numbers or a process; otherwise keyword/quote. Vary the types."""
    client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
    beats = ask(client, prompt, SCHEMA)["beats"]
    beats = sorted([b for b in beats if 0 <= b["start_word"] < len(words)], key=lambda b: b["start_word"])
    if not beats or beats[0]["start_word"] != 0:
        beats.insert(0, {"start_word": 0, "type": "keyword", "text": m["hook_text"], "kicker": ""})
    json.dump(beats, open(out, "w"), indent=1)
    for b in beats:
        print(f"[{b['start_word']:>3}] {b['type']:<9} {b['text'][:60]}", file=sys.stderr)


if __name__ == "__main__":
    main()
