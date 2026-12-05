#!/usr/bin/env python3
"""Style recipes (no Claude): turn a style prompt/summary text into a SETTINGS-ONLY recipe state/styles/<id>.json
{id, name, colors{bg,accent,text,extra[]}, fonts{head,body}, easing[], pace, caption_style, signature[], source}.
Free LLM chain (pick_moments.ask). Source text is only read, never copied into the recipe; nothing from mg-styles-15 is installed.
  python scripts/style_extract.py /tmp/mgp/*.md  --source mg-styles-15 (MIT)
  python scripts/style_extract.py --reel research/gh4/<id>   (later: reel summary + contact sheet)"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "pipeline"))
from pick_moments import ask  # noqa: E402

SCHEMA = {"type": "OBJECT", "properties": {
    "name": {"type": "STRING"},
    "bg": {"type": "STRING"}, "accent": {"type": "STRING"}, "text": {"type": "STRING"}, "extra_colors": {"type": "ARRAY", "items": {"type": "STRING"}},
    "font_head": {"type": "STRING"}, "font_body": {"type": "STRING"},
    "easing": {"type": "ARRAY", "items": {"type": "STRING"}},
    "pace": {"type": "STRING"}, "caption_style": {"type": "STRING"},
    "signature": {"type": "ARRAY", "items": {"type": "STRING"}}},
    "required": ["name", "bg", "accent", "text", "font_head", "easing", "pace", "caption_style", "signature"]}


def main() -> int:
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    out = ROOT / "state" / "styles"; out.mkdir(parents=True, exist_ok=True)
    n = 0
    for f in map(Path, args):
        sid = re.sub(r"^\d+-", "", f.stem)
        text = f.read_text()[:7000]
        prompt = ("Read this motion-design style brief and extract ONLY its look as settings for short vertical reels: bg/accent/text colors as #hex "
                  "(the style's real palette), up to 3 extra #hex colors, heading and body font names (Google-font style names), 2-4 easing names "
                  "(GSAP names like power3.out, expo.out, back.out), pace in one phrase (e.g. 'cuts every 0.8 s, snappy'), caption_style in one phrase, "
                  "and 3 signature traits in <=8 words each. Do not copy sentences.\n\n" + text)
        try:
            r = ask(None, prompt, SCHEMA)
        except Exception as e:  # noqa: BLE001
            print(f"{sid}: failed {str(e)[:80]}"); continue
        hexok = lambda v: bool(re.fullmatch(r"#[0-9a-fA-F]{6}", str(v)))  # noqa: E731
        if not all(hexok(r.get(k)) for k in ("bg", "accent", "text")):
            print(f"{sid}: bad colors {r.get('bg')},{r.get('accent')},{r.get('text')}"); continue
        rec = {"id": sid, "name": r["name"], "colors": {"bg": r["bg"], "accent": r["accent"], "text": r["text"], "extra": [c for c in r.get("extra_colors", []) if hexok(c)][:3]},
               "fonts": {"head": r["font_head"], "body": r.get("font_body", "")}, "easing": r["easing"][:4], "pace": r["pace"],
               "caption_style": r["caption_style"], "signature": r["signature"][:3], "source": "mg-styles-15 (MIT), settings only"}
        (out / f"{sid}.json").write_text(json.dumps(rec, indent=1)); n += 1
        print(f"{sid}: ok {rec['colors']['bg']} {rec['colors']['accent']} {rec['fonts']['head']}")
    print(f"style_extract: {n} recipe(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
