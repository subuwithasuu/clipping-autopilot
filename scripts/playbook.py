"""Mine ALL outlier evidence into one ranked playbook the pipeline reads: state/outlier_playbook.json + state/playbook.md.
Sources: state/styles/ref-*.json (outlier + owner reference recipes), state/outlier_done.json (outlier rank), state/trends/*.json (trend scout watched videos).
Deterministic ranking (weight = log10 of the outlier score, 1 for owner refs) for animation / format / script / psychology / hooks, then ONE free-model call turns the
ranking into <=8 imperative rules (pipeline/ref_learn.read appends them to the picker, edit-planner and growth-script prompts). No Claude.
  python scripts/playbook.py"""
import json
import math
import re
import sys
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "pipeline"))


def s(x) -> str:
    return re.sub(r"\s+", " ", x if isinstance(x, str) else json.dumps(x, ensure_ascii=False)).strip()[:140] if x else ""


def main() -> int:
    done = json.loads((ROOT / "state" / "outlier_done.json").read_text()) if (ROOT / "state" / "outlier_done.json").exists() else {}
    agg = {k: defaultdict(float) for k in ("hooks", "script", "animation", "format", "pace", "craft")}
    psych = defaultdict(lambda: defaultdict(float))
    ex = {}
    n = 0
    for f in sorted((ROOT / "state" / "styles").glob("ref-*.json")):
        r = json.loads(f.read_text()); rid = f.stem[4:]
        w = 1 + math.log10(max(done.get(rid, {}).get("outlier", 0), 1)) if rid in done else 1.0
        n += 1
        d = lambda v: v if isinstance(v, dict) else ({"formula": v} if v else {})   # noqa: E731
        h = d(r.get("hook")); a = (r.get("animation") if isinstance(r.get("animation"), dict) else {"transitions": r.get("animation")}); g = (r.get("graphics") if isinstance(r.get("graphics"), dict) else {"layout": r.get("graphics")})
        if h.get("formula"): agg["hooks"][s(h["formula"])] += w; ex.setdefault(("hooks", s(h["formula"])), s(h.get("first_3s")))
        if r.get("script_structure"): agg["script"][s(r["script_structure"])] += w
        for t in (a.get("transitions"), a.get("kinetic_type"), a.get("speed_ramps")):
            if t: agg["animation"][s(t)] += w
        for t in (g.get("layout"), g.get("type_treatment")):
            if t: agg["format"][s(t)] += w
        if r.get("pace"): agg["pace"][s(r["pace"])] += w
        if (r.get("craft") if isinstance(r.get("craft"), dict) else {}).get("applies"): agg["craft"][s(r["craft"].get("material"))] += w
        for k, v in (r.get("psychology") if isinstance(r.get("psychology"), dict) else {}).items():
            if v: psych[k][s(v)] += w
    for f in sorted((ROOT / "state" / "trends").glob("*.json"))[-3:]:             # trend scout: watched videos' format/animation ideas
        try:
            for x in json.load(open(f)).get("watched", []):
                an = x.get("analysis") or {}
                w = 1 + math.log10(max(x.get("outlier") or 1, 1))
                if an.get("format_name"): agg["format"][s(an["format_name"])] += w
                if an.get("animation_idea"): agg["animation"][s(an["animation_idea"])] += w
                if an.get("headline_pattern"): agg["hooks"][s(an["headline_pattern"])] += w * 0.5
        except Exception:  # noqa: BLE001
            pass
    top = lambda d, k=6: [{"item": i, "weight": round(w, 2)} for i, w in sorted(d.items(), key=lambda t: -t[1])[:k]]       # noqa: E731
    pb = {"generated": datetime.now(timezone.utc).isoformat(timespec="minutes"), "n_recipes": n, "outliers_ranked": sum(1 for v in done.values() if v.get("ok")),
          "hooks": [{**h, "example": ex.get(("hooks", h["item"]), "")} for h in top(agg["hooks"])], "script_structures": top(agg["script"]),
          "animation": top(agg["animation"]), "format": top(agg["format"]), "pace": top(agg["pace"], 4), "craft": top(agg["craft"], 3),
          "psychology": {k: top(v, 3) for k, v in psych.items()}}
    try:
        from vlm import ask_vision_json
        j = ask_vision_json("Ranked evidence from viral animated Shorts (weights = outlier strength): " + json.dumps(pb)[:6000] +
                            '\nWrite the 8 most useful imperative RULES for a faceless animated reel builder, mixing: animation/motion, format and shot structure, script pattern (hook > tension > payoff, words), '
                            'psychology (curiosity gap, open loop, specificity numbers, loss aversion, identity), hook formula. Each rule one sentence, concrete, mechanism not content. JSON {"rules":["..."]}', [], max_tokens=1200)
        pb["rules"] = [s(x) for x in j.get("rules", [])][:8]
    except Exception as e:  # noqa: BLE001
        pb["rules"] = []; pb["rules_error"] = str(e)[:120]
    (ROOT / "state" / "outlier_playbook.json").write_text(json.dumps(pb, indent=1))
    md = ["# Outlier playbook (auto, ranked by outlier evidence)", f"{n} recipes, {pb['outliers_ranked']} outliers. Updated {pb['generated']}", "", "## Rules"] + [f"- {r}" for r in pb["rules"]]
    for k in ("hooks", "script_structures", "animation", "format", "pace", "craft"):
        md += ["", f"## {k}"] + [f"- ({x['weight']}) {x['item']}" for x in pb[k][:4]]
    (ROOT / "state" / "playbook.md").write_text("\n".join(md) + "\n")
    print(f"playbook: {n} recipes -> {len(pb['rules'])} rules; top hook: {pb['hooks'][0]['item'] if pb['hooks'] else '-'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
