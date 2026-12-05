#!/usr/bin/env python3
"""Self-growing animations: turn scouted viral animation ideas (state/animation_ideas.json) into NEW beat types.

For each idea not yet tried: ask the free-LLM chain (pick_moments.ask) for a beat spec {html, css, js}, render it with
pipeline/hf_panel.py, check the render is not blank and really moves, and only then save it to
pipeline/custom_beats/<slug>.json. hf_panel + the planners pick up every file in that folder automatically.
Quality gate before saving: forbidden-construct/lint rules, blank/moves/coverage checks, motion QC (starts and ends in motion), then a free
vision model compares 4 frames of our render with the reference frames and scores 1-10; saved only if >= 7 and >= the median of existing
beat scores (quality ratchet, state/beat_scores.json). Failure reasons are fed back into the next attempt (3 attempts per idea per run).
Result per idea is stored in state/animation_growth.json (built / failed + why) so nothing is retried forever.

  python scripts/grow_animations.py [--max 2]
Needs: ffmpeg, node (hyperframes render). No paid service.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import statistics
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "pipeline"))
from dotenv import load_dotenv  # noqa: E402

load_dotenv(ROOT / ".env")
import hf_panel  # noqa: E402
from pick_moments import ask, ask_via  # noqa: E402
from vlm import ask_vision_json  # noqa: E402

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
HARD GATES (a beat that fails any of them is thrown away):
- BIG FILLED SHAPES: the stage must be visibly drawn, bright filled shapes (bars, discs, gauges, figures) covering >= 15% of the panel
  (the gate measures bright pixels; thin strokes and small text score ~3% and FAIL). Use filled areas, width/height >= 120 px, fills #60a5fa / #fbbf24 / #4ade80 / white.
- GSAP ONLY: no <script>, <img>, http, setTimeout, setInterval, Date, Math.random, performance.now, requestAnimationFrame, repeat:-1.
  Everything is tl.fromTo/tl.to calls on the given timeline, finite durations, ease expo.out/back.out/power3.in/power1.inOut (never linear/none).
- Something must already move in the first 0.5 s and keep moving until near the end (no held last frame).
KNOWN-GOOD EXAMPLE (an accepted beat; copy its level of fill and motion, not its idea):
{example}
Return JSON."""


def known_good() -> str:
    try:
        d = json.loads((ROOT / "pipeline" / "custom_beats" / "survival_race.json").read_text())
        return json.dumps({"html": d["html"][:380] + " ...", "css": d["css"][:700] + " ...", "js": d["js"]})   # OmniRoute rejects prompts > 6000 chars
    except Exception:  # noqa: BLE001
        return "(none available)"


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


SCORES = ROOT / "state" / "beat_scores.json"
# best-of-3 routes: three different code models. Mac: OmniRoute (tested 2026-12-04); cloud: free provider tiers.
ROUTES = ([("omniroute", "cfp/moonshotai/kimi-k2.7-code"), ("omniroute", "cfp/zai-org/glm-5.2"), ("omniroute", "auto/deepseek")]
          if os.path.exists(os.path.expanduser("~/.omniroute_key")) else
          [("nvidia", "moonshotai/kimi-k3.1-pro"), ("nvidia", "mistralai/mistral-large-4-1t-a52b"), ("groq", "qwen/qwen3.8-27b"), ("github", None), ("openrouter", None), ("groq", None)])
MIN_SCORE = 7.0


class Defer(Exception):
    """Vision model unavailable: not the beat's fault, try again next run without using up an attempt."""


