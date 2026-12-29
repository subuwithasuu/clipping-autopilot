"""Build 10 high-hook 1080x1920 Harley Cameron reels + thumbnails from the 2 authorized .mov sources."""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from reel_studio_batch import render_clip  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = ROOT / "work" / "harley-cameron" / "source"
OUT_DIR = ROOT / "work" / "harley-cameron" / "finals"

MOV1 = SRC_DIR / "52a5c25c40334c01b1de73c8fd92f3f2.mov"
MOV2 = SRC_DIR / "ScreenRecording_12-27-2026_22-33-33_1.mov"

CLIPS = [
    (MOV1, 0.0, 21.0, "FEEL THE WRATH: Harley Cameron's wildest live performance", "FEEL THE WRATH"),
    (MOV2, 0.0, 22.0, "WAIT FOR THE HIGH NOTE: Harley Cameron & The Wrath live", "LIVE VOCALS"),
    (MOV1, 3.0, 18.0, "WRESTLER BY DAY, ROCKSTAR BY NIGHT: Harley Cameron", "ROCKSTAR MODE"),
    (MOV2, 8.0, 20.0, "THE CROWD LOST IT WHEN HARLEY CAMERON HIT THE STAGE", "CROWD GOES WILD"),
    (MOV1, 5.0, 16.0, "NOBODY EXPECTED THIS FROM HARLEY CAMERON LIVE", "UNREAL ENERGY"),
    (MOV2, 12.0, 17.0, "HARLEY CAMERON COMMANDING THE ENTIRE STAGE LIVE", "STAGE TAKEOVER"),
    (MOV1, 1.5, 19.5, "SHE OWNS THE RING AND THE MIC: HARLEY CAMERON", "RING TO STAGE"),
    (MOV2, 4.0, 24.0, "HARLEY CAMERON AND THE WRATH UNLEASHED LIVE", "THE WRATH LIVE"),
    (MOV1, 0.5, 20.5, "WATCH HARLEY CAMERON STEAL THE SHOW IN SECONDS", "SHOW STEALER"),
    (MOV2, 10.0, 19.0, "PURE ROCK ENERGY FROM HARLEY CAMERON ON STAGE", "PURE ENERGY"),
]


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    manifest = []
    for idx, (src, st, dur, hook, thumb) in enumerate(CLIPS, 1):
        out_mp4 = OUT_DIR / f"harley-reel-{idx}.mp4"
        render_clip(
            campaign="harley",
            src_video=src,
            start_s=st,
            duration_s=dur,
            hook_text=hook,
            thumb_text=thumb,
            out_mp4=out_mp4,
        )
        manifest.append({
            "id": f"harley-reel-{idx}",
            "file": str(out_mp4),
            "thumb": str(out_mp4.with_name(f"harley-reel-{idx}-thumb.jpg")),
            "hook": hook,
            "caption": f"{hook} #HarleyCameron #TheWrath #Wrestling #LiveMusic",
        })
    (OUT_DIR / "harley_manifest.json").write_text(json.dumps(manifest, indent=2))
    print(f"HARLEY_DONE total={len(manifest)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
