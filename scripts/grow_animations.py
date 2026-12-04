#!/usr/bin/env python3
"""Self-growing animations: turn scouted viral animation ideas (state/animation_ideas.json) into NEW beat types.

For each idea not yet tried: ask the free-LLM chain (pick_moments.ask) for a beat spec {html, css, js}, render it with
pipeline/hf_panel.py, check the render is not blank and really moves, and only then save it to
pipeline/custom_beats/<slug>.json. hf_panel + the planners pick up every file in that folder automatically.
Result per idea is stored in state/animation_growth.json (built / failed + why) so nothing is retried forever.

  python scripts/grow_animations.py [--max 2]
Needs: ffmpeg, node (hyperframes render). No paid service.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "pipeline"))
from dotenv import load_dotenv  # noqa: E402

load_dotenv(ROOT / ".env")
import hf_panel  # noqa: E402
from pick_moments import ask  # noqa: E402

IDEAS = ROOT / "state" / "animation_ideas.json"
LOG = ROOT / "state" / "animation_growth.json"
OUT = ROOT / "pipeline" / "custom_beats"
SCHEMA = {"type": "OBJECT", "properties": {
    "slug": {"type": "STRING"}, "when_to_use": {"type": "STRING"}, "html": {"type": "STRING"},
    "css": {"type": "STRING"}, "js": {"type": "STRING"}}, "required": ["slug", "when_to_use", "html", "css", "js"]}

PROMPT = """You write ONE new animated "beat" for a 1080x864 dark-blue motion-graphics panel (HTML + CSS + GSAP).
Viral idea to rebuild in our own style (do NOT copy footage, rebuild the idea with shapes/SVG/text):
{idea}
Rules:
- slug: lowercase_with_underscores, 2-3 words, unique, must not be one of: {taken}.
- html: markup only (no <script>, no external files, no <img>). Placeholders you may use: {{{{text}}}} {{{{kicker}}}}
  {{{{label0}}}}..{{{{label3}}}} {{{{value0}}}}..{{{{value3}}}} (items the speaker says). Use inline SVG for figures/icons/gauges.
- css: scoped by the wrapper class .cb-<slug>. Palette: bg is dark navy, accent #60a5fa, white text, fonts Anton (big) and LatoBlack.
  Keep everything inside 940x700 px, text >= 34px. Start every animated element visible-safe (the JS sets start states).
- js: BODY of function(s, t0, len, b, tl): s = scene element (use s.querySelector), t0 = start second, len = seconds,
  tl = the GSAP timeline. Only tl.fromTo(el, from, to, position) calls with position = t0 + offset. Everything must finish
  within len (usually 2-3 s). Entrance ease expo.out / back.out, exits power3.in, no randomness, no Date, no setTimeout.
- Put every moving part inside ONE stage div (position:relative; overflow:hidden; fixed height) BELOW the headline text; nothing may travel outside the stage or over the headline.
- It must tell a tiny story (things move because the idea is spoken), not just fade in.
Return JSON."""


def frame_stats(mp4: Path, t: float) -> tuple[float, bytes]:
    from PIL import Image, ImageStat
    png = mp4.with_suffix(f".{t}.png")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", str(t), "-i", str(mp4), "-frames:v", "1",
                    "-vf", "scale=216:-1", str(png)], check=True)
    im = Image.open(png).convert("L")
    return ImageStat.Stat(im).mean[0], im.tobytes()


def coverage(mp4: Path, t: float) -> float:
    """Share of bright pixels: a beat that is only text scores low, a drawn scene scores high."""
    _, px = frame_stats(mp4, t)
    return sum(1 for v in px if v > 70) / len(px)


_BASE: dict = {}


def baseline() -> float:
    if "v" not in _BASE:
        with tempfile.TemporaryDirectory() as d:
            mp4 = Path(d) / "k.mp4"
            hf_panel.build_and_render([{"type": "keyword", "text": "Test headline"}], [0.0], 3.0, str(mp4))
            _BASE["v"] = coverage(mp4, 2.2)
    return _BASE["v"]


def validate(slug: str, spec: dict) -> str | None:
    """Return None when the beat renders, is not blank, and changes over time; else the reason."""
    if re.search(r"<script|<img|http|setTimeout|Date\.|Math\.random", spec["html"] + spec["js"]):
        return "forbidden construct (script/img/http/random/timer)"
    OUT.mkdir(exist_ok=True)
    tmp = OUT / f"{slug}.json"
    tmp.write_text(json.dumps(spec))
    try:
        beat = {"type": slug, "text": "Test headline", "kicker": "Kicker", "accent_word": "headline",
                "items": [{"label": f"Item {i}", "value": 10 * (i + 1)} for i in range(4)]}
        with tempfile.TemporaryDirectory() as d:
            mp4 = Path(d) / "t.mp4"
            hf_panel.build_and_render([beat], [0.0], 3.0, str(mp4))
            m1, a = frame_stats(mp4, 0.4)
            m2, b = frame_stats(mp4, 2.2)
            cov = coverage(mp4, 2.2)
        if max(m1, m2) < 14:
            return "blank render"
        if a == b:
            return "nothing moves"
        if cov < max(0.045, baseline() * 1.6):
            return f"draws almost nothing beyond text (coverage {cov:.3f})"
        return None
    except Exception as e:  # noqa: BLE001
        return f"render failed: {str(e)[-200:]}"
    finally:
        tmp.unlink(missing_ok=True)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--max", type=int, default=2)
    n = ap.parse_args().max
    from google import genai
    client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY", "none"))
    ideas = json.loads(IDEAS.read_text()) if IDEAS.exists() else []
    log = json.loads(LOG.read_text()) if LOG.exists() else {}
    todo = [i for i in ideas if log.get(i["url"], {}).get("status") != "built" and log.get(i["url"], {}).get("tries", 0) < 3][:n]
    for it in todo:
        taken = ", ".join(sorted(hf_panel.custom_beats()) + ["keyword", "stat", "compare", "flow", "checklist", "quote",
                                                              "ranking", "timeline", "before_after", "icon"])
        idea = f'{it.get("format_name", "")}: {it.get("animation_idea", "")} Look: {it.get("look", "")}'
        try:
            for _ in range(3):                  # free models sometimes return JSON without every key
                spec = ask(client, PROMPT.format(idea=idea, taken=taken), SCHEMA)
                if all(isinstance(spec.get(k), str) and spec[k].strip() for k in SCHEMA["required"]):
                    break
            else:
                raise ValueError("model never returned all fields")
            slug = re.sub(r"[^a-z0-9_]", "", spec["slug"].lower().replace(" ", "_"))[:30] or "custom"
            if slug in taken:
                slug += "_v2"
            spec["source"] = it["url"]
            why = validate(slug, spec)
        except (Exception, SystemExit) as e:  # noqa: BLE001 - quota/outage must not kill the batch
            slug, why = "-", f"LLM failed: {str(e)[:150]}"
        if why is None:
            (OUT / f"{slug}.json").write_text(json.dumps(spec, indent=1))
            log[it["url"]] = {"status": "built", "slug": slug}
            print(f"built {slug} from {it['url']}")
        else:
            log[it["url"]] = {"status": "failed", "why": why, "tries": log.get(it["url"], {}).get("tries", 0) + 1}
            print(f"FAILED {it['url']}: {why}")
            if "LLM failed" in why:
                del log[it["url"]]      # quota problem, not the idea's fault: try again next run
    LOG.write_text(json.dumps(log, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