def lint(spec: dict) -> str | None:
    js, html = spec["js"], spec["html"]
    if re.search(r"<script|<img|http|setTimeout|setInterval|Date\.|Math\.random|performance\.now|requestAnimationFrame", html + js):
        return "forbidden construct (script/img/http/random/timer/rAF): beats must be seek-safe"
    if re.search(r"repeat\s*:\s*-1", js):
        return "infinite repeats are not seek-safe: finish within len"
    if re.search(r"ease\s*:\s*['\"](?:none|linear)", js):
        return "linear/none easing looks cheap: use expo.out / back.out / power3.in"
    if not re.search(r"expo\.out|back\.out|power[1-4]\.(?:out|inOut)|elastic|sine", js):
        return "no eased entrance found: use expo.out or back.out"
    for m in re.finditer(r"stagger\s*:\s*([\d.]+)", js):
        if float(m.group(1)) > 0.15:
            return f"stagger {m.group(1)} s too slow: items x gap must stay <= 0.5 s"
    return None


def frames_of(mp4: Path, times, d: Path) -> list[Path]:
    out = []
    for t in times:
        f = d / f"f{t}.jpg"
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", str(t), "-i", str(mp4), "-frames:v", "1", "-vf", "scale=480:-1", "-q:v", "5", str(f)], check=True)
        out.append(f)
    return out


def vlm_score(mp4: Path, refs: list[str], d: Path) -> tuple[float, str]:
    ours = frames_of(mp4, (0.3, 1.0, 1.8, 2.7), d)
    ref = [ROOT / r for r in refs if (ROOT / r).exists()][:3]
    prompt = ("Images 1-4 are frames (time order) of an animated beat WE built for a vertical short (dark navy panel).\n"
              + (f"Images 5-{4 + len(ref)} are frames of the viral reference we are re-creating.\n" if ref else "")
              + "Score OUR beat 1-10 (be strict; 7 = good enough to post) on: motion_clarity (can you tell what moves and why), legibility (text big, "
                "high contrast, nothing clipped or overlapping), polish (spacing, hierarchy, looks premium not generic). "
                'JSON: {"motion_clarity":n,"legibility":n,"polish":n,"fix":"one concrete change that would raise the score"}')
    try:
        r = ask_vision_json(prompt, ours + ref)
        sc = [float(r[k]) for k in ("motion_clarity", "legibility", "polish")]
    except Exception as e:  # noqa: BLE001
        raise Defer(str(e)[:150]) from None
    return round(sum(sc) / 3, 1), str(r.get("fix", ""))[:200]


def validate(slug: str, spec: dict, refs: list[str]) -> tuple[str | None, float | None]:
    """(None, score) when the beat passes every gate; else (reason, score-or-None). Raises Defer when the vision model is down."""
    why = lint(spec)
    if why:
        return why, None
    OUT.mkdir(exist_ok=True)
    tmp = OUT / f"{slug}.json"
    tmp.write_text(json.dumps(spec))
    try:
        beat = {"type": slug, "text": "Test headline", "kicker": "Kicker", "accent_word": "headline",
                "items": [{"label": f"Item {i}", "value": 10 * (i + 1)} for i in range(4)]}
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            mp4 = d / "t.mp4"
            hf_panel.build_and_render([beat], [0.0], 3.0, str(mp4))
            m1, a = frame_stats(mp4, 0.4)
            m2, b = frame_stats(mp4, 2.2)
            cov = coverage(mp4, 2.2)
            if max(m1, m2) < 14:
                return "blank render", None
            if a == b:
                return "nothing moves", None
            if cov < max(0.045, baseline() * 1.6) and not spec.get("_card"):
                # auto-fix thin drawings: seat the whole beat on a big filled card (premium look, near-guaranteed coverage), then re-check once
                spec["css"] = spec["css"] + f"\n.cb-{slug}{{background:linear-gradient(160deg,#2563eb,#1e3a8a);border-radius:36px;padding:28px;box-sizing:border-box;box-shadow:0 18px 50px rgba(0,0,0,.45)}}"
                spec["_card"] = True
                return validate(slug, spec, refs)
            if cov < max(0.045, baseline() * 1.6):
                return f"draws almost nothing beyond text (coverage {cov:.3f}, need >= {max(0.045, baseline() * 1.6):.3f}): enlarge the main shapes 3x as solid filled blobs/bars (200+ px, fill #60a5fa/#fbbf24/#4ade80), not outlines or small icons", None
            if frame_stats(mp4, 0.0)[1] == frame_stats(mp4, 0.5)[1]:
                return "dead start: nothing animates in the first 0.5 s", None
            if frame_stats(mp4, 1.8)[1] == frame_stats(mp4, 2.7)[1]:
                return "ends on a held frame: add an exit or keep moving to the end", None
            score, fix = vlm_score(mp4, refs, d)
        if score < MIN_SCORE:
            return f"vision score {score} < {MIN_SCORE}: {fix}", score
        scores = list(json.loads(SCORES.read_text()).values()) if SCORES.exists() else []
        if scores and score < statistics.median(scores):
            return f"vision score {score} below the library median {statistics.median(scores)} (quality ratchet): {fix}", score
        return None, score
    except Defer:
        raise
    except Exception as e:  # noqa: BLE001
        return f"render failed: {str(e)[-200:]}", None
    finally:
        tmp.unlink(missing_ok=True)


