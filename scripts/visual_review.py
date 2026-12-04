#!/usr/bin/env python3
"""Daily self-review of how our clips LOOK: 6 frames of the newest clip(s) -> free vision model (OpenRouter gemma-4) -> concrete defects
-> state/visual_review.md (read by humans/agents) and, when it finds real defects, a lesson in docs/MISTAKES.md.
  python scripts/visual_review.py [clip.mp4 ...]     default: newest 2 clips in work/ or campaigns/*/clips/
Needs OPENROUTER_API_KEY and ffmpeg. Free tier; one call per clip."""
from __future__ import annotations

import base64
import json
import os
import subprocess
import sys
import tempfile
import urllib.request
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "pipeline"))
from dotenv import load_dotenv  # noqa: E402

load_dotenv(ROOT / ".env")
MODEL = os.environ.get("VISION_MODEL", "google/gemma-4-31b-it:free")   # Groq has no vision model now; OpenRouter free gemma-4 does
CHECK = ("These are 6 frames (0 s, 1 s, 3 s, 6 s, 10 s, end) of one vertical short video. Judge like a strict viral-video editor. "
         "List ONLY concrete visual defects you can see, each as 'frame N: problem' (text overlapping a face or other text, unreadable or tiny "
         "text, empty/dark frame 0 with no person, cropped heads, graphics outside the safe area, ugly or generic boxes, low contrast). "
         "Then one line 'BEST IDEA:' for the single change that would make it look more premium. Max 8 lines. If it looks good say 'NO DEFECTS'.")


def frames(mp4: Path, d: Path) -> list[str]:
    out = []
    for i, t in enumerate((0.05, 1, 3, 6, 10, -0.5)):
        f = d / f"{i}.jpg"
        ss = ["-ss", str(t)] if t >= 0 else ["-sseof", str(t)]
        subprocess.run(["ffmpeg", "-v", "error", "-y", *ss, "-i", str(mp4), "-frames:v", "1", "-vf", "scale=360:-1", "-q:v", "6", str(f)])
        if f.exists():
            out.append(base64.b64encode(f.read_bytes()).decode())
    return out


def review(mp4: Path) -> str:
    with tempfile.TemporaryDirectory() as d:
        imgs = frames(mp4, Path(d))
    content = [{"type": "text", "text": CHECK}] + [{"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{b}"}} for b in imgs[:5]]
    body = json.dumps({"model": MODEL, "temperature": 0.2, "max_tokens": 500, "messages": [{"role": "user", "content": content}]}).encode()
    req = urllib.request.Request("https://openrouter.ai/api/v1/chat/completions", data=body, headers={
        "Content-Type": "application/json", "User-Agent": "clip-autopilot/1.0", "Authorization": f"Bearer {os.environ['OPENROUTER_API_KEY']}"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.loads(r.read())["choices"][0]["message"]["content"].strip()


def main() -> int:
    clips = [Path(a) for a in sys.argv[1:]] or sorted(list((ROOT / "work").glob("*.mp4")) + list(ROOT.glob("campaigns/*/clips/*.mp4")),
                                                      key=lambda p: p.stat().st_mtime)[-2:]
    log = ROOT / "state" / "visual_review.md"
    for c in clips:
        try:
            txt = review(c)
        except Exception as e:  # noqa: BLE001
            txt = f"review failed: {str(e)[:150]}"
        log.write_text((log.read_text() if log.exists() else "# Visual self-review (newest first)\n") + f"\n## {date.today()} {c.name}\n{txt}\n")
        print(c.name, "->", txt[:300])
    return 0


if __name__ == "__main__":
    sys.exit(main())
