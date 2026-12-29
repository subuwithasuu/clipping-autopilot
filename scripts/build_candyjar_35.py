"""Build 35 rule-compliant 1080x1920 reels for Inkitt CandyJar (Get A Room Microdrama)."""
from __future__ import annotations

import json
import subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = ROOT / "campaigns" / "candyjar-get-a-room" / "source"
OUT_DIR = ROOT / "work" / "candyjar" / "finals"
OVERLAY_DIR = ROOT / "work" / "candyjar" / "overlays"
FONT_PATH = ROOT / "assets" / "fonts" / "Lato-Black.ttf"

HOOKS = [
    "Some rules were meant to be broken...",
    "You can feel the tension from here",
    "Wait for it... this scene changes everything",
    "Things are heating up in Get A Room",
    "They swore they wouldn't fall...",
    "One conversation changed the whole night",
    "The look on her face says it all",
    "You didn't expect THAT answer",
    "When roommates stop pretending",
    "Watch until the very last second",
    "Nobody walks away from a moment like this",
    "That silence was louder than any argument",
    "She finally said what she was thinking",
    "The chemistry in this scene is unreal",
    "He was NOT ready for her to say that",
    "Every second of this episode hits harder",
    "Caught in the one moment she tried to avoid",
    "The twist at the end of this scene...",
    "When the truth finally slips out",
    "Why everyone is bingeing Get A Room right now",
    "She wasn't supposed to hear that",
    "One glance and everything shifted",
    "This is the scene everyone is talking about",
    "No turning back after this moment",
    "Wait until Charlie hears what happened",
    "Tess isn't backing down this time",
    "The tension in this apartment is crazy",
    "Sometimes the best stories start with a mistake",
    "Watch how fast the mood changes here",
    "She didn't mean to fall this hard",
    "That apology hit way deeper than expected",
    "One rule. Broken in 10 seconds.",
    "Why this microdrama has everyone hooked",
    "Don't blink during this part",
    "Stream the full episode free on CandyJar",
]


def probe_duration(p: Path) -> float:
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(p)],
        text=True,
    ).strip()
    return float(out)


def make_hook_overlay(text: str, out_png: Path) -> None:
    img = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    font = ImageFont.truetype(str(FONT_PATH), 42)
    words, lines, cur = text.split(), [], ""
    for w in words:
        test = f"{cur} {w}".strip()
        if draw.textbbox((0, 0), test, font=font)[2] <= 840:
            cur = test
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)

    line_h = 54
    pad_x, pad_y = 34, 18
    max_w = max(draw.textbbox((0, 0), ln, font=font)[2] for ln in lines)
    bw, bh = max_w + pad_x * 2, len(lines) * line_h + pad_y * 2
    x0, y0 = (1080 - bw) // 2, 110

    draw.rounded_rectangle([x0 + 4, y0 + 6, x0 + bw + 4, y0 + bh + 6], radius=20, fill=(0, 0, 0, 110))
    draw.rounded_rectangle([x0, y0, x0 + bw, y0 + bh], radius=20, fill=(255, 255, 255, 245))
    yt = y0 + pad_y
    for ln in lines:
        lw = draw.textbbox((0, 0), ln, font=font)[2]
        draw.text(((1080 - lw) // 2, yt), ln, font=font, fill=(17, 17, 17, 255))
        yt += line_h
    img.save(out_png)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    OVERLAY_DIR.mkdir(parents=True, exist_ok=True)

    raw_files = sorted([p for p in SRC_DIR.iterdir() if p.suffix.lower() in {".mp4", ".mov"}])
    jobs: list[tuple[Path, float, float]] = []
    # Slice up to 35 unique >=12s segments across all downloaded official files
    for p in raw_files:
        dur = probe_duration(p)
        if dur >= 44.0:
            mid = dur / 2.0
            jobs.append((p, 0.0, min(28.0, mid)))
            jobs.append((p, mid, min(28.0, dur - mid)))
        elif dur >= 12.0:
            jobs.append((p, 0.0, min(32.0, dur)))
    # If we need a few more to reach 35, take third slices from >= 60s episodes
    for p in raw_files:
        if len(jobs) >= 35:
            break
        dur = probe_duration(p)
        if dur >= 60.0:
            jobs.append((p, dur - 22.0, 22.0))

    print(f"Prepared {len(jobs)} CandyJar segments from {len(raw_files)} official files.")
    manifest = []

    for idx, (src, ss, seg_dur) in enumerate(jobs[:35], 1):
        hook = HOOKS[(idx - 1) % len(HOOKS)]
        ov_png = OVERLAY_DIR / f"hook_{idx}.png"
        make_hook_overlay(hook, ov_png)
        out_mp4 = OUT_DIR / f"candyjar-reel-{idx}.mp4"

        vf = (
            "[0:v]scale=1080:1920:force_original_aspect_ratio=increase,"
            "crop=1080:1920,setsar=1[bg];"
            "[bg][1:v]overlay=0:0:format=auto[vout]"
        )
        cmd = [
            "ffmpeg", "-y",
            "-ss", f"{ss:.2f}",
            "-i", str(src),
            "-i", str(ov_png),
            "-t", f"{seg_dur:.2f}",
            "-filter_complex", vf,
            "-map", "[vout]", "-map", "0:a?",
            "-af", "loudnorm=I=-14:TP=-1.5:LRA=11",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
            "-r", "30", "-c:a", "aac", "-b:a", "192k",
            str(out_mp4),
        ]
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        print(f"[{idx}/35] Built {out_mp4.name} ({seg_dur:.1f}s) from {src.name}@{ss:.1f}s", flush=True)
        manifest.append({
            "id": idx,
            "file": out_mp4.name,
            "source": f"{src.name}@{ss:.1f}s",
            "duration_s": round(seg_dur, 2),
            "hook_text": hook,
            "caption": f"{hook} Watch Get A Room free on CandyJar @inkittcandyjar #GetARoom #shortdrama #mustwatch #candyjar",
        })

    (OUT_DIR.parent / "candyjar_manifest.json").write_text(json.dumps(manifest, indent=2))
    print("DONE CANDYJAR 35!")


if __name__ == "__main__":
    main()
