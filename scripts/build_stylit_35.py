"""Build 35 compliant, high-retention 1080x1920 reels for Stylit AI Outfit App (Pillow + FFmpeg)."""
from __future__ import annotations

import argparse
import json
import math
import subprocess
import tempfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "work" / "stylit" / "finals"
SFX_DIR = ROOT / "work" / "stylit" / "sfx"
FONTS_DIR = ROOT / "assets" / "fonts"
MUSIC_DIR = ROOT / "assets" / "music"

W, H, FPS = 1080, 1920, 30

IMESSAGE_REELS = [
    ("Dad", "D", "dad look what i got for the concert", "how much", "$2,359", "TWO THOUSAND DOLLARS", "THE TICKETS WERE 80", "the jacket was most of it", "IT'S AN INDOOR CONCERT", "Tried it on Stylit first tho"),
    ("Mom", "M", "mom i found my wedding guest dress!!", "cute! how much was it", "$1,480", "ARE YOU GETTING MARRIED??", "no it's for sarah's wedding", "is it made of gold??", "Wait i didn't buy it yet", "Just testing outfits on Stylit"),
    ("Bestie", "B", "rate my date night outfit 1-10", "wait where did u buy that", "nowhere yet lol", "Wdym nowhere yet??", "used Stylit AI try-on", "STOP IT LOOKS SO REAL", "right?? saving $300 tonight", "Download Stylit before u shop"),
    ("Roommate", "R", "new gym set just arrived", "bro u have 14 gym sets", "had to see if teal worked", "so u bought another one??", "nah tried it on Stylit", "WAIT THAT'S AN APP??", "yeah screenshots -> your body", "Stylit saved my bank account"),
    ("Sister", "S", "festival boots acquired", "those are $650...", "chill i didn't check out", "then how are u wearing them", "Stylit AI outfit preview", "ok send me the link rn", "literally zero returns this yr", "Search Stylit on App Store"),
    ("Alex", "A", "gala suit decision time", "the velvet one is $1,900", "looks like $2k on me tho", "DON'T SWIPE YOUR CARD", "too late... jk it's Stylit", "bro u scared me", "try before u buy on Stylit", "Stylit = free stylist in pocket"),
    ("Mom", "M", "rate this vintage trench coat", "did u go to the thrift again", "nope sitting on my couch", "how are u wearing it then??", "uploaded a screenshot to Stylit", "technology is scary good", "no more bad online orders", "Try Stylit AI Outfit App"),
    ("Dad", "D", "graduation blazer picked", "looks sharp! what store", "just a screenshot from online", "how is it on your shoulders", "AI put it on me in Stylit", "wait let me try that too", "everyone needs Stylit fr", "Link in bio - Stylit"),
]

DREAM_CLOSET_REELS = [
    ("Date Night Edit", "if someone made Cher's closet IRL would you use it??", ["Silk Slip", "Cropped Blazer", "Strappy Heels"], "Date Night · 98% Match"),
    ("Streetwear Capsule", "POV: Your dream closet, but AI built it", ["Boxy Hoodie", "Baggy Cargo", "Retro Runners"], "Streetwear · 96% Match"),
    ("Old Money Linen", "Cher's 90s closet computer just got an AI upgrade", ["Linen Shirt", "Pleated Trousers", "Loafers"], "Coastal Classic · 99% Match"),
    ("Festival Ready", "Stop guessing outfits in the mirror for 40 mins", ["Mesh Top", "Denim Shorts", "Cowboy Boots"], "Festival · 95% Match"),
    ("Coffee Run Chic", "POV: Picking a 10/10 fit in 4 seconds flat", ["Oversized Trench", "Ribbed Tank", "Gold Hoops"], "Minimalist · 97% Match"),
    ("Founder Minimal", "Built my entire 7-day wardrobe with 1 photo", ["Merino Crew", "Tailored Chino", "White Sneakers"], "Smart Casual · 98% Match"),
    ("Monochrome Gala", "When AI knows your exact proportions better than you", ["Satin Midi", "Structured Coat", "Clutch"], "Evening · 99% Match"),
]

NOTHING_TO_WEAR_REELS = [
    ("Date in 15 mins & nothing to wear", "Screenshot any fit online", "Drop it into Stylit", "Instant AI try-on on YOU"),
    ("Full closet. Still zero outfits.", "Upload 1 quick photo", "Stylit remixes your vibe", "Walk out in 60 seconds"),
    ("Staring at your wardrobe at 8:02 AM?", "Pick any mood or event", "Stylit builds 4 looks", "Zero morning panic"),
    ("Invited last-minute & clueless on fits?", "Snap a store screenshot", "Stylit puts it on you", "Buy only what hits"),
    ("Packing for a trip in 10 minutes?", "Test 12 outfits on Stylit", "Pack only the 4 winners", "Zero wasted suitcase space"),
]

