"""Back-test: score the N most recent growth reels (free VLM, vs the outlier playbook) and compare reels built BEFORE the playbook existed with those built AFTER
(state/playbook_since.txt = first playbook time). Records state/playbook_backtest.json. Reels come from the `growth` release. No Claude.
  python scripts/playbook_backtest.py [--n 4]"""
import argparse
import json
import re
import statistics
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "pipeline")); sys.path.insert(0, str(ROOT / "scripts"))


def main() -> int:
    ap = argparse.ArgumentParser(); ap.add_argument("--n", type=int, default=4); a = ap.parse_args()
    import anim_score
    since_f = ROOT / "state" / "playbook_since.txt"
    if not since_f.exists():
        since_f.write_text(datetime.now(timezone.utc).strftime("%Y%m%d-%H%M"))
    since = since_f.read_text().strip()
    names = sorted(x for x in subprocess.run(["gh", "release", "view", "growth", "--json", "assets", "-q", ".assets[].name"], capture_output=True, text=True).stdout.split() if x.endswith(".mp4"))
    d = ROOT / "work" / "backtest"; d.mkdir(parents=True, exist_ok=True)
    res = []
    for nm in names[-a.n:]:
        subprocess.run(["gh", "release", "download", "growth", "--pattern", nm, "--dir", str(d), "--clobber"], capture_output=True)
        try:
            q = json.loads((ROOT / "state" / "growth_queue.json").read_text()) if (ROOT / "state" / "growth_queue.json").exists() else []
            sty = next((x.get("style", "") for x in q if x.get("id") == nm[:-4]), "")
            sc = anim_score.score(str(d / nm), "" if sty == "none" else sty, nm[:-4])
            stamp = re.search(r"(\d{8}-\d{4})", nm).group(1)
            res.append({"reel": nm, "phase": "after" if stamp > since else "before", "total": sc["total"], "weakest": min(("motion", "legibility", "composition", "polish"), key=sc.get), "fix": sc["fix"]})
            print("scored", nm, sc["total"])
        except Exception as e:  # noqa: BLE001
            print("skipped", nm, str(e)[:120])
    mean = lambda ph: round(statistics.mean(x["total"] for x in res if x["phase"] == ph), 2) if any(x["phase"] == ph for x in res) else None      # noqa: E731
    out = {"at": datetime.now(timezone.utc).isoformat(timespec="minutes"), "playbook_since": since, "reels": res, "mean_before": mean("before"), "mean_after": mean("after")}
    hist = json.loads((ROOT / "state" / "playbook_backtest.json").read_text()) if (ROOT / "state" / "playbook_backtest.json").exists() else []
    (ROOT / "state" / "playbook_backtest.json").write_text(json.dumps((hist + [out])[-30:], indent=1))
    line = f"playbook back-test: scored {len(res)} reel(s); mean before playbook {out['mean_before']}, after {out['mean_after']}"
    print(line)
    import os
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        open(os.environ["GITHUB_STEP_SUMMARY"], "a").write(line + "\n\n" + "\n".join(f"- {x['reel']} {x['phase']} {x['total']}/10 weakest {x['weakest']}: {x['fix']}" for x in res) + "\n")
    return 0 if res else 1


if __name__ == "__main__":
    raise SystemExit(main())
