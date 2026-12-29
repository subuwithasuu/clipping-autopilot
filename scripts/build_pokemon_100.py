"""Build 87 additional rule-compliant 1080x1920 Pokemon Clipping ! reels (reel-36..122) to reach 100 unposted clips (2 accounts x 5/day x 10d)."""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from reel_studio_batch import render_clip  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = ROOT / "campaigns" / "pokemon-clipping" / "source"
OUT_DIR = ROOT / "work" / "pokemon" / "finals_extra"

HOOKS = [
    ("WAIT UNTIL THE LIVE SCANNER LOCKS ONTO THIS CARD", "LIVE SCAN"),
    ("BIDDER HAD NO IDEA WHAT THIS RAW CARD WAS WORTH", "REAL VALUE"),
    ("OVERPAY OR ABSOLUTE STEAL? CHECK THE LIVE PRICE", "STEAL OR NOT?"),
    ("EVERYONE THOUGHT THIS WAS BULK UNTIL THE PRICE POPPED", "NOT BULK"),
    ("WHY YOU ALWAYS CHECK LIVE MARKET VALUE BEFORE BIDDING", "CHECK PRICE"),
    ("THIS RAW POKEMON HIT JUST SHOCKED THE LIVE STREAM", "STREAM SHOCK"),
    ("CHAT WENT SILENT THE SECOND THE NM PRICE APPEARED", "NM PRICE"),
    ("LIVE AUCTION VS REAL MARKET DATA — WATCH CLOSELY", "LIVE VS MARKET"),
    ("HOW MUCH IS THIS RAW HOLO ACTUALLY WORTH RIGHT NOW?", "HOLO VALUE"),
    ("STREAMERS HATE WHEN YOU CHECK THE REAL PRICE LIVE", "REAL PRICE"),
]
TAGS = "#pokemon #pokemoncards #pokemontcg #tcg #cardcollector #pokemoncommunity #whatprice #tcgstreamer #pokemonlive"


def probe_dur(p: Path) -> float:
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(p)],
        text=True,
    ).strip()
    return float(out)


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    sources = sorted(SRC_DIR.rglob("*.mp4"))
    plan = []
    for src in sources:
        dur = probe_dur(src)
        # Up to 3 distinct 12-18s cuts per source clip
        for offset in (0.0, 5.0, 10.0):
            if dur - offset >= 11.0:
                hk, th = HOOKS[(len(plan) + int(offset)) % len(HOOKS)]
                plan.append((src, offset, min(18.0, dur - offset), hk, th))
    plan = plan[:87]
    manifest = []
    for idx, (src, st, dur, hk, th) in enumerate(plan, 36):
        out_mp4 = OUT_DIR / f"pokemon-reel-{idx}.mp4"
        if not out_mp4.exists():
            render_clip(
                campaign="pokemon",
                src_video=src,
                start_s=st,
                duration_s=dur,
                hook_text=hk,
                thumb_text=th,
                out_mp4=out_mp4,
            )
        manifest.append({
            "id": f"pokemon-reel-{idx}",
            "file": str(out_mp4),
            "thumb": str(out_mp4.with_name(f"pokemon-reel-{idx}-thumb.jpg")),
            "hook": hk,
            "caption": f"{hk.title()} @whatprice_app {TAGS}",
        })
        if len(manifest) % 15 == 0:
            print(f"Pokemon extra progress: {len(manifest)}/{len(plan)}")
    (OUT_DIR / "pokemon_extra_manifest.json").write_text(json.dumps(manifest, indent=2))
    print(f"POKEMON_EXTRA_DONE total={len(manifest)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
