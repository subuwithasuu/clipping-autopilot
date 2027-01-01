#!/usr/bin/env python3
"""Puts finished films into the posting line in the order given, nine at a time, and makes sure each one is complete on GitHub, where the server takes it.
  python scripts/line_up.py ID ID ...     (films in work/recipes, orders in campaigns/*/reels; look at every film first: scripts/look_reels.sh)
A reel that is in the line already is left alone, so the same command can simply be given again after an error."""
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from post_next import REPO  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
Q = ROOT / "state" / "post_queue.json"


def line() -> dict:
    return {x["id"]: x for f in (Q, Q.with_name("draft_queue.json")) for x in json.loads(f.read_text())}


def main(ids: list[str]) -> int:
    new = [i for i in ids if i not in line()]
    for k in range(0, len(new), 9):
        r = subprocess.run([sys.executable, "scripts/owner_yes.py", "add", *new[k:k + 9]], cwd=ROOT, capture_output=True, text=True); print(r.returncode, (r.stdout + r.stderr).strip()[-400:], flush=True)
    size = lambda: {a["name"]: a["size"] for a in json.loads(subprocess.run(["gh", "release", "view", "clips", "-R", REPO, "--json", "assets"], capture_output=True, text=True, check=True).stdout)["assets"]}
    short = lambda: [i for i in ids if (f := ROOT / "work" / "recipes" / f"{i}.mp4").exists() and size_.get(f.name) != f.stat().st_size]
    for _ in range(3):
        size_ = size(); bad = short()
        for i in bad:
            subprocess.run(["gh", "release", "upload", "clips", f"work/recipes/{i}.mp4", "--clobber", "-R", REPO], cwd=ROOT)
        if not bad:
            break
    gone = [i for i in ids if i not in line()]; print(f"{len(ids) - len(gone)} of {len(ids)} in the line; not complete on GitHub: {bad or 'none'}; missing: {gone or 'none'}")
    return 1 if gone or bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