BEAT_SYNC_REELS = [
    ("1 Photo. 5 Viral Fits.", ["Streetwear", "Old Money", "Date Night", "Gala"]),
    ("AI Changed My Outfit in 0.4s", ["Blazer", "Leather", "Linen", "Satin"]),
    ("Stop Buying Clothes Blindly", ["Before", "Scan", "Match", "Try-On"]),
    ("Your Closet on Autopilot", ["Monday", "Tuesday", "Wednesday", "Thursday"]),
    ("POV: Infinite Wardrobe Hack", ["Look 01", "Look 02", "Look 03", "Stylit"]),
    ("Zero Mirror. Zero Guessing.", ["Upload", "Prompt", "Render", "Wear"]),
]

POLL_REELS = [
    ("Which Look Wins? 1, 2, 3 or 4", ["01 · All Black", "02 · Cream Linen", "03 · Vintage Denim", "04 · Street Tech"], [68, 92, 54, 81]),
    ("First Date Fit — Comment Your Pick!", ["01 · Satin Midi", "02 · Oversized Blazer", "03 · Knit Co-ord", "04 · Leather Trench"], [74, 89, 62, 95]),
    ("Airport Fit Check — Rate 1 to 4", ["01 · Grey Track", "02 · Trench + Cap", "03 · Cargo + Tee", "04 · Knit Set"], [61, 94, 77, 83]),
    ("Wedding Guest Showdown", ["01 · Emerald Silk", "02 · Champagne", "03 · Midnight Navy", "04 · Rose Gold"], [88, 72, 91, 65]),
    ("Summer Capsule — Keep ONE!", ["01 · Coastal", "02 · Resort", "03 · City Chic", "04 · Minimal"], [79, 86, 93, 70]),
]

RETURN_HACK_REELS = [
    ("Stop returning 50% of online orders", "Average shopper returns 1 in 3 items", "Stylit shows the real fit on YOUR body first"),
    ("Why online shopping feels like gambling", "Model photos lie about proportions", "Test any store screenshot on Stylit in seconds"),
    ("Save $400/mo on clothes you never wear", "Impulse buys sit with tags on", "Preview 10 outfits on Stylit before paying $1"),
    ("The #1 AI fashion hack in 2026", "Screenshot -> Stylit -> Instant Virtual Try-On", "Zero shipping wait. Zero return labels."),
]


def ease_out_back(x: float) -> float:
    x = max(0.0, min(1.0, x))
    c1 = 1.70158
    c3 = c1 + 1
    return 1 + c3 * ((x - 1) ** 3) + c1 * ((x - 1) ** 2)


def ease_out_cubic(x: float) -> float:
    x = max(0.0, min(1.0, x))
    return 1 - (1 - x) ** 3


