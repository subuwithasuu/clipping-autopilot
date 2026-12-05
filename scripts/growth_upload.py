#!/usr/bin/env python3
"""Make growth Reels readable from the cloud/ARM: upload each ready growth reel to release `growth` and mark the queue item uploaded
(+ caption text), so post_next.py --growth-only (or the ARM) no longer needs the Mac's disk. Idempotent; run after growth_reel.py."""
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPO = "subuwithasuu/clipping-autopilot"
Q = ROOT / "state" / "growth_queue.json"


def main() -> int:
    q = json.loads(Q.read_text()) if Q.exists() else []
    if subprocess.run(["gh", "release", "view", "growth", "-R", REPO], capture_output=True).returncode:
        subprocess.run(["gh", "release", "create", "growth", "-R", REPO, "--title", "growth", "--notes", "growth reels", "--prerelease"], capture_output=True)
    n = 0
    for x in q:
        f = Path(x["file"])
        if x.get("status") != "ready" or x.get("uploaded") or not f.exists():
            continue
        wd = ROOT / "work" / "release"; wd.mkdir(parents=True, exist_ok=True)
        mp4 = wd / f"{x['id']}.mp4"
        shutil.copy(f, mp4)
        cap = Path(x.get("caption_file", ""))
        x["caption"] = cap.read_text() if cap.exists() else x.get("hook", "")
        (wd / f"{x['id']}.txt").write_text(x["caption"])
        r = subprocess.run(["gh", "release", "upload", "growth", str(mp4), str(wd / f"{x['id']}.txt"), "-R", REPO, "--clobber"], capture_output=True, text=True)
        if r.returncode == 0:
            x["uploaded"] = True; n += 1
        else:
            print(f"upload failed {x['id']}: {r.stderr[-120:]}")
    Q.write_text(json.dumps(q, indent=1))
    print(f"growth_upload: {n} reel(s) uploaded")
    return 0


if __name__ == "__main__":
    sys.exit(main())
