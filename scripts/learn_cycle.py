"""One cycle of the standing learning loop (cloud, daily, free models, no Claude). The pieces already run on their own schedules (outlier-search.yml new reels, Mac helper
ref_fetch + ref_analyse for listed links, playbook.yml bible + catalogue, grow.yml builds ONE queued missing technique per run, growth-reel.yml renders + scores vs the bible,
style_ab.py keeps/drops by score). This script closes the loop: it measures the cycle, keeps only what raised the score, and records evidence.
  - reels studied total + new since the last cycle, recipes, catalogue size, queued techniques vs built beats
  - animation score mean over the last 7 days vs the previous 7 (state/anim_scores.json): `improving` / `flat` / `worse`
  - a style/variant with n>=3 scores whose lift < 0.8 is retired by style_variants; here: if the mean got WORSE two cycles running, the newest house variant is removed (revert)
  -> appends to state/learn_cycles.json and state/learn_cycles.md
  python scripts/learn_cycle.py"""
import json
import statistics as st
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def load(p, d):
    f = ROOT / p
    return json.loads(f.read_text()) if f.exists() else d


def main() -> int:
    now = datetime.now(timezone.utc)
    sc = load("state/anim_scores.json", [])
    at = lambda x: datetime.fromisoformat(x["at"]).replace(tzinfo=timezone.utc)      # noqa: E731
    last7 = [x["total"] for x in sc if now - at(x) <= timedelta(days=7)]
    prev7 = [x["total"] for x in sc if timedelta(days=7) < now - at(x) <= timedelta(days=14)]
    m1, m0 = (round(st.mean(last7), 2) if last7 else None), (round(st.mean(prev7), 2) if prev7 else None)
    trend = "no data" if m1 is None else "first window" if m0 is None else "improving" if m1 > m0 + 0.2 else "worse" if m1 < m0 - 0.2 else "flat"
    bible = load("state/style_bible.json", {})
    ideas = load("state/animation_ideas.json", [])
    beats = {f.stem for f in (ROOT / "pipeline" / "custom_beats").glob("*.json") if "__" not in f.stem}
    queued = [i["format_name"] for i in ideas if i.get("source") in ("bible_techniques", "beat_needs") and i["format_name"] not in beats]
    hist = load("state/learn_cycles.json", [])
    cyc = {"at": now.isoformat(timespec="minutes"), "reels_studied": bible.get("reels_studied"), "new_reels": (bible.get("reels_studied") or 0) - (hist[-1].get("reels_studied") or 0 if hist else 0),
           "catalogue": len(bible.get("technique_catalogue", [])), "rules": len(bible.get("rules", [])), "beats_built": len(beats), "techniques_queued": queued[:6],
           "score_mean_7d": m1, "score_mean_prev_7d": m0, "scored_reels_7d": len(last7), "trend": trend, "reverted": ""}
    nref = len(list((ROOT / "state" / "styles").glob("ref-*.json"))); nidea = len(ideas)
    try:
        ntopic = len(load("state/topics.json", []))
    except Exception:  # noqa: BLE001
        ntopic = 0
    rk = sorted((ROOT / "state" / "campaigns").glob("ranking-*.md"))
    cyc.update({"recipes": nref, "new_recipes": nref - (hist[-1].get("recipes", nref) if hist else nref), "ideas": nidea, "new_ideas": nidea - (hist[-1].get("ideas", nidea) if hist else nidea),
                "topics": ntopic, "campaign_ranking": rk[-1].stem.replace("ranking-", "") if rk else "none"})
    if trend == "worse" and hist and hist[-1].get("trend") == "worse":        # worse twice in a row: drop the newest house variant (the last experiment we added)
        hv = sorted((ROOT / "state" / "styles").glob("house-*.json"), key=lambda f: f.stat().st_mtime)
        if hv:
            cyc["reverted"] = hv[-1].stem; hv[-1].unlink()
    (ROOT / "state" / "learn_cycles.json").write_text(json.dumps((hist + [cyc])[-60:], indent=1))
    line = (f"- {cyc['at']}: studied {cyc['reels_studied']} reels (+{cyc['new_reels']}), catalogue {cyc['catalogue']}, beats {cyc['beats_built']} (queued {len(queued)}), "
            f"discoveries: +{cyc['new_recipes']} recipes (total {nref}), +{cyc['new_ideas']} animation ideas, {ntopic} trend topics, campaign ranking {cyc['campaign_ranking']}; "
            f"score 7d {m1} vs prev {m0} -> {trend}{', reverted ' + cyc['reverted'] if cyc['reverted'] else ''}")
    md = ROOT / "state" / "learn_cycles.md"
    md.write_text((md.read_text() if md.exists() else "# Learning loop cycles (auto)\n\n") + line + "\n")
    print(line)
    import os
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        open(os.environ["GITHUB_STEP_SUMMARY"], "a").write(line + "\n\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
