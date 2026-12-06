#!/usr/bin/env python3
"""Early signals (no Claude): learn from retention at 6-48 h instead of waiting for final views.
Per Instagram clip: watch_ratio = avg_watch_ms / clip length, views/hour. Writes state/early_signals.json, nudges look weights
(state/look_weights.json, +-10 % per run, bounded 0.5-2.0) toward looks whose clips hold viewers longer, and logs to the brain."""
from __future__ import annotations

import csv
import json
import statistics
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import brain  # noqa: E402


def main() -> int:
    todo = brain.open_actions("early_signals")      # the publish stage said what to measure
    print(f"brain: {len(todo)} open action(s) from publish")
    brain.close("early_signals")
    attrs = {}
    for f in ("post_queue.json", "draft_queue.json"):
        p = ROOT / "state" / f
        for x in (json.loads(p.read_text()) if p.exists() else []):
            attrs[x["id"]] = x
    best = {}
    for r in csv.DictReader(open(ROOT / "state" / "metrics.csv", encoding="utf-8")):
        if r["platform"] != "instagram":
            continue
        h = float(r["hours_since_post"] or 0)
        x = json.loads(r.get("extra") or "{}")
        a = attrs.get(r["clip_id"], {})
        try:
            length = (float(a.get("end") or 0) - float(a.get("start") or 0)) or 38
        except ValueError:
            length = 38
        if 6 <= h <= 48 and x.get("avg_watch_ms"):
            best[r["clip_id"]] = {"hours": h, "watch_ratio": round(x["avg_watch_ms"] / 1000 / length, 3), "views_per_h": round(float(r["views"] or 0) / h, 2),
                                  "look": a.get("look", ""), "hook_style": a.get("hook_style", ""), "formula": a.get("formula", ""), "length": round(length)}
    (ROOT / "state" / "early_signals.json").write_text(json.dumps(best, indent=1))
    if len(best) < 3:
        brain.log("early_signals", f"{len(best)} clip(s) with 6-48 h retention: too few to adjust", "wait for more clips", to="early_signals"); return 0
    med = statistics.median(v["watch_ratio"] for v in best.values())
    by = defaultdict(list)
    for v in best.values():
        if v["look"]:
            by[v["look"]].append(v["watch_ratio"] - med)
    byf = defaultdict(list)
    for v in best.values():
        if v.get("formula"):
            byf[v["formula"]].append(v["watch_ratio"])
    if byf:                                           # hook formulas that hold viewers longer get a higher weight (read by pick_moments.formulas_text)
        fw = {f: round(min(2.0, max(0.5, statistics.mean(r) / med)), 2) for f, r in byf.items()}
        (ROOT / "state" / "formula_weights.json").write_text(json.dumps(fw, indent=1))
    wf = ROOT / "state" / "look_weights.json"
    w = json.loads(wf.read_text()) if wf.exists() else {}
    changed = {}
    for look, d in by.items():
        for camp in w:                                    # look_weights.json: {campaign: {look: weight}}
            if look in w[camp]:
                w[camp][look] = round(min(2.0, max(0.5, w[camp][look] * (1.1 if statistics.mean(d) > 0 else 0.9))), 3)
                changed[look] = w[camp][look]
    wf.write_text(json.dumps(w, indent=1))
    brain.log("early_signals", f"{len(best)} clips, median watch {med:.0%}; looks nudged {changed}", "diagnose weak clips (review3) and tell the picker", to="diagnose")
    print(f"early_signals: {len(best)} clips, median watch ratio {med:.2f}, nudged {changed}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
