"""Weekly review without Claude: collect facts (health, open needs-you issues, diagnosis, queues, 7-day views, hook-style/beat stats,
production counters), let a free LLM (pick_moments.ask tier chain) write a short plain-English review, and open ONE needs-you issue
'Weekly review <ISO week>'. No LLM available -> the raw facts are the issue body. Runs in GitHub Actions (weekly-review.yml)."""
import csv
import json
import os
import subprocess
import sys
from collections import defaultdict
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "pipeline"))
REPO = os.environ.get("GITHUB_REPOSITORY", "subuwithasuu/clipping-autopilot")


def gh(*a) -> str:
    return subprocess.run(["gh", *a, "-R", REPO], capture_output=True, text=True).stdout


def jl(p, d=None):
    try:
        return json.loads((ROOT / p).read_text())
    except (OSError, ValueError):
        return d


def facts() -> str:
    out = []
    h = jl("state/health.json", {})
    out.append(f"HEALTH ok={h.get('ok')} checked={h.get('checked')}: " + "; ".join(f"{i.get('title')}" for i in h.get("issues", [])) )
    iss = json.loads(gh("issue", "list", "--label", "needs-you", "--state", "open", "--json", "number,title") or "[]")
    out.append("OPEN needs-you ISSUES: " + ("; ".join(f"#{i['number']} {i['title']}" for i in iss) or "none"))
    dg = ROOT / "state" / "diagnosis.md"
    out.append("DIAGNOSIS:\n" + (dg.read_text()[:1500] if dg.exists() else "(none)"))
    pq, gq = jl("state/post_queue.json", []), jl("state/growth_queue.json", [])
    st = defaultdict(int)
    for c in (pq if isinstance(pq, list) else pq.get("clips", [])):
        st[c.get("status", "?")] += 1
    out.append(f"POST QUEUE by status: {dict(st)}; growth queue items: {len(gq) if hasattr(gq, '__len__') else '?'}")
    cut = datetime.now(timezone.utc) - timedelta(days=7)
    best, n_new = {}, set()
    try:
        for r in csv.DictReader(open(ROOT / "state" / "metrics.csv")):
            best[(r["clip_id"], r["platform"])] = max(best.get((r["clip_id"], r["platform"]), 0), int(r["views"] or 0))
    except OSError:
        pass
    top = sorted(best.items(), key=lambda kv: -kv[1])[:6]
    out.append("TOP CLIP VIEWS (all time): " + ", ".join(f"{k[0]}/{k[1]}={v}" for k, v in top))
    prod = jl("state/production.json", {})
    out.append("PRODUCTION: " + "; ".join(f"{c}: {sum(s.get('clips_made', 0) for s in (v.get('sources') or {}).values())} clips, "
               f"{sum(1 for s in (v.get('sources') or {}).values() if s.get('status') == 'exhausted')} sources exhausted"
               for c, v in prod.items() if isinstance(v, dict)))
    for f in ("state/learnings.md", "state/report.md", "state/visual_review.md"):
        p = ROOT / f
        if p.exists():
            out.append(f"{f}:\n{p.read_text()[:1200]}")
    for f in ("state/beat_weights.json", "state/beat_scores.json", "state/look_weights.json", "state/sound_weights.json"):
        d = jl(f)
        if d:
            out.append(f"{f}: {json.dumps(d)[:500]}")
    au = jl("state/audience.json")
    if au:
        out.append("YOUTUBE US AUDIENCE SHARE (target 40% for Perplexity), recent: " + ", ".join(f"{x['day']}={x['us_pct']}%" for x in au[-8:]))
    return "\n\n".join(out)


def main() -> int:
    wk = date.today().strftime("%G-W%V")
    title = f"[Clipping] Weekly review {wk}"
    if title in gh("issue", "list", "--state", "all", "--search", f'"{title}" in:title', "--json", "title", "-q", ".[].title"):
        print("already opened", title); return 0
    f = facts()
    body = ""
    try:
        from pick_moments import ask
        schema = {"type": "OBJECT", "properties": {"review": {"type": "STRING"}}, "required": ["review"]}
        body = ask(None, "You review a clipping-account autopilot for its owner. From the FACTS write a plain-English weekly review, "
                         "max 200 words, markdown: 1) what worked 2) what is stuck or failing 3) the 3 most useful things to change next "
                         "(which hook style / beat / campaign to favour, what to fix). Only use the facts; say 'not enough data' where it is.\n\n"
                         "FACTS:\n" + f[:9000], schema).get("review", "")
    except (Exception, SystemExit) as e:  # noqa: BLE001 - no free LLM: facts alone are still useful
        print("LLM unavailable:", str(e)[:100])
    body = (body or "_LLM unavailable this week; raw facts below._") + "\n\n<details><summary>Facts</summary>\n\n```\n" + f[:12000] + "\n```\n</details>"
    gh("label", "create", "needs-you", "--color", "D93F0B")
    gh("issue", "create", "--title", title, "--body", body[:60000], "--label", "needs-you", "--assignee", "subuwithasuu")
    print("opened", title)
    return 0


if __name__ == "__main__":
    sys.exit(main())
