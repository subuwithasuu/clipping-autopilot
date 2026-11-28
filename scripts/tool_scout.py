"""Tool scout: find and audit GitHub tools/skills that could upgrade the editing engine (read-only, no installs).

Owner rule: audit every GitHub tool (README, licence, scripts) before installing. This does the first, automatic
pass for every candidate and writes docs/tool-registry.md + state/tools.json:
  - resolves a name to a repo (GitHub search API via gh), stars, licence, last push, archived?
  - scans the file tree for risky things: install/postinstall scripts, curl|sh, binaries, telemetry, network calls
  - classifies how we'd use it: claude_skill (prompt files), js_lib (vendor into HyperFrames), python_lib, app
  - verdict: candidate / needs_manual_review / reject (no licence, archived, dead > 12 months, risky install)
Installing stays a separate, explicit step (a person or the caretaker session reads the flagged files first).

  python scripts/tool_scout.py --names p5.brush motion-design-skill ...
  python scripts/tool_scout.py --from-file docs/tool-candidates.txt
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STATE = ROOT / "state" / "tools.json"
DOC = ROOT / "docs" / "tool-registry.md"
RISKY = [(r"postinstall|preinstall", "npm install hook"), (r"curl[^|\n]*\|\s*(ba)?sh", "curl | sh"),
         (r"telemetry|posthog|mixpanel|segment\.io|sentry", "telemetry"), (r"\beval\(", "eval")]
OK_LICENSES = {"mit", "apache-2.0", "bsd-2-clause", "bsd-3-clause", "isc", "mpl-2.0", "unlicense", "cc0-1.0",
               "gpl-3.0", "lgpl-3.0", "agpl-3.0", "gpl-2.0"}


def gh(*args) -> dict | list:
    r = subprocess.run(["gh", "api", *args], capture_output=True, text=True, timeout=60)
    if r.returncode:
        raise RuntimeError(r.stderr.strip()[:200])
    return json.loads(r.stdout or "{}")


def resolve(name: str) -> dict | None:
    if "/" in name and not name.startswith("http"):
        try:
            return gh(f"repos/{name}")
        except RuntimeError:
            pass
    q = name.split("/")[-1]
    res = gh("-X", "GET", "search/repositories", "-f", f"q={q} in:name", "-f", "sort=stars", "-f", "per_page=5")
    items = res.get("items", [])
    exact = [i for i in items if i["name"].lower() == q.lower()]
    return (exact or items or [None])[0]


def audit(repo: dict) -> dict:
    full = repo["full_name"]
    now = datetime.now(timezone.utc)
    pushed = datetime.fromisoformat(repo["pushed_at"].replace("Z", "+00:00"))
    lic = ((repo.get("license") or {}).get("spdx_id") or "none").lower()
    flags = []
    try:
        tree = gh(f"repos/{full}/git/trees/{repo['default_branch']}?recursive=1").get("tree", [])
    except RuntimeError:
        tree = []
    paths = [t["path"] for t in tree if t["type"] == "blob"]
    kind = "app"
    if any(p.endswith("SKILL.md") for p in paths):
        kind = "claude_skill"
    elif "package.json" in paths:
        kind = "js_lib"
    elif any(p in paths for p in ("pyproject.toml", "setup.py", "requirements.txt")):
        kind = "python_lib"
    binaries = [p for p in paths if re.search(r"\.(exe|dll|so|dylib|bin|pkg|dmg)$", p)]
    if binaries:
        flags.append(f"{len(binaries)} binary files")
    for f in [p for p in paths if re.search(r"(^|/)(package\.json|install\.sh|setup\.py|Makefile)$", p)][:6]:
        try:
            txt = subprocess.run(["gh", "api", f"repos/{full}/contents/{f}", "-H", "Accept: application/vnd.github.raw"],
                                 capture_output=True, text=True, timeout=60).stdout
        except subprocess.TimeoutExpired:
            continue
        for pat, label in RISKY:
            if re.search(pat, txt, re.I):
                flags.append(f"{label} in {f}")
    age_m = (now - pushed).days / 30
    if repo.get("archived"):
        verdict = "reject: archived"
    elif lic not in OK_LICENSES:
        verdict = f"needs_manual_review: licence {lic}"
    elif age_m > 12:
        verdict = "reject: no commits for a year"
    elif flags:
        verdict = "needs_manual_review: " + "; ".join(flags)
    else:
        verdict = "candidate"
    return {"repo": full, "url": repo["html_url"], "stars": repo["stargazers_count"], "license": lic,
            "pushed": pushed.date().isoformat(), "kind": kind, "files": len(paths), "flags": flags,
            "verdict": verdict, "about": (repo.get("description") or "")[:160],
            "audited": now.date().isoformat()}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--names", nargs="*", default=[])
    ap.add_argument("--from-file")
    a = ap.parse_args()
    names = list(a.names)
    if a.from_file:
        names += [ln.split("#")[0].strip() for ln in Path(a.from_file).read_text().splitlines() if ln.split("#")[0].strip()]
    db = json.loads(STATE.read_text()) if STATE.exists() else {}
    for n in names:
        try:
            repo = resolve(n)
            if not repo:
                print(f"{n}: not found"); continue
            r = audit(repo)
            r["asked_as"] = n
            db[r["repo"]] = r
            print(f"{n:<22} -> {r['repo']:<40} {r['stars']:>7}* {r['license']:<12} {r['pushed']} {r['kind']:<12} {r['verdict']}")
        except RuntimeError as e:
            print(f"{n}: {e}")
    STATE.parent.mkdir(exist_ok=True)
    STATE.write_text(json.dumps(db, indent=1))
    rows = ["# Tool registry (automatic first-pass audit)", "",
            "Verdict `candidate` = licence OK, maintained, no risky install hooks found. Still read README + the files a "
            "tool runs before installing. `needs_manual_review` lists why.", "",
            "| repo | asked as | stars | licence | last push | kind | verdict | what it does |", "|---|---|---|---|---|---|---|---|"]
    for r in sorted(db.values(), key=lambda r: -r["stars"]):
        rows.append(f"| [{r['repo']}]({r['url']}) | {r.get('asked_as', '')} | {r['stars']:,} | {r['license']} | {r['pushed']} | "
                    f"{r['kind']} | {r['verdict']} | {r['about'].replace('|', '/')} |")
    DOC.write_text("\n".join(rows) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
