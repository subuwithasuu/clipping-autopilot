"""Open one 'Weekly trends' GitHub issue per ISO week from the newest state/trends/*.md (owner gets the email)."""
import subprocess
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPO = "subuwithasuu/clipping-autopilot"
files = sorted(p for p in (ROOT / "state" / "trends").glob("20*.md"))
if not files:
    sys.exit(0)
wk = date.today().strftime("%G-W%V")
title = f"Weekly trends {wk}"
gh = lambda *a: subprocess.run(["gh", *a, "-R", REPO], capture_output=True, text=True).stdout  # noqa: E731
if title in gh("issue", "list", "--state", "all", "--search", f'"{title}" in:title', "--json", "title", "-q", ".[].title"):
    sys.exit(0)
gh("label", "create", "trends", "--color", "0E8A16")
body = files[-1].read_text()[:6000] + "\n\n_Auto-generated from YouTube Shorts data. Applied automatically to new clips (config/formats.yaml)._"
gh("issue", "create", "--title", title, "--body", body, "--label", "trends", "--assignee", "subuwithasuu")
print("opened", title)
