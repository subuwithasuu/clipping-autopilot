#!/usr/bin/env python3
"""Why are we not getting views? Rule-based diagnosis from real metrics -> state/diagnosis.md (weekly, in learn.yml). No LLM, no quota.

Per posted clip and platform (latest metrics row): distribution (views, reach), retention (avg watch / clip length), engagement, platform gap,
posting hour vs the US-evening window, then account-level causes. Every finding names its evidence and one concrete experiment."""
from __future__ import annotations

import csv
import json
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
S = ROOT / "state"
RIVAL_VIEWS = (3700, 32000)          # docs/competitor-benchmark.md: rival clips in our campaigns, last 30 days


def load_csv(p: Path) -> list[dict]:
    return list(csv.DictReader(open(p, encoding="utf-8"))) if p.exists() else []


def main() -> int:
    rows = load_csv(S / "metrics.csv")
    scores = {r["clip_id"]: r for r in load_csv(S / "clip_scores.csv")}
    latest: dict = {}
    for r in rows:
        latest[(r["clip_id"], r["platform"])] = r          # later rows overwrite earlier ones
    out, per_clip = [], defaultdict(list)
    for (cid, plat), r in sorted(latest.items()):
        v, h = float(r["views"] or 0), float(r["hours_since_post"] or 0)
        extra = json.loads(r["extra"] or "{}") if r["extra"].startswith("{") else {}
        length = float(scores.get(cid, {}).get("length_s") or 0)
        reach, watch = extra.get("reach"), extra.get("avg_watch_ms")
        f = []
        if h >= 24 and v < RIVAL_VIEWS[0] / 10:
            f.append(f"distribution: {v:.0f} views after {h:.0f} h (rivals in the same campaigns: {RIVAL_VIEWS[0]:,}-{RIVAL_VIEWS[1]:,}). "
                     "The platform barely tested it on strangers.")
        if watch and length:
            ret = watch / 1000 / length
            if ret < 0.3:
                f.append(f"retention: avg watch {watch / 1000:.1f}s of {length:.0f}s = {ret:.0%}. Viewers leave early: hook or pacing. "
                         "Try 15-22 s clips with a stake in the first 2 s.")
        if plat == "facebook" and v <= 5 and h >= 12:
            f.append("facebook: Reel got ~0 distribution: new Page, no followers; Reels need a few days of consistent posting.")
        if v >= 30 and int(r["likes"] or 0) + int(r["comments"] or 0) + int(r["shares"] or 0) == 0:
            f.append("engagement: 0 likes/comments/shares: nothing makes people react. Add a question or a clear opinion on screen; end on a punchline.")
        for x in f:
            per_clip[cid].append(f"[{plat}] {x}")
    # posting time (US evening = 23:30-03:30 UTC)
    late = []
    for cid, sc in scores.items():
        try:
            t = datetime.fromisoformat(sc["posted_at"].replace("Z", "+00:00")).astimezone(timezone.utc)
        except (KeyError, ValueError):
            continue
        mins = t.hour * 60 + t.minute
        if not (mins >= 23 * 60 + 30 or mins <= 3 * 60 + 30):
            late.append(f"{cid} posted {t:%H:%M} UTC (US prime time is 23:30-03:30 UTC)")
    lines = [f"# Why not more views? (auto, {datetime.now(timezone.utc):%Y-%m-%d %H:%M}Z)", "",
             f"Clips measured: {len({c for c, _ in latest})}. Evidence is thin (few clips): treat as hypotheses.", ""]
    for cid, fs in per_clip.items():
        lines += [f"## {cid}", *[f"- {x}" for x in fs], ""]
    if late:
        lines += ["## Posting time", *[f"- {x}" for x in late], ""]
    lines += ["## Account-level causes to test", "",
              "- New accounts with no followers get tiny test audiences; growth comes from consistency (one clip a day) before any single clip breaks out.",
              "- Unconfirmed (April 2026 report): Instagram stops recommending accounts that mostly repost others' work. Each clip needs our own framing: "
              "headline bar, original captions, graphics, a hook line we write. Keep >= 40% of the picture ours (graphics, annotations, cuts).",
              f"- Volume: only {len({c for c, _ in latest})} clip(s) ever posted. Rivals post daily; the Mac was asleep Nov 29-Dec 3. One clip a day is the first fix.",
              "", "## Experiments to run (suggestions, state/experiments.json)", ""]
    exp = ["15-22 s clips only for 7 days", "headline_bar look + face on frame 0 for every clip (now default)",
           "post one clip per day at 00:30 UTC, same time daily (check state/post_queue.json is not stuck)", "end every clip on a question or bold claim (comments)"]
    lines += [f"- {e}" for e in exp]
    (S / "diagnosis.md").write_text("\n".join(lines) + "\n")
    (S / "experiments.json").write_text(json.dumps({"updated": datetime.now(timezone.utc).isoformat(timespec="minutes"), "experiments": exp}, indent=1))
    print("\n".join(lines[:40]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