def wrap_lines(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.FreeTypeFont, max_w: int) -> list[str]:
    words = text.split()
    lines, cur = [], ""
    for w in words:
        test = f"{cur} {w}".strip()
        bw = draw.textbbox((0, 0), test, font=font)[2]
        if bw <= max_w:
            cur = test
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def ensure_sfx() -> dict[str, Path]:
    SFX_DIR.mkdir(parents=True, exist_ok=True)
    specs = {
        "pop": "sine=f=680:d=0.06,afade=t=out:st=0.02:d=0.04",
        "send": "sine=f=920:d=0.08,afade=t=out:st=0.02:d=0.06",
        "chime": "sine=f=1046:d=0.18,afade=t=out:st=0.04:d=0.14",
        "tick": "sine=f=1400:d=0.03,afade=t=out:st=0.005:d=0.025",
    }
    out = {}
    for name, expr in specs.items():
        p = SFX_DIR / f"{name}.wav"
        if not p.exists():
            subprocess.run(["ffmpeg", "-y", "-f", "lavfi", "-i", expr, "-ar", "44100", "-ac", "2", str(p)],
                           check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        out[name] = p
    return out


def render_imessage_frames(spec: tuple, fonts: dict) -> tuple[list[Image.Image], float, list[tuple[float, str]]]:
    name, init, m1, m2, m3, m4, m5, m6, m7, cta = spec
    dur = 18.0
    msgs = [("me", m1, 0.8), ("them", m2, 2.6), ("me", m3, 4.4), ("them", m4, 6.3),
            ("them", m5, 8.0), ("me", m6, 9.8), ("them", m7, 11.6), ("me", cta, 13.4)]
    sfx = [(t, "send" if who == "me" else "pop") for who, _, t in msgs] + [(15.0, "chime")]

    base = Image.new("RGB", (W, H), (7, 9, 14))
    bd = ImageDraw.Draw(base)
    bd.rounded_rectangle([80, 120, 1000, 1800], radius=72, fill=(0, 0, 0), outline=(42, 46, 58), width=5)
    bd.text((140, 152), "9:41", font=fonts["sm"], fill=(255, 255, 255))
    bd.text((810, 152), "5G 100%", font=fonts["sm"], fill=(255, 255, 255))
    bd.rectangle([85, 210, 995, 365], fill=(24, 24, 27))
    bd.ellipse([500, 224, 580, 304], fill=(99, 102, 241))
    bd.text((527, 244), init, font=fonts["md"], fill=(255, 255, 255))
    bd.text((540 - bd.textbbox((0, 0), name, font=fonts["sm"])[2] // 2, 316), name, font=fonts["sm"], fill=(255, 255, 255))
    bd.rounded_rectangle([120, 1690, 960, 1756], radius=33, outline=(60, 60, 66), width=2)
    bd.text((152, 1708), "iMessage", font=fonts["sm"], fill=(130, 130, 140))

    layouts = []
    y_cur = 400
    for who, txt, t_in in msgs:
        lines = wrap_lines(bd, txt, fonts["msg"], 620)
        mw = max(bd.textbbox((0, 0), ln, font=fonts["msg"])[2] for ln in lines)
        bw, bh = mw + 56, len(lines) * 44 + 36
        bx = (950 - bw) if who == "me" else 130
        layouts.append((who, lines, t_in, bx, y_cur, bw, bh))
        y_cur += bh + 22

    frames = []
    for f in range(int(dur * FPS)):
        t = f / FPS
        im = base.copy()
        d = ImageDraw.Draw(im)
        for who, lines, t_in, bx, by, bw, bh in layouts:
            if t < t_in:
                continue
            p = ease_out_back(min(1.0, (t - t_in) / 0.32))
            dy = int((1 - p) * 28)
            col = (10, 132, 255) if who == "me" else (38, 38, 42)
            d.rounded_rectangle([bx, by + dy, bx + bw, by + bh + dy], radius=28, fill=col)
            yt = by + 18 + dy
            for ln in lines:
                d.text((bx + 28, yt), ln, font=fonts["msg"], fill=(255, 255, 255))
                yt += 44
        if t >= 15.0:
            p = ease_out_back(min(1.0, (t - 15.0) / 0.4))
            pulse = 1.0 + 0.03 * math.sin((t - 15.0) * 6)
            cw = int(860 * p * pulse)
            ch = int(96 * p * pulse)
            cx0, cy0 = (W - cw) // 2, 1620 - ch // 2
            d.rounded_rectangle([cx0, cy0, cx0 + cw, cy0 + ch], radius=26, fill=(255, 88, 51))
            if p > 0.6:
                tw = d.textbbox((0, 0), "TRY FREE ON STYLIT", font=fonts["anton_md"])[2]
                d.text(((W - tw) // 2, cy0 + 20), "TRY FREE ON STYLIT", font=fonts["anton_md"], fill=(255, 255, 255))
        frames.append(im)
    return frames, dur, sfx


def render_dream_closet_frames(spec: tuple, fonts: dict) -> tuple[list[Image.Image], float, list[tuple[float, str]]]:
    title, hook, items, match_txt = spec
    dur = 16.0
    sfx = [(0.1, "pop"), (3.2, "tick"), (4.8, "tick"), (6.4, "tick"), (10.2, "chime"), (12.2, "send")]

    base = Image.new("RGB", (W, H), (16, 15, 34))
    bd = ImageDraw.Draw(base)
    bd.rounded_rectangle([64, 420, 1016, 1560], radius=28, fill=(23, 21, 43), outline=(255, 255, 255), width=5)
    bd.rectangle([68, 424, 1012, 496], fill=(124, 58, 237))
    bd.text((96, 444), "My Wardrobe · Stylit AI", font=fonts["sm"], fill=(255, 255, 255))

    frames = []
    for f in range(int(dur * FPS)):
        t = f / FPS
        im = base.copy()
        d = ImageDraw.Draw(im)

        hp = ease_out_back(min(1.0, max(0.0, (t - 0.1) / 0.4)))
        if hp > 0.05:
            hlines = wrap_lines(d, hook, fonts["md"], 840)
            hy = 130 + int((1 - hp) * -30)
            bh = len(hlines) * 52 + 44
            d.rounded_rectangle([72, hy, 1008, hy + bh], radius=26, fill=(255, 255, 255))
            yt = hy + 22
            for ln in hlines:
                tw = d.textbbox((0, 0), ln, font=fonts["md"])[2]
                d.text(((W - tw) // 2, yt), ln, font=fonts["md"], fill=(17, 17, 17))
                yt += 52

        for i, it in enumerate(items):
            t_in = 3.2 + i * 1.6
            if t >= t_in:
                p = ease_out_cubic(min(1.0, (t - t_in) / 0.4))
                dx = int((1 - p) * -60)
                cy = 550 + i * 165
                d.rounded_rectangle([110 + dx, cy, 970 + dx, cy + 135], radius=22, fill=(40, 36, 72), outline=(139, 92, 246), width=2)
                d.text((146 + dx, cy + 44), f"0{i+1}", font=fonts["sm"], fill=(167, 139, 250))
                d.text((230 + dx, cy + 32), it.upper(), font=fonts["anton_md"], fill=(255, 255, 255))

        if 7.8 <= t < 10.4:
            ang = int((t - 7.8) * 360) % 360
            d.arc([470, 1090, 610, 1230], start=ang, end=ang + 220, fill=(249, 115, 22), width=14)
            msg = f"Building {title}..."
            tw = d.textbbox((0, 0), msg, font=fonts["sm"])[2]
            d.text(((W - tw) // 2, 1260), msg, font=fonts["sm"], fill=(203, 213, 225))

        if t >= 10.2:
            d.rounded_rectangle([140, 1350, 940, 1450], radius=50, fill=(16, 185, 129))
            tw = d.textbbox((0, 0), match_txt, font=fonts["md"])[2]
            d.text(((W - tw) // 2, 1378), match_txt, font=fonts["md"], fill=(255, 255, 255))

        if t >= 12.2:
            tw = d.textbbox((0, 0), "STYLIT · DREAM CLOSET IRL", font=fonts["anton_lg"])[2]
            d.text(((W - tw) // 2, 1650), "STYLIT · DREAM CLOSET IRL", font=fonts["anton_lg"], fill=(253, 224, 71))

        frames.append(im)
    return frames, dur, sfx


def render_kinetic_frames(mode: str, spec: tuple, fonts: dict) -> tuple[list[Image.Image], float, list[tuple[float, str]]]:
    dur = 16.0
    sfx = [(0.1, "pop"), (3.0, "tick"), (5.4, "tick"), (7.8, "tick"), (12.0, "chime")]
    if mode == "nothing":
        hook, s1, s2, s3 = spec
        cards, accent, sub = [("01", s1), ("02", s2), ("03", s3)], (249, 115, 22), "STYLIT AI OUTFIT APP"
    elif mode == "beatsync":
        hook, words = spec
        cards, accent, sub = [(f"0{i+1}", w) for i, w in enumerate(words[:4])], (6, 182, 212), "BUILT WITH STYLIT"
    elif mode == "poll":
        hook, opts, scores = spec
        cards, accent, sub = [(f"{scores[i]}%", opts[i]) for i in range(4)], (236, 72, 153), "COMMENT YOUR PICK · STYLIT"
    else:
        hook, p1, p2 = spec
        cards, accent, sub = [("01", p1), ("02", p2), ("03", "Try Stylit Free Today")], (16, 185, 129), "STYLIT VIRTUAL TRY-ON"

    base = Image.new("RGB", (W, H), (11, 15, 25))
    frames = []
    for f in range(int(dur * FPS)):
        t = f / FPS
        im = base.copy()
        d = ImageDraw.Draw(im)

        hp = ease_out_cubic(min(1.0, max(0.0, (t - 0.1) / 0.4)))
        if hp > 0.05:
            hy = 160 + int((1 - hp) * 30)
            d.rectangle([64, hy, 80, hy + 200], fill=accent)
            hlines = wrap_lines(d, hook.upper(), fonts["anton_lg"], 880)
            yt = hy
            for ln in hlines:
                d.text((104, yt), ln, font=fonts["anton_lg"], fill=(255, 255, 255))
                yt += 84

        for i, (badge, txt) in enumerate(cards):
            t_in = 3.0 + i * 2.2
            if t >= t_in:
                p = ease_out_back(min(1.0, (t - t_in) / 0.38))
                dy = int((1 - p) * 24)
                cy = 520 + i * 230 + dy
                d.rounded_rectangle([64, cy, 1016, cy + 180], radius=28, fill=(24, 30, 46), outline=(55, 65, 81), width=2)
                d.rounded_rectangle([96, cy + 44, 240, cy + 136], radius=18, fill=accent)
                bw = d.textbbox((0, 0), badge, font=fonts["anton_md"])[2]
                d.text((168 - bw // 2, cy + 60), badge, font=fonts["anton_md"], fill=(11, 15, 25))
                d.text((274, cy + 62), txt, font=fonts["md"], fill=(248, 250, 252))

        if t >= 12.0:
            d.rounded_rectangle([96, 1580, 984, 1700], radius=28, fill=(255, 255, 255))
            tw = d.textbbox((0, 0), sub, font=fonts["anton_md"])[2]
            d.text(((W - tw) // 2, 1612), sub, font=fonts["anton_md"], fill=(11, 15, 25))

        frames.append(im)
    return frames, dur, sfx


def encode_frames_with_audio(frames: list[Image.Image], dur: float, sfx_events: list[tuple[float, str]], music_path: Path, sfx_map: dict[str, Path], out_mp4: Path) -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        raw_mp4 = Path(tmp) / "raw.mp4"
        ff = subprocess.Popen(
            ["ffmpeg", "-y", "-f", "rawvideo", "-vcodec", "rawvideo", "-s", f"{W}x{H}", "-pix_fmt", "rgb24",
             "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", str(raw_mp4)],
            stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        for im in frames:
            ff.stdin.write(im.tobytes())
        ff.stdin.close()
        ff.wait()

        inputs = ["-i", str(raw_mp4), "-stream_loop", "-1", "-i", str(music_path)]
        filter_parts = [f"[1:a]atrim=0:{dur},volume=0.14[mus]"]
        mix_labels = ["[mus]"]
        for si, (st, sname) in enumerate(sfx_events):
            inputs += ["-i", str(sfx_map[sname])]
            ms = int(st * 1000)
            filter_parts.append(f"[{si + 2}:a]adelay={ms}|{ms},volume=0.85[s{si}]")
            mix_labels.append(f"[s{si}]")
        filter_parts.append(f"{''.join(mix_labels)}amix=inputs={len(mix_labels)}:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[aout]")
        subprocess.run(
            ["ffmpeg", "-y", *inputs, "-filter_complex", ";".join(filter_parts), "-map", "0:v", "-map", "[aout]",
             "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", str(out_mp4)],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", type=str, default="")
    args = ap.parse_args()

    fonts = {
        "sm": ImageFont.truetype(str(FONTS_DIR / "Lato-Black.ttf"), 28),
        "msg": ImageFont.truetype(str(FONTS_DIR / "Lato-Black.ttf"), 34),
        "md": ImageFont.truetype(str(FONTS_DIR / "Lato-Black.ttf"), 40),
        "anton_md": ImageFont.truetype(str(FONTS_DIR / "Anton-Regular.ttf"), 48),
        "anton_lg": ImageFont.truetype(str(FONTS_DIR / "Anton-Regular.ttf"), 70),
    }
    sfx_map = ensure_sfx()
    musics = sorted(MUSIC_DIR.glob("*.mp3"))

    jobs = (
        [("imessage", s) for s in IMESSAGE_REELS]
        + [("dream_closet", s) for s in DREAM_CLOSET_REELS]
        + [("nothing", s) for s in NOTHING_TO_WEAR_REELS]
        + [("beatsync", s) for s in BEAT_SYNC_REELS]
        + [("poll", s) for s in POLL_REELS]
        + [("return_hack", s) for s in RETURN_HACK_REELS]
    )
    only_set = {int(x.strip()) for x in args.only.split(",") if x.strip()} if args.only else set()
    manifest = []

    for idx, (kind, spec) in enumerate(jobs, 1):
        out_mp4 = OUT_DIR / f"stylit-reel-{idx}.mp4"
        manifest.append({"id": idx, "file": out_mp4.name, "format": kind, "caption": f"{spec[0]} — Try it on Stylit! #Stylit #AIOutfit #OOTD"})
        if only_set and idx not in only_set:
            continue
        if kind == "imessage":
            frames, dur, sfx = render_imessage_frames(spec, fonts)
        elif kind == "dream_closet":
            frames, dur, sfx = render_dream_closet_frames(spec, fonts)
        else:
            frames, dur, sfx = render_kinetic_frames(kind, spec, fonts)
        encode_frames_with_audio(frames, dur, sfx, musics[(idx - 1) % len(musics)], sfx_map, out_mp4)
        print(f"[{idx}/35] Built {out_mp4.name} ({kind}, {dur}s)", flush=True)

    (OUT_DIR.parent / "stylit_manifest.json").write_text(json.dumps(manifest, indent=2))
    print("DONE STYLIT 35!")


if __name__ == "__main__":
    main()
