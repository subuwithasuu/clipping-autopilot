"""Build 41 rule-compliant 1080x1920 Psyopanime reels + thumbnails (2/day x 3d + 5/day x 7d)."""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from reel_studio_batch import render_clip  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = ROOT / "work" / "psyopanime" / "source"
ASSETS = ROOT / "work" / "psyopanime" / "assets"
OUT_DIR = ROOT / "work" / "psyopanime" / "finals"

EPISODE_HOOKS = {
    "PNN_1_Barry": ("PSYOPANIME NEWS NETWORK", ASSETS / "PNN_logo.png", [
        ("IS THIS A LOST 90S ANIME OR REAL NEWS?!", "LOST 90S ANIME"),
        ("90S OVA MEETS MODERN INTERNET CHAOS", "90S OVA CHAOS"),
        ("WAIT FOR THE PNN ANCHOR'S UNFILTERED TAKE", "PNN BREAKING"),
    ]),
    "PNN_1_Mamdani": ("PSYOPANIME NEWS NETWORK", ASSETS / "PNN_logo.png", [
        ("PSYOPANIME NEWS NETWORK: MAMDANI EDITION", "PNN EXCLUSIVE"),
        ("WHY DOES THIS LOOK LIKE A 1994 ANIME?!", "1994 ANIME?!"),
        ("SATIRICAL ANIME NEWS JUST WENT TOO REAL", "TOO REAL"),
    ]),
    "PNN_1_Piker": ("PSYOPANIME NEWS NETWORK", ASSETS / "PNN_logo.png", [
        ("STREAMER LORE TURNED INTO A 90S ANIME EPISODE", "STREAMER ANIME"),
        ("PNN BREAKING: THE WILDEST ANIME NEWS SEGMENT", "PNN BREAKING"),
        ("NOBODY EXPECTED THIS 90S ANIME CROSSOVER", "WILD CROSSOVER"),
    ]),
    "PNN_2_Trump": ("PSYOPANIME NEWS NETWORK", ASSETS / "PNN_logo.png", [
        ("PSYOPANIME NEWS NETWORK: THE 90S ANIME CUT", "PNN ARCHIVE"),
        ("IS THIS REAL 90S ANIME FOOTAGE?! LOOK CLOSELY", "REAL OR AI?!"),
    ]),
    "Asmongold_1": ("PSYOPANIME", ASSETS / "logo1.png", [
        ("ASMONGOLD REIMAGINED AS A 90S ANIME PROTAGONIST", "ANIME ASMONGOLD"),
        ("THE INTERNET THOUGHT THIS WAS A REAL 90S OVA", "REAL 90S OVA?!"),
        ("WAIT UNTIL THE ANIME TRANSFORMATION HITS", "TRANSFORMATION"),
    ]),
    "PNN_3_Asmongold2": ("PSYOPANIME NEWS NETWORK", ASSETS / "PNN_logo.png", [
        ("PNN SPECIAL REPORT: ASMONGOLD ANIME ARC", "ANIME ARC"),
        ("90S CEL-SHADED ANIME TAKES OVER THE FEED", "CEL SHADED"),
    ]),
    "Gaming": ("PSYOPANIME", ASSETS / "logo1.png", [
        ("GAMING CULTURE AS A LOST 90S ANIME FILM", "GAMING ANIME"),
        ("WHY DOES THIS 90S ANIME LOOK SO FAMILIAR?", "LOST ANIME"),
    ]),
    "WW3meme": ("WORLD WAR 3", ASSETS / "WW3.png", [
        ("WORLD WAR 3: THE LOST 90S ANIME TRAILER", "WW3 ANIME"),
        ("DYSTOPIAN 90S ANIME ENERGY IN 20 SECONDS", "DYSTOPIAN OVA"),
    ]),
}


def probe_dur(p: Path) -> float:
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(p)],
        text=True,
    ).strip()
    return float(out)


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    sources = sorted([p for p in SRC_DIR.iterdir() if p.suffix.lower() in {".mp4", ".mov"}])
    plan = []
    for src in sources:
        stem = src.stem
        dur = probe_dur(src)
        series, wm, hooks = EPISODE_HOOKS.get(
            stem,
            ("PSYOPANIME NEWS NETWORK" if "PNN" in stem else "PSYOPANIME", ASSETS / ("PNN_logo.png" if "PNN" in stem else "logo1.png"), [
                (f"LOST 90S ANIME ARCHIVE: {stem.replace('_', ' ')}", "90S ANIME"),
                ("IS THIS A REAL 90S ANIME OR A PSYOP?!", "REAL OR PSYOP?"),
                ("SATIRICAL 90S OVA CUT THAT HITS DIFFERENT", "90S OVA CUT"),
            ]),
        )
        # Take up to 5 distinct 18-22s cuts per master episode (spaced by 14s) for 2 accounts (82 total)
        max_cuts = min(5, max(1, int((dur - 4) // 14)))
        for c in range(max_cuts):
            st = 2.0 + c * 14.0
            if st + 16.0 > dur:
                continue
            hk, th = hooks[c % len(hooks)]
            plan.append({
                "src": src,
                "start": st,
                "dur": min(22.0, dur - st),
                "series": series,
                "wm": wm,
                "hook": hk,
                "thumb": th,
            })

    plan = plan[:82]
    manifest = []
    for idx, item in enumerate(plan, 1):
        out_mp4 = OUT_DIR / f"psyop-studio-{idx:02d}.mp4"
        if not out_mp4.exists():
            render_clip(
                campaign="psyopanime",
                src_video=item["src"],
                start_s=item["start"],
                duration_s=item["dur"],
                hook_text=item["hook"],
                thumb_text=item["thumb"],
                out_mp4=out_mp4,
                tag_override=item["series"],
                watermark_override=item["wm"],
            )
        manifest.append({
            "id": f"psyop-studio-{idx:02d}",
            "file": str(out_mp4),
            "thumb": str(out_mp4.with_name(f"psyop-studio-{idx:02d}-thumb.jpg")),
            "series": item["series"],
            "hook": item["hook"],
            "caption": f"{item['series']} — {item['hook'].title()}. Credit @psyopanime #psyopanime #90sanime #ova #anime",
        })
        if idx % 10 == 0:
            print(f"Psyopanime progress: {idx}/{len(plan)}")
    (OUT_DIR / "psyopanime_manifest.json").write_text(json.dumps(manifest, indent=2))
    print(f"PSYOPANIME_DONE total={len(manifest)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
