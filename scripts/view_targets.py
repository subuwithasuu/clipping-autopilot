"""View targets: latest views per posted item vs target (growth 20k, clips 100k), 24 h / 72 h snapshots, one data-based diagnosis -> state/view_targets.json + state/view_diagnosis.md.
Diagnosis uses only recorded data (hours, platform, views, reach, avg watch); one suggested lever per run, tested one variable at a time."""
import csv
import json
import statistics as st
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TARGET = {"growth": 20000, "clip": 100000}
rows = list(csv.DictReader(open(ROOT / "state" / "metrics.csv")))
items = defaultdict(list)
for r in rows:
    items[(r["campaign"], r["clip_id"], r["platform"])].append(r)
out = []
for (camp, cid, plat), rs in items.items():
    f = lambda r: (float(r["hours_since_post"] or 0), int(float(r["views"] or 0)))   # noqa: E731
    pts = sorted(f(r) for r in rs)
    at = lambda h: next((v for hh, v in reversed(pts) if hh <= h + 6), None)         # noqa: E731
    ex = json.loads(rs[-1].get("extra") or "{}")
    kind = "growth" if "growth" in camp else "clip"
    out.append({"camp": camp, "clip": cid, "platform": plat, "kind": kind, "latest": pts[-1][1], "h": pts[-1][0], "v24": at(24), "v72": at(72),
                "reach": ex.get("reach"), "avg_watch_ms": ex.get("avg_watch_ms"), "target": TARGET[kind]})
by = defaultdict(list)
for o in out:
    by[(o["kind"], o["platform"])].append(o["latest"])
med = {f"{k[0]}/{k[1]}": int(st.median(v)) for k, v in by.items()}
lines = [f"# View diagnosis {datetime.now(timezone.utc):%Y-%m-%d} (auto, data only)", "", "Median latest views vs target:"]
for k, v in sorted(med.items()):
    t = TARGET[k.split("/")[0]]
    lines.append(f"- {k}: median {v} / target {t} ({100 * v / t:.1f}%)")
tot = defaultdict(list)
for o in out:
    tot[o["platform"]].append(o["latest"])
lead = sorted(((int(st.median(v)), sum(v), k, len(v)) for k, v in tot.items()), reverse=True)
lines += ["", "Platform lead (median/total views, n): " + "; ".join(f"{k} {m}/{t} (n={n})" for m, t, k, n in lead)]
best = sorted(out, key=lambda o: -o["latest"])[:3]
lines += ["", "Best 3: " + "; ".join(f"{o['camp']}/{o['clip']}/{o['platform']} {o['latest']} views @{o['h']:.0f}h" for o in best)]
low_reach = [o for o in out if o["reach"] is not None and o["latest"] and o["reach"] / max(o["latest"], 1) < 0.5]
w = [o["avg_watch_ms"] for o in out if o["avg_watch_ms"]]
lever = "distribution: most posts stop at 100-250 views = fresh-account test pool; first lever = posting slot (17:00-21:00 IST) + niche consistency, test ONE slot change per week" \
    if med and max(med.values()) < 1000 else "content: reach exists, optimise hook retention (avg watch vs length)"
lines += ["", f"Avg watch median {int(st.median(w)) if w else 'n/a'} ms; posts with reach<50% of views: {len(low_reach)}", f"Biggest lever (one cause, one change): {lever}",
          "Baseline note (owner, 2026-12-10): scalemindsetdaily YouTube shows boxabl clips at 520-686 views, 5-100 on others: boxabl on YT is the best-known own baseline.",
          "Rule: never fake views, no bots, no duplicate-detection evasion; one variable per A/B slot."]
(ROOT / "state" / "view_diagnosis.md").write_text("\n".join(lines) + "\n")
(ROOT / "state" / "view_targets.json").write_text(json.dumps({"median": med, "items": out[-60:], "lever": lever}, indent=1))
print("\n".join(lines[:8]))
