"""Daily outlier search (cloud, free): YouTube Data API (official) finds animation-niche Shorts that beat their channel size, the 4 public thumbnail
frames of each (i.ytimg.com/vi/<id>/{0,1,2,3}.jpg, no video download) go to the free vision model via ref_intake.analyse -> state/styles/ref-<id>.json
(+ ref_learnings.md lines). Keeps the top MAX_REFS outlier recipes by outlier score. No audio (needs a download: not allowed here without owner OK).
  python scripts/outlier_loop.py [--n 3]"""
import argparse
import json
import os
import sys
import tempfile
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts")); sys.path.insert(0, str(ROOT / "pipeline"))
DONE, MAX_REFS = ROOT / "state" / "outlier_done.json", 40
ANIM_NICHES = ["animated explainer shorts", "stick figure animation story", "paper craft animation", "3D animated explainer", "animated story time shorts",
               "money explained animation", "kinetic typography short", "analogy animation explained simply", "motion graphics business short", "claymation stop motion short"]


def thumbs(vid: str, d: Path) -> list[Path]:
    out = []
    for i in (1, 2, 3, 0):
        p = d / f"t{i}.jpg"
        try:
            urllib.request.urlretrieve(f"https://i.ytimg.com/vi/{vid}/{i}.jpg", p)
            if p.stat().st_size > 2000:
                out.append(p)
        except Exception:  # noqa: BLE001
            pass
    return out


def main() -> int:
    ap = argparse.ArgumentParser(); ap.add_argument("--n", type=int, default=3); a = ap.parse_args()
    if not os.environ.get("YOUTUBE_API_KEY"):
        print("outlier_loop: YOUTUBE_API_KEY missing"); return 0
    import trend_scout, ref_intake
    trend_scout.NICHES = ANIM_NICHES
    done = json.loads(DONE.read_text()) if DONE.exists() else {}
    cands = [c for c in trend_scout.discover(21, 6) if (c["id"] not in done or (not done[c["id"]].get("ok") and done[c["id"]].get("tries", 9) < 3)) and c["views"] >= 20000][:a.n]
    new = 0
    for c in cands:
        with tempfile.TemporaryDirectory() as d:
            fr = thumbs(c["id"], Path(d))
            try:
                if len(fr) < 2:
                    raise RuntimeError("no thumbnails")
                ref_intake.analyse(c["id"], fr, f"title: {c['title']}; niche: {c['niche']}; {c['views']} views on a {c['subs']}-sub channel in {c['age_days']} days", c["url"])
                done[c["id"]] = {"outlier": c["outlier"], "views": c["views"], "title": c["title"], "niche": c["niche"], "ok": True}; new += 1
            except Exception as e:  # noqa: BLE001
                t = done.get(c["id"], {}).get("tries", 0) + 1
                if t < 3:                      # retry tomorrow (free tiers are flaky), then give up
                    done[c["id"]] = {"outlier": 0, "ok": False, "tries": t, "err": str(e)[:100]}
                else:
                    done[c["id"]] = {"outlier": 0, "ok": False, "tries": t, "err": str(e)[:100]}
    ok = sorted((k for k, v in done.items() if v.get("ok")), key=lambda k: -done[k]["outlier"])     # cap: drop the weakest outlier recipes
    for k in ok[MAX_REFS:]:
        (ROOT / "state" / "styles" / f"ref-{k}.json").unlink(missing_ok=True); done[k]["ok"] = False; done[k]["err"] = "pruned"
    DONE.write_text(json.dumps(done, indent=1))
    if new:
        import brain
        brain.log("outlier", f"{new} new outlier recipe(s)", "style: favour the fresh ref recipes", to="style")      # consumed by hf_panel.pick_style
    print(f"outlier_loop: {len(cands)} candidates, {new} new outlier recipes, {len(ok[:MAX_REFS])} kept")
    return 0 if new or not cands else 1


if __name__ == "__main__":
    raise SystemExit(main())
