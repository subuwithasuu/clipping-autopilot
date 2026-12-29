"""Build 35 rule-compliant 1080x1920 reels for Pokemon Clipping ! (WhatPrice)."""
from __future__ import annotations

import json
import subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = ROOT / "campaigns" / "pokemon-clipping" / "source"
OUT_DIR = ROOT / "work" / "pokemon" / "finals"
OVERLAY_DIR = ROOT / "work" / "pokemon" / "overlays"
FONT_PATH = ROOT / "assets" / "fonts" / "Lato-Black.ttf"

HOOKS = [
    "Wait until the live scanner locks onto this card's real price",
    "Bidder had NO idea what the market value actually was",
    "Watch the live price drop in real time on this raw hit",
    "Why you ALWAYS check the live market before bidding",
    "Everyone in chat thought this was a $10 card until...",
    "Live auction vs real market price — watch the numbers",
    "This raw Pokémon pull just shocked the entire stream",
    "Overpay or absolute steal? Check the live price box",
    "Wait for the NM price to pop up at the bottom 👀",
    "Streamers hate when you check the real value live",
    "Thought it was bulk until the scanner locked on it",
    "Real-time card pricing during a live Pokémon auction",
    "Would you bid this much after seeing the NM value?",
    "Watch how fast the market price updates on this hit",
    "This raw card auction went from $5 to chaos real quick",
    "Checking live raw card prices so you don't overpay",
    "The chat went silent the second the price popped up",
    "Rare raw Pokémon card vs live market value check",
    "Always verify raw card prices before you swipe to bid",
    "Look at the difference between NM and LP on this card",
    "Live Pokémon auction steal — wait for the final bid",
    "When the seller realizes chat is checking live prices",
    "How much is this raw Japanese hit actually worth?",
    "Watch the live scanner catch a sleeper card in seconds",
    "Bidding war on a raw card — check the real NM value",
    "Is this Pokémon card worth the hype? Live price check",
    "From $1 start to this?! Check the live market box",
    "Never guess raw card values in a live stream again",
    "This raw holo just doubled what everyone expected",
    "Live stream auction vs actual Pokémon card market data",
    "Wait until you see the HP vs NM price gap on this one",
    "Chat called it a grail — here is what it's actually worth",
    "Instant raw card price check during a heated auction",
    "You won't believe what this raw card actually sold for",
    "Real-time WhatPrice check on a vintage Pokémon hit",
]

CAPTION_TAGS = "#pokemon #pokemoncards #pokemontcg #tcg #cardcollector #pokemoncommunity #whatprice #tcgstreamer #pokemonlive"


def make_hook_banner(text: str, out_png: Path, y0: int = 68, font_size: int = 44) -> None:
    """Create 1080x1920 transparent PNG with black text on white rectangular box in safe zone."""
    img = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    font = ImageFont.truetype(str(FONT_PATH), font_size)

    # Wrap text into max 2-3 lines inside 840px width
    words = text.split()
    lines = []
    cur = ""
    for w in words:
        test = f"{cur} {w}".strip()
        bbox = draw.textbbox((0, 0), test, font=font)
        if bbox[2] - bbox[0] <= 840:
            cur = test
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)

    line_h = int(font_size * 1.28)
    pad_x, pad_y = 34, 20
    max_w = max(draw.textbbox((0, 0), ln, font=font)[2] - draw.textbbox((0, 0), ln, font=font)[0] for ln in lines)
    box_w = max_w + pad_x * 2
    box_h = len(lines) * line_h + pad_y * 2
    x0 = (1080 - box_w) // 2

    # Subtle shadow + crisp white rectangle
    draw.rounded_rectangle([x0 + 4, y0 + 6, x0 + box_w + 4, y0 + box_h + 6], radius=20, fill=(0, 0, 0, 90))
    draw.rounded_rectangle([x0, y0, x0 + box_w, y0 + box_h], radius=20, fill=(255, 255, 255, 255))

    y_txt = y0 + pad_y
    for ln in lines:
        bw = draw.textbbox((0, 0), ln, font=font)[2] - draw.textbbox((0, 0), ln, font=font)[0]
        draw.text(((1080 - bw) // 2, y_txt), ln, font=font, fill=(17, 17, 17, 255))
        y_txt += line_h

    img.save(out_png)


def probe_duration(p: Path) -> float:
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(p)],
        text=True,
    ).strip()
    return float(out)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    OVERLAY_DIR.mkdir(parents=True, exist_ok=True)

    fresh1 = sorted((SRC_DIR / "fresh1").glob("*.mp4"), key=lambda x: int(x.stem))
    fresh2 = sorted((SRC_DIR / "fresh2").glob("*.mp4"), key=lambda x: int(x.stem))
    # 33 unique clips + 2 tail slices (ss=35s) from fresh1/2.mp4 and fresh2/1.mp4 -> 35 clean clips
    jobs = [(p, 0.0) for p in fresh1] + [(p, 0.0) for p in fresh2] + [
        (SRC_DIR / "fresh1" / "2.mp4", 35.0),
        (SRC_DIR / "fresh2" / "1.mp4", 35.0),
    ]
    print(f"Found {len(jobs)} clean source jobs.")
    manifest = []

    for idx, (src, ss) in enumerate(jobs[:35], 1):
        hook = HOOKS[(idx - 1) % len(HOOKS)]
        ov_png = OVERLAY_DIR / f"hook_{idx}.png"
        # fresh1 has WhatPrice PIP at bottom -> top safe zone (y0=68)
        # fresh2 has WhatPrice PIP at top -> place cleanly below card (y0=1255, font=38)
        if src.parent.name == "fresh2":
            make_hook_banner(hook, ov_png, y0=1255, font_size=38)
        else:
            make_hook_banner(hook, ov_png, y0=68, font_size=44)

        dur = probe_duration(src) - ss
        # Keep >= 10s, cap at 35s for tight retention
        use_dur = max(10.0, min(dur, 35.0))
        out_mp4 = OUT_DIR / f"pokemon-reel-{idx}.mp4"

        # Pad/scale cleanly to 1080x1920 without cropping card or green PIP; no filters on price box
        vf = (
            "[0:v]scale=1080:1920:force_original_aspect_ratio=decrease,"
            "pad=1080:1920:(ow-iw)/2:(oh-ih)/2:black,setsar=1[bg];"
            "[bg][1:v]overlay=0:0:format=auto[vout]"
        )
        af = "loudnorm=I=-14:TP=-1.5:LRA=11"
        cmd = [
            "ffmpeg", "-y",
            "-ss", f"{ss:.2f}",
            "-i", str(src),
            "-i", str(ov_png),
            "-t", f"{use_dur:.2f}",
            "-filter_complex", vf,
            "-map", "[vout]", "-map", "0:a?",
            "-af", af,
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
            "-r", "30", "-c:a", "aac", "-b:a", "192k",
            str(out_mp4),
        ]
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        print(f"[{idx}/35] Built {out_mp4.name} ({use_dur:.1f}s) from {src.parent.name}/{src.name}", flush=True)
        manifest.append({
            "id": idx,
            "file": out_mp4.name,
            "source": f"{src.parent.name}/{src.name}",
            "duration_s": round(use_dur, 2),
            "hook_text": hook,
            "caption": f"{hook} 👇 @whatprice_app {CAPTION_TAGS}",
            "pinned_comment": "Check the bio for more 👀",
        })

    (OUT_DIR.parent / "pokemon_manifest.json").write_text(json.dumps(manifest, indent=2))
    print("DONE POKEMON 35!")


if __name__ == "__main__":
    main()
