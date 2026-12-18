"""Posted links vs Content Rewards submissions (local data only, no browser): list every posted link never submitted or whose submit failed.
Sources: state/metrics.csv (posted links), state/submit_queue.json (submit status per platform). Writes state/submission_audit.json + .md; prints count."""
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def audit() -> list[dict]:
    q = json.loads((ROOT / "state" / "submit_queue.json").read_text())
    sub, err = {}, {}
    for x in q:
        for p, u in x["links"].items():
            if x.get("status") == "expired":          # past the 30-min window: unrecoverable, not actionable
                sub[u] = "expired"; continue
            st = str((x.get("submitted") or {}).get(p, ""))
            (err if st.startswith("error") or not st else sub)[u] = st[:60]
    seen, out = set(), []
    for r in csv.DictReader(open(ROOT / "state" / "metrics.csv")):
        u = r["url"]
        if r["campaign"].startswith("_") or u in seen:
            continue
        seen.add(u)
        if u in sub:
            continue
        out.append({"campaign": r["campaign"], "clip": r["clip_id"], "platform": r["platform"], "url": u, "why": (err.get(u) or "never queued for submit").replace("\n", " ")[:50]})
    return out


if __name__ == "__main__":
    miss = audit()
    (ROOT / "state" / "submission_audit.json").write_text(json.dumps(miss, indent=1))
    (ROOT / "state" / "submission_audit.md").write_text("# Posted but not submitted\n\n" + "\n".join(f"- {m['campaign']}/{m['clip']} {m['platform']}: {m['why']} {m['url']}" for m in miss) + "\n")
    print(len(miss), "unsubmitted posted links")
