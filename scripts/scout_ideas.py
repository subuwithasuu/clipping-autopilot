#!/usr/bin/env python3
"""Fill state/animation_ideas.json with structured animation ideas (feeds scripts/grow_animations.py), free models only.

  python scripts/scout_ideas.py --youtube [--max 8]   viral Shorts (YouTube Data API) -> 4 reference frames (ytimg, no download) -> free VLM describes the motion
  python scripts/scout_ideas.py --frames DIR URL      same for frames you already have (used by scripts/ig_trends.py)
  python scripts/scout_ideas.py --registry [--max 30] seed from the local HyperFrames registry blocks (Mac; ideas are then committed)
Ideas are deduped by url; reference frames live in state/refs/<id>/ (small jpgs) and are used by the quality gate."""
from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.request
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "pipeline"))
sys.path.insert(0, str(ROOT / "scripts"))
from dotenv import load_dotenv  # noqa: E402

load_dotenv(ROOT / ".env")
IDEAS = ROOT / "state" / "animation_ideas.json"
REFS = ROOT / "state" / "refs"
REGISTRY = Path.home() / ".claude/plugins/marketplaces/hyperframes/registry/blocks"
USEFUL = {"data", "chart", "statistics", "ranking", "text", "typography", "list", "social", "ui", "map", "timeline", "reveal", "callout", "flow", "counter", "money"}
ASK = ("These are 4 frames from one viral short video (time order). Describe the ONE graphic/animation device that probably made it viral, so a motion designer "
       "can rebuild it with HTML/CSS/SVG. JSON keys: format_name (3-5 words), animation_idea (2 sentences: what moves, which spoken idea triggers it, easing feel, timing), "
       "look (text style, fonts feel, colours as hex), first_2s (what the viewer sees in the first 2 s), headline_pattern (headline formula). Be concrete, no fluff.")


def load() -> list[dict]:
    return json.loads(IDEAS.read_text()) if IDEAS.exists() else []


def save(new: list[dict]) -> int:
    old = load()
    seen = {i["url"] for i in old}
    add = [n for n in new if n["url"] not in seen]
    IDEAS.write_text(json.dumps(old + add, indent=1))     # oldest first: grow_animations works through the list in order, no cap (library keeps growing)
    return len(add)


def fetch_refs(vid: str) -> list[Path]:
    d = REFS / vid
    d.mkdir(parents=True, exist_ok=True)
    out = []
    for n in ("hq1", "hq2", "hq3", "hqdefault"):
        f = d / f"{n}.jpg"
        try:
            urllib.request.urlretrieve(f"https://i.ytimg.com/vi/{vid}/{n}.jpg", f)
            out.append(f)
        except Exception:  # noqa: BLE001
            f.unlink(missing_ok=True)
    return out


def describe(url: str, frames: list[Path], extra: dict) -> dict | None:
    from vlm import ask_vision_json
    try:
        a = ask_vision_json(ASK, frames[:4])
    except Exception as e:  # noqa: BLE001
        print(f"  vlm failed for {url}: {str(e)[:120]}")
        return None
    if not isinstance(a.get("animation_idea"), str):
        return None
    return {"date": date.today().isoformat(), "url": url, **extra, **{k: str(a.get(k, "")) for k in
            ("format_name", "animation_idea", "look", "first_2s", "headline_pattern")}, "refs": [str(f.relative_to(ROOT)) for f in frames[:4]]}


def youtube(n: int) -> list[dict]:
    import trend_scout
    seen = {i["url"] for i in load()}
    cands = [v for v in trend_scout.discover(14, 12) if v["url"] not in seen][:n]
    out = []
    for v in cands:
        fr = fetch_refs(v["id"])
        if len(fr) >= 3:
            r = describe(v["url"], fr, {"views": v["views"], "outlier": v["outlier"], "source": "youtube"})
            if r:
                out.append(r)
    return out


def registry(n: int) -> list[dict]:
    seen = {i["url"] for i in load()}
    out = []
    for d in sorted(REGISTRY.glob("*")):
        try:
            it = json.loads((d / "registry-item.json").read_text())
        except Exception:  # noqa: BLE001
            continue
        if f"registry:{d.name}" in seen or d.name.startswith(("carousel-", "transitions-", "vfx-", "code-", "lt-", "hw-")) or not USEFUL & set(it.get("tags", [])):
            continue
        out.append({"date": date.today().isoformat(), "url": f"registry:{d.name}", "source": "registry", "format_name": it.get("title", d.name),
                    "animation_idea": it.get("description", ""), "look": "rebuild in our dark navy / #60a5fa style", "first_2s": "", "headline_pattern": "", "refs": []})
        if len(out) >= n:
            break
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--youtube", action="store_true")
    ap.add_argument("--registry", action="store_true")
    ap.add_argument("--frames")
    ap.add_argument("url", nargs="?")
    ap.add_argument("--max", type=int, default=8)
    a = ap.parse_args()
    new = []
    if a.youtube:
        new += youtube(a.max)
    if a.registry:
        new += registry(a.max)
    if a.frames and a.url:
        fr = sorted(Path(a.frames).glob("*.jp*g")) + sorted(Path(a.frames).glob("*.png"))
        r = describe(a.url, fr, {"source": "instagram"})
        new += [r] if r else []
    print(f"{save(new)} new idea(s); total {len(load())}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
