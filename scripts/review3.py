#!/usr/bin/env python3
"""Every 3 days, no Claude: compare the weakest and strongest recent reels by retention (state/metrics.csv: avg_watch_ms, reach, views),
let the free vision model judge frames of each (camera size, movement, text, pace, hook visibility), write likely reasons to
state/diagnosis.md and actionable rules to state/review_rules.md (pick_moments.py reads it). Opens ONE needs-you issue only if the model
calls the problem systematic. Soft-fails on LLM trouble."""
from __future__ import annotations

import csv
import json
import os
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "pipeline"))
sys.path.insert(0, str(ROOT / "scripts"))
from vlm import ask_vision  # noqa: E402

K = 3
FRAMES = (0.05, 1, 3, 6, 10)
Q = ("Frames (0 s, 1 s, 3 s, 6 s, 10 s) of one vertical reel. Its retention: {m}. Judge as a strict short-form editor: camera size/framing, movement "
     "(is anything changing every 2-3 s?), on-screen text (size, readability, overlap), pace, and whether the hook is visible in frame 0-1 s. "
     "Max 5 short lines, concrete only.")


def latest() -> list[dict]:
    best: dict[str, dict] = {}
    for r in csv.DictReader(open(ROOT / "state" / "metrics.csv", encoding="utf-8")):
        if r["platform"] != "instagram":
            continue
        x = json.loads(r.get("extra") or "{}")
        views, watch = float(r["views"] or 0), float(x.get("avg_watch_ms") or 0)
        if watch and views:
            best[r["clip_id"]] = {"id": r["clip_id"], "campaign": r["campaign"], "views": views, "reach": x.get("reach", 0), "watch_s": watch / 1000,
                                  "hours": float(r["hours_since_post"] or 0)}
    return list(best.values())


def frames(mp4: Path, d: Path, tag: str) -> list[Path]:
    out = []
    for i, t in enumerate(FRAMES):
        f = d / f"{tag}_{i}.jpg"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", str(mp4), "-frames:v", "1", "-vf", "scale=360:-1", "-q:v", "6", str(f)])
        if f.exists():
            out.append(f)
    return out


def judge(c: dict, d: Path) -> str:
    mp4 = d / f"{c['id']}.mp4"
    subprocess.run(["gh", "release", "download", "clips", "--pattern", f"{c['id']}.mp4", "--dir", str(d), "--clobber"], capture_output=True)
    if not mp4.exists():
        return "(file not in release clips)"
    return ask_vision(Q.format(m=f"avg watch {c['watch_s']:.1f}s, {c['views']:.0f} views after {c['hours']:.0f} h"), frames(mp4, d, c["id"]), 400)


def main() -> int:
    rows = sorted(latest(), key=lambda c: c["watch_s"])
    if len(rows) < 2:
        print("review3: need 2+ clips with retention data"); return 0
    k = min(K, len(rows) // 2)
    weak, strong = rows[:k], rows[-k:]
    notes = {"weak": [], "strong": []}
    with tempfile.TemporaryDirectory() as td:
        try:
            for grp, cs in (("weak", weak), ("strong", strong)):
                for c in cs:
                    notes[grp].append((c, judge(c, Path(td))))
        except RuntimeError as e:
            print(f"skipped: {e}"); return 0 if os.environ.get("LLM_SOFT_FAIL") else 1
    body = "\n".join(f"### {g.upper()} {c['id']} ({c['watch_s']:.1f}s watch, {c['views']:.0f} views)\n{t}\n" for g in notes for c, t in notes[g])
    try:
        summary = ask_vision("Weak reels vs strong reels, judged below. Write (1) LIKELY REASONS the weak ones lose viewers, max 3 lines; (2) RULES: up to 4 imperative "
                             "one-line rules for our editor/hook writer, each starting with '- '; (3) last line exactly 'SYSTEMATIC: yes' or 'SYSTEMATIC: no' "
                             f"(yes only if ALL weak reels share one clear defect).\n\n{body}", [], 500)
    except RuntimeError as e:
        print(f"skipped: {e}"); return 0 if os.environ.get("LLM_SOFT_FAIL") else 1
    day = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    with open(ROOT / "state" / "diagnosis.md", "a", encoding="utf-8") as f:
        f.write(f"\n\n# 3-day visual review {day}\n\n{body}\n## Likely reasons + rules\n{summary}\n")
    rules = [ln for ln in summary.splitlines() if ln.startswith("- ")][:4]
    if rules:
        (ROOT / "state" / "review_rules.md").write_text(f"# Rules from the 3-day visual review ({day}); apply when picking and writing hooks\n" + "\n".join(rules) + "\n")
    if "SYSTEMATIC: yes" in summary:
        subprocess.run(["gh", "issue", "create", "--title", f"[Clipping] Reels share one visual defect ({day})", "--label", "needs-you", "--assignee", "subuwithasuu",
                        "--body", f"{summary[:900]}\n\nDetails: state/diagnosis.md\n\nalert-id: review3-{day}"], cwd=ROOT)
    import brain
    brain.close("diagnose")
    brain.log("diagnose", f"{len(weak)} weak / {len(strong)} strong reels judged; {len(rules)} rule(s)", "picker + hook writer read state/review_rules.md", to="produce")
    print(f"review3: {len(weak)} weak / {len(strong)} strong judged; rules={len(rules)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