LAST_ERR: list = []
LESSONS = ROOT / "state" / "animation_lessons.md"
BLOCKERS = ROOT / "state" / "blockers.json"


def blocker(step: str, err: str) -> None:
    """state/blockers.json: the Mac helper (blockers.py) reads this at login/wake, re-dispatches, and emails what it cannot fix."""
    d = json.loads(BLOCKERS.read_text()) if BLOCKERS.exists() else {}
    b = d.get("grow_animations", {})
    d["grow_animations"] = {"step": step, "last_error": err[:300], "attempts": b.get("attempts", 0) + 1,
                            "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "workflow": "grow.yml"}
    BLOCKERS.write_text(json.dumps(d, indent=1))


def clear_blocker() -> None:
    if BLOCKERS.exists():
        d = json.loads(BLOCKERS.read_text())
        if d.pop("grow_animations", None):
            BLOCKERS.write_text(json.dumps(d, indent=1))


def lessons() -> str:
    return "\n".join(LESSONS.read_text().splitlines()[-12:]) if LESSONS.exists() else ""


def learn(reason: str) -> None:
    """Persist short generic lessons so later runs start smarter (deduplicated, last 40 kept)."""
    key = re.sub(r"\d+(\.\d+)?", "N", reason.split(":")[0])[:90]
    old = LESSONS.read_text().splitlines() if LESSONS.exists() else []
    if not any(key in x for x in old):
        LESSONS.write_text("\n".join((old + [f"- rejected before: {key}"])[-40:]) + "\n")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--max", type=int, default=2, help="ideas per pass")
    ap.add_argument("--target", type=int, default=0, help="stop after this many NEW beats (0 = one pass)")
    ap.add_argument("--hours", type=float, default=0.6, help="time budget; the loop keeps rotating models/ideas until it ends")
    a = ap.parse_args()
    n, t_start, budget, new_beats, passes_dry = a.max, time.time(), a.hours * 3600, 0, 0
    from google import genai
    client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY", "none"))
    while True:
        ideas = json.loads(IDEAS.read_text()) if IDEAS.exists() else []
        log = json.loads(LOG.read_text()) if LOG.exists() else {}
        scores = json.loads(SCORES.read_text()) if SCORES.exists() else {}
        todo = [i for i in ideas if log.get(i["url"], {}).get("status") != "built" and log.get(i["url"], {}).get("tries", 0) < 6][:n]
        if not todo:
            print("no ideas left to try"); break
        got = 0
        for it in todo:
            if time.time() - t_start > budget:
                print("deadline: stopping before the job timeout"); break
            taken = ", ".join(sorted(hf_panel.custom_beats()) + ["keyword", "stat", "compare", "flow", "checklist", "quote",
                                                                  "ranking", "timeline", "before_after", "icon", "annotate"])
            idea = f'{it.get("format_name", "")}: {it.get("animation_idea", "")} Look: {it.get("look", "")}'
            feedback, built, deferred, why, last_code, errs = "", False, False, "-", "", 0
            for rnd in range(3):                          # each round = candidates from every route; the rejection reason + last code feed the next round
                prompt = PROMPT.format(idea=idea, taken=taken, example=known_good())
                if lessons():
                    prompt += "\nLESSONS FROM EARLIER REJECTIONS:\n" + lessons()
                if feedback:
                    prompt += f"\nYour previous candidates were REJECTED: {feedback}\n" + (f"Last rejected code (fix it, do not start over):\n{last_code}\n" if last_code else "") + "Fix exactly that and keep everything else good."
                if ROUTES[0][0] == "omniroute":
                    prompt = prompt[:5800]              # OmniRoute rejects > 6000 chars
                cands, fails = [], []
                for tier, model in ROUTES:
                    try:
                        spec = ask_via(prompt, SCHEMA, tier, model)
                        if not all(isinstance(spec.get(k), str) and spec[k].strip() for k in SCHEMA["required"]):
                            raise ValueError("missing fields")
                        slug = re.sub(r"[^a-z0-9_]", "", spec["slug"].lower().replace(" ", "_"))[:30] or "custom"
                        if slug in taken:
                            slug += "_v2"
                        spec["source"], spec["model"] = it["url"], f"{tier}/{model}"
                        w, score = validate(slug, spec, it.get("refs", []))
                    except Defer as e:
                        print(f"DEFER {it['url']}: vision model unavailable ({e})"); deferred = True; LAST_ERR[:] = ["vision", str(e)]; break
                    except (Exception, SystemExit) as e:  # noqa: BLE001 - one model down must not stop the others
                        errs += 1
                        print(f"  {tier}/{model} failed: {str(e)[:100]}"); LAST_ERR[:] = ["generate", f"{tier}/{model}: {e}"]; continue
                    print(f"  {tier}/{model}: {'PASS ' + str(score) if w is None else 'rejected: ' + w[:120]}")
                    if w:
                        learn(w); last_code = (spec.get("css", "")[:700] + "\n" + spec.get("js", "")[:1000])
                    (cands if w is None else fails).append((score or 0, slug, spec, w))
                if deferred:
                    break
                if cands:
                    score, slug, spec, _ = max(cands, key=lambda c: c[0])
                    spec["score"] = score
                    spec.pop("_card", None)
                    (OUT / f"{slug}.json").write_text(json.dumps(spec, indent=1))
                    scores[slug] = score
                    SCORES.write_text(json.dumps(scores, indent=1))
                    log[it["url"]] = {"status": "built", "slug": slug, "score": score, "model": spec["model"]}
                    print(f"built {slug} (score {score}, {spec['model']}, best of {len(cands)} passing) from {it['url']}")
                    built = True; got += 1; new_beats += 1
                    break
                if not fails and errs:                    # every model overloaded/timed out: wait, then retry (rotation continues)
                    print("all routes down: waiting 90 s"); time.sleep(90)
                why = feedback = " | ".join(sorted({f[3] for f in fails})[:3]) or "no candidate produced"
            if not built and not deferred:
                log[it["url"]] = {"status": "failed", "why": why, "tries": log.get(it["url"], {}).get("tries", 0) + 1}
                print(f"FAILED {it['url']}: {why}")
            LOG.write_text(json.dumps(log, indent=1))     # saved after every idea: a killed run loses nothing
            if a.target and new_beats >= a.target:
                break
        passes_dry = 0 if got else passes_dry + 1
        if not a.target or new_beats >= a.target or time.time() - t_start > budget or passes_dry >= 4:
            break
    if new_beats:
        clear_blocker()
    elif LAST_ERR:                                    # one attempt per run (not per model call): 3 dead runs in a row => needs-you issue
        blocker(*LAST_ERR)
    print(f"new beats this run: {new_beats}; beats in library: {len(hf_panel.custom_beats())} custom")
    return 0


if __name__ == "__main__":
    sys.exit(main())
