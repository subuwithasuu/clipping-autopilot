"""A/B result for style recipes: join the `style` tag on posted queue items with the clip score (state/clip_scores.csv) -> state/style_scores.json
{style: {n, mean_score, lift}} where lift = mean / overall mean of clips with style 'none'. hf_panel.pick_style weights its random choice by lift (styles with n>=2).
  python scripts/style_ab.py"""
import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main() -> int:
    score = {}
    p = ROOT / "state" / "clip_scores.csv"
    for r in (csv.DictReader(open(p, encoding="utf-8")) if p.exists() else []):
        try:
            score[r["clip_id"]] = float(r["score"])
        except (ValueError, KeyError):
            pass
    by: dict[str, list[float]] = {}
    for q in ("post_queue.json", "growth_queue.json"):
        f = ROOT / "state" / q
        for x in (json.loads(f.read_text()) if f.exists() else []):
            if x.get("id") in score:
                by.setdefault(x.get("style") or "none", []).append(score[x["id"]])
    asf = ROOT / "state" / "anim_scores.json"        # no views yet: the VLM animation score (1-10) stands in until clip_scores.csv has >=2 per style
    proxy = {}
    for x in (json.loads(asf.read_text()) if asf.exists() else []):
        proxy.setdefault(x["style"], []).append(x["total"])
    allp = [v for vs in proxy.values() for v in vs]
    pm = sum(allp) / len(allp) if allp else 0
    base = by.get("none") or [v for vs in by.values() for v in vs]
    mean0 = sum(base) / len(base) if base else 0
    out = {k: {"n": len(v), "mean_score": round(sum(v) / len(v), 3), "lift": round((sum(v) / len(v)) / mean0, 2) if mean0 else 1.0} for k, v in by.items()}
    for k, v in proxy.items():              # no view data for this style yet: shrunk VLM-score lift (n/(n+3) trust) so a single score cannot swing the picker
        if k not in out and pm:
            raw = (sum(v) / len(v)) / pm
            out[k] = {"n": len(v), "mean_score": round(sum(v) / len(v), 3), "lift": round(1 + (raw - 1) * len(v) / (len(v) + 3), 2), "source": "anim_proxy"}
    try:
        sys.path.insert(0, str(ROOT / "scripts")); import brain
        brain.set_weights({k: v["lift"] for k, v in out.items()})
    except Exception:  # noqa: BLE001
        pass
    for k, v in out.items():                # promote winning house variants (flag read from the recipe file by style_variants.py)
        f = ROOT / "state" / "styles" / f"{k}.json"
        if k.startswith(("house-", "ref-")) and f.exists():
            rec = json.loads(f.read_text()); win = v["n"] >= 3 and v["lift"] >= 1.2
            if rec.get("promoted") != win:
                rec["promoted"] = win; f.write_text(json.dumps(rec, indent=1))
            v["promoted"] = win
    (ROOT / "state" / "style_scores.json").write_text(json.dumps(out, indent=1))
    print(f"style_ab: {len(out)} style group(s): " + ", ".join(f"{k} n={v['n']} lift={v['lift']}" for k, v in out.items()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
