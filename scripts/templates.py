"""Template library index: one row per custom beat in pipeline/custom_beats/ -> state/templates.json
{slug, when_to_use, slots (the {{...}} markers), colors (hex used), score (VLM gate score), uses/weight (beat_weights if known)}.
Variants = the same template re-coloured with a style recipe (scripts/styles.py), tagged in state/experiments.json so views can compare them.
  python scripts/templates.py            rebuild the index
  python scripts/templates.py variant <slug> <recipe|random>   write a recipe variant to pipeline/custom_beats/<slug>__<recipe>.json and tag it"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))


def load(p, d):
    return json.loads(p.read_text()) if p.exists() else d


def index() -> list[dict]:
    scores, w = load(ROOT / "state/beat_scores.json", {}), load(ROOT / "state/beat_weights.json", {})
    out = []
    for f in sorted((ROOT / "pipeline/custom_beats").glob("*.json")):
        b = json.loads(f.read_text())
        blob = b.get("html", "") + b.get("css", "") + b.get("js", "")
        out.append({"slug": f.stem, "when_to_use": b.get("when_to_use", ""), "slots": sorted(set(re.findall(r"\{\{(\w+)\}\}", blob))),
                    "colors": sorted(set(c.lower() for c in re.findall(r"#[0-9a-fA-F]{6}\b", blob))), "score": scores.get(f.stem, b.get("score")),
                    "variant_of": b.get("variant_of"), "style": b.get("style"), "weight": w.get(f.stem)})
    (ROOT / "state/templates.json").write_text(json.dumps(out, indent=1))
    return out


def variant(slug: str, rid: str) -> Path:
    import random
    import styles
    r = styles.recipes()
    rec = random.choice(list(r.values())) if rid == "random" else r[rid]
    b = json.loads((ROOT / f"pipeline/custom_beats/{slug}.json").read_text())
    v = styles.apply_recipe(b, rec)
    v["variant_of"] = slug
    dst = ROOT / f"pipeline/custom_beats/{v['slug']}.json"
    dst.write_text(json.dumps(v, indent=1))
    exf = ROOT / "state/experiments.json"
    ex = load(exf, {"experiments": []})
    ex.setdefault("experiments", []).append(f"template variant {v['slug']} ({slug} in style {rec['id']}): compare retention vs {slug}")
    exf.write_text(json.dumps(ex, indent=1))
    return dst


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["variant"] and len(a) == 3:
        print(variant(a[1], a[2]))
    else:
        print(f"{len(index())} templates indexed")
