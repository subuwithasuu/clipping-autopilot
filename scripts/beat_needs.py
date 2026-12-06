"""Weekly: study the outlier recipes (state/styles/ref-*.json) against our beat library (pipeline/custom_beats) and queue the 3 most valuable MISSING beat types
(animated character / stick figure, kinetic type, camera move, paper-craft layers...) as ideas in state/animation_ideas.json; scripts/grow_animations.py (daily, cloud/Mac) builds them.
Free vision tiers only (no images sent). Ideas must be rebuildable with HTML/CSS/SVG/GSAP (no stock footage, no copied content).
  python scripts/beat_needs.py"""
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "pipeline"))


def main() -> int:
    from vlm import ask_vision_json
    refs = [json.loads(f.read_text()) for f in sorted((ROOT / "state" / "styles").glob("ref-*.json"))][-14:]
    have = sorted(f.stem for f in (ROOT / "pipeline" / "custom_beats").glob("*.json") if "__" not in f.stem)
    brief = [{k: (r.get(k) if k != "craft" else (r.get("craft") or {})) for k in ("name", "animation", "graphics", "craft", "camera", "script_structure")} for r in refs]
    j = ask_vision_json(f"""Our beat library has these animation beats: {have}.
Outlier animated reels we studied (recipes): {json.dumps(brief)[:5000]}
Name the 3 beat types the outliers rely on that our library LACKS or does poorly (e.g. animated stick-figure character acting a metaphor, kinetic-type word storms, camera push/pan across a layered scene, paper-craft layered cutouts with parallax, animated chart storytelling).
Each must be buildable as HTML/CSS/SVG + GSAP in a 1080x864 panel, original (no copied content). JSON: {{"needed":[{{"slug":"snake_case","animation_idea":"what moves, how, which spoken idea triggers it (2-3 sentences)","look":"colours/shapes","why":"which outlier trait it copies"}}]}}""", [], max_tokens=1500)
    f = ROOT / "state" / "animation_ideas.json"
    ideas = json.loads(f.read_text()) if f.exists() else []
    have_i = {i.get("format_name") for i in ideas}
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    n = 0
    for x in j.get("needed", [])[:3]:
        if x["slug"] in have_i or x["slug"] in have:
            continue
        ideas.append({"date": today, "url": "outlier-recipes", "views": None, "outlier": 99, "source": "beat_needs", "format_name": x["slug"], "animation_idea": x["animation_idea"],
                      "look": x.get("look", ""), "first_2s": "", "headline_pattern": "", "refs": x.get("why", "")}); n += 1
    f.write_text(json.dumps(ideas, indent=1))
    print(f"beat_needs: {n} new idea(s): " + ", ".join(x["slug"] for x in j.get("needed", [])[:3]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
