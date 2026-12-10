"""STYLE BIBLE from every analysed reel (state/ref_notes/*.json + state/styles/ref-*.json): multi-colour palettes, motion vocabulary, kinetic-text styles, hook/script structures,
pace, sound, voice -> state/style_bible.json (machine-readable; rules are read by every prompt through pipeline/ref_learn.py) + state/style_bible.md. Free model only.
  python scripts/style_bible.py"""
import colorsys
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "pipeline"))


def _l(x):
    return x if isinstance(x, list) else ([x] if isinstance(x, str) and x else [])


def hue(h):
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))
    return colorsys.rgb_to_hsv(r, g, b)


def main() -> int:
    notes = [json.loads(f.read_text()) for f in sorted((ROOT / "state" / "ref_notes").glob("*.json"))] if (ROOT / "state" / "ref_notes").exists() else []
    recs = [json.loads(f.read_text()) for f in sorted((ROOT / "state" / "styles").glob("ref-*.json"))]
    pal = []
    for r in recs:
        c = r.get("colors") or {}
        cols = [c.get(k) for k in ("bg", "accent", "text")] + list(c.get("extra", []))
        cols = [x for x in cols if isinstance(x, str) and re.fullmatch(r"#[0-9a-fA-F]{6}", x)]
        hs = {round(hue(x)[0] * 6) % 6 for x in cols if hue(x)[1] > 0.25 and hue(x)[2] > 0.25}      # distinct saturated hue families
        if len(cols) >= 3:
            pal.append({"id": r["id"], "colors": cols[:6], "hue_families": len(hs)})
    pal.sort(key=lambda p: -p["hue_families"])
    mot, kin, sfx, hooks, scr = Counter(), Counter(), Counter(), Counter(), Counter()
    lines = 0
    for n in notes:
        nn = n.get("notes") or {}
        mt = nn.get("motion_types") or []
        mt = re.split(r"[;,]", mt) if isinstance(mt, str) else mt                 # a string used to be iterated per character (junk tokens)
        for m in mt:
            m = re.sub(r"\s+", " ", str(m)).strip().lower()
            if len(m) >= 4:
                mot[m[:60]] += 1
        if nn.get("kinetic_text"): kin[str(nn["kinetic_text"])[:100]] += 1
        if nn.get("sfx_and_music"): sfx[str(nn["sfx_and_music"])[:100]] += 1
        lines += len(nn.get("script_lines") or [])
        if n.get("script_structure"): scr[str(n["script_structure"])[:80]] += 1
    bible = {"reels_studied": len(notes), "recipes": len(recs), "script_lines_read": lines, "palettes_multicolour": pal[:12],
             "motion_vocabulary": mot.most_common(25), "kinetic_text": kin.most_common(6), "sound": sfx.most_common(5), "script_structures": scr.most_common(6)}
    try:
        from vlm import ask_vision_json
        sample = [{"name": n.get("name"), "why": (n.get("notes") or {}).get("why_viral"), "hook": (n.get("notes") or {}).get("hook_by_second"),
                   "script": (n.get("notes") or {}).get("script_lines", [])[:6]} for n in notes[-25:]]
        j = ask_vision_json("Aggregated study of viral motion-graphics reels: " + json.dumps(bible)[:3500] + "\nPer-reel samples: " + json.dumps(sample)[:3500] +
                            '\nWrite the STYLE BIBLE rules (max 10, imperative, concrete) for a faceless animated reel builder: multi-colour palettes (never blue-only; name 3 palette recipes by hex), motion vocabulary '
                            '(which motions, how fast, easing), kinetic-text treatment, script (hook in first 2 s, open loop, line length in words, payoff), pacing/cut rhythm, sound/SFX, voice delivery. JSON {"rules":["..."]}', [], max_tokens=1600)
        bible["rules"] = [re.sub(r"\s+", " ", str(x))[:220] for x in j.get("rules", [])][:10]
    except Exception as e:  # noqa: BLE001
        bible["rules"] = []; bible["rules_error"] = str(e)[:120]
    try:
        j2 = ask_vision_json("Motion vocabulary counted over %d viral motion-graphics reels: %s\nKinetic text styles: %s\nCut times per reel (seconds, samples): %s\nEasing names seen in recipes: %s\n"
                             'Write a TECHNIQUE CATALOGUE: up to 14 techniques {"technique","how_built" (how to build it in HTML/CSS/SVG + GSAP in one sentence),"timing" (duration s, easing name, delay numbers),"use_when"}. JSON {"techniques":[...]}'
                             % (len(notes), json.dumps(bible["motion_vocabulary"])[:1500], json.dumps(bible["kinetic_text"])[:800],
                                json.dumps([(n.get("notes") or {}).get("cut_times") for n in notes[-12:]])[:600], json.dumps(Counter(e for r in recs for e in _l(r.get("easing"))).most_common(12))), [], max_tokens=2200)
        bible["technique_catalogue"] = j2.get("techniques", [])[:14]
    except Exception as e:  # noqa: BLE001
        bible["technique_catalogue"] = []; bible["catalogue_error"] = str(e)[:120]
    (ROOT / "state" / "style_bible.json").write_text(json.dumps(bible, indent=1))
    md = ["# Style bible (auto)", f"{len(notes)} reels with per-reel notes, {len(recs)} recipes, {lines} script lines read.", "", "## Rules"] + [f"- {r}" for r in bible["rules"]]
    md += ["", "## Multi-colour palettes (most hue families first)"] + [f"- {p['id']}: {' '.join(p['colors'])}" for p in pal[:8]]
    md += ["", "## Motion vocabulary"] + [f"- ({c}) {m}" for m, c in mot.most_common(12)]
    md += ["", "## Technique catalogue"] + [f"- **{t.get('technique')}**: {t.get('how_built')} | timing: {t.get('timing')} | use: {t.get('use_when')}" for t in bible["technique_catalogue"]]
    (ROOT / "state" / "style_bible.md").write_text("\n".join(md) + "\n")
    print(f"style_bible: {len(notes)} reels, {len(pal)} palettes, {len(bible['rules'])} rules")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
