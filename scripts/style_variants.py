"""Weekly: mix 2-3 recipes into a new house variant (styles.mix), tag it, and retire losers. style_ab.py scores variants like any recipe
(hf_panel.pick_style weights by lift) and marks winners `promoted` (n>=3, lift>=1.2). Retire a variant at n>=3 and lift<0.8; keep <=6 variants.
  python scripts/style_variants.py"""
import json
import random
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import styles  # noqa: E402

MAX_VARIANTS = 6


def main() -> int:
    sc = ROOT / "state" / "style_scores.json"
    scores = json.loads(sc.read_text()) if sc.exists() else {}
    for rid, v in scores.items():                      # retire proven losers
        f = ROOT / "state" / "styles" / f"{rid}.json"
        if rid.startswith(("house-", "ref-")) and v["n"] >= 3 and v["lift"] < 0.8 and f.exists():
            f.unlink(); print("retired", rid)
    r = styles.recipes()
    base = [i for i in r if not i.startswith("house-")]
    variants = sorted((i for i in r if i.startswith("house-")), key=lambda i: r[i].get("created", ""))
    while len(variants) >= MAX_VARIANTS:               # oldest un-promoted goes first
        old = next((i for i in variants if not r[i].get("promoted")), variants[0])
        (ROOT / "state" / "styles" / f"{old}.json").unlink(); variants.remove(old); print("dropped", old)
    top = sorted(base, key=lambda i: -scores.get(i, {}).get("lift", 1.0))[:6]    # lean on what already scores, but allow any
    ids = random.sample(top, 2) + random.sample([i for i in base if i not in top] or top, 1)
    p = styles.mix(ids)
    rec = json.loads(p.read_text())
    rec["variant_week"] = datetime.now(timezone.utc).strftime("%G-W%V"); rec["created"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    p.write_text(json.dumps(rec, indent=1))
    assert rec["colors"]["bg"] and rec["colors"]["accent"], "mix produced no colours"
    print("new variant", rec["id"], "from", ids)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
