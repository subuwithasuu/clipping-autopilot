"""Build 35 rule-compliant 1080x1920 reels for Peptides Academy (Pillow + FFmpeg)."""
from __future__ import annotations

import json
import subprocess
import tempfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
KIT_DIR = ROOT / "campaigns" / "peptides-academy" / "source" / "kit" / "peptides-academy-creator-kit"
RAW_DIR = KIT_DIR / "raw-screens"
BRAND_DIR = KIT_DIR / "brand"
OUT_DIR = ROOT / "work" / "peptides" / "finals"
SFX_DIR = ROOT / "work" / "stylit" / "sfx"
FONTS_DIR = ROOT / "assets" / "fonts"
MUSIC_DIR = ROOT / "assets" / "music"

W, H, FPS = 1080, 1920, 30

# 35 distinct educational angles (100% compliant: education only, no dosing, no medical claims, no "for beginners")
ANGLES = [
    ("Duolingo, but for peptide science", "Peptides Academy turns complex research into 5-min lessons", "Real quizzes + daily streaks", "01-welcome.png", "02-home.png", "10-streak.png"),
    ("Your body already makes peptides", "Insulin, oxytocin, and endorphins are all peptides", "Learn the real biology in Peptides Academy", "02-home.png", "05-lesson-card-oxytocin.png", "09-lesson-complete.png"),
    ("Melatonin is NOT a peptide", "Here is what actually counts as a peptide", "Amino acid chains vs hormones explained", "04-lesson-card-melatonin.png", "03-quiz-question.png", "10-streak.png"),
    ("Oxytocin is only 9 amino acids long", "Small chain, huge signaling role in the body", "Interactive lessons inside Peptides Academy", "05-lesson-card-oxytocin.png", "07-lesson-card-signal-grows.png", "09-lesson-complete.png"),
    ("How a peptide actually sends a signal", "Think of it like a key fitting a specific lock", "Visualized step-by-step in Peptides Academy", "06-lesson-card-key-and-lock.png", "07-lesson-card-signal-grows.png", "08-match-game.png"),
    ("Saw a peptide online and felt lost?", "Check what the actual research says first", "Blorb AI explains the evidence in plain English", "12-blorb-answers-bpc-157.png", "11-blorb-study-tools.png", "09-lesson-complete.png"),
    ("Insulin is a peptide — I didn't know that", "51 amino acids acting as a cellular messenger", "Daily bite-sized biology on Peptides Academy", "02-home.png", "06-lesson-card-key-and-lock.png", "10-streak.png"),
    ("Why your body needs tiny amounts", "Signal amplification: 1 peptide triggers a cascade", "Learn cellular signaling in 3 minutes", "07-lesson-card-signal-grows.png", "03-quiz-question.png", "09-lesson-complete.png"),
    ("Fact-checking peptide hype online", "Separate real peer-reviewed science from noise", "Use Blorb inside Peptides Academy", "11-blorb-study-tools.png", "12-blorb-answers-bpc-157.png", "02-home.png"),
    ("Endorphins are peptides too", "Short amino acid chains your brain produces naturally", "Explore every lesson on Peptides Academy", "03-quiz-question.png", "05-lesson-card-oxytocin.png", "10-streak.png"),
    ("A peptide is a message to your cells", "Receptors read the sequence like a barcode", "Key-and-lock biology made visual", "06-lesson-card-key-and-lock.png", "02-home.png", "08-match-game.png"),
    ("Learn peptide science in 5 mins a day", "Short cards, quick quizzes, zero fluff", "Track your streak in Peptides Academy", "01-welcome.png", "08-match-game.png", "10-streak.png"),
    ("Peptides vs proteins: what's the difference?", "Length of the amino acid chain changes everything", "Master the basics on Peptides Academy", "02-home.png", "04-lesson-card-melatonin.png", "09-lesson-complete.png"),
    ("What nobody explains about cell receptors", "Why one messenger only triggers one target", "Interactive match games in Peptides Academy", "08-match-game.png", "06-lesson-card-key-and-lock.png", "10-streak.png"),
    ("How one signal multiplies inside a cell", "Cascade signaling explained visually", "Free daily lessons on Peptides Academy", "07-lesson-card-signal-grows.png", "09-lesson-complete.png", "01-welcome.png"),
    ("Testing my biology knowledge with quizzes", "Active recall beats passive scrolling", "Quiz mode inside Peptides Academy", "03-quiz-question.png", "08-match-game.png", "10-streak.png"),
    ("Why amino acid order matters so much", "Swap one link and the message changes completely", "Visual cards in Peptides Academy", "05-lesson-card-oxytocin.png", "06-lesson-card-key-and-lock.png", "09-lesson-complete.png"),
    ("Built a 7-day science learning streak", "5 minutes every morning before coffee", "Peptides Academy makes research fun", "10-streak.png", "02-home.png", "03-quiz-question.png"),
    ("How Blorb summarizes peptide studies", "Ask a question, get evidence-backed clarity", "Research assistant inside Peptides Academy", "11-blorb-study-tools.png", "04-lesson-card-melatonin.png", "09-lesson-complete.png"),
    ("Learning the science before the hype", "Understand how molecules actually communicate", "Peptides Academy on iOS & Android", "01-welcome.png", "07-lesson-card-signal-grows.png", "12-blorb-answers-bpc-157.png"),
    ("3 natural peptides inside your body", "Insulin, oxytocin, and endorphins explained", "Daily micro-lessons on Peptides Academy", "05-lesson-card-oxytocin.png", "02-home.png", "10-streak.png"),
    ("Why melatonin gets confused with peptides", "Different chemical family, different pathway", "Clear science breakdowns on Peptides Academy", "04-lesson-card-melatonin.png", "06-lesson-card-key-and-lock.png", "03-quiz-question.png"),
    ("Match-game review for faster memory", "Pair terms and concepts in 30 seconds", "Gamified learning on Peptides Academy", "08-match-game.png", "09-lesson-complete.png", "10-streak.png"),
    ("What happens after a peptide binds?", "The lock turns and the cell responds", "Step-by-step in Peptides Academy", "06-lesson-card-key-and-lock.png", "07-lesson-card-signal-grows.png", "03-quiz-question.png"),
    ("Checking how thin the evidence really is", "Not every trending topic has strong human data", "Blorb study tools in Peptides Academy", "12-blorb-answers-bpc-157.png", "11-blorb-study-tools.png", "08-match-game.png"),
    ("Replacing doomscrolling with 1 lesson", "5 minutes of real biochemistry each day", "Peptides Academy keeps you consistent", "09-lesson-complete.png", "10-streak.png", "01-welcome.png"),
    ("How cells hear tiny molecular whispers", "Signal amplification inside the body", "Visualized inside Peptides Academy", "07-lesson-card-signal-grows.png", "05-lesson-card-oxytocin.png", "02-home.png"),
    ("Quick quiz: can you pass Lesson 1?", "Test yourself on peptide fundamentals", "Free on Peptides Academy", "03-quiz-question.png", "04-lesson-card-melatonin.png", "09-lesson-complete.png"),
    ("Understanding peptide research in plain English", "No dense textbook jargon required", "Peptides Academy study tools", "11-blorb-study-tools.png", "01-welcome.png", "08-match-game.png"),
    ("Why tiny chains carry big instructions", "9 amino acids is enough for oxytocin", "Learn more in Peptides Academy", "05-lesson-card-oxytocin.png", "03-quiz-question.png", "10-streak.png"),
    ("From curiosity to real biology literacy", "One short lesson + one quick quiz daily", "Peptides Academy on iOS & Android", "02-home.png", "08-match-game.png", "09-lesson-complete.png"),
    ("What a cell receptor actually looks for", "Shape + charge = exact molecular match", "Key & lock lesson on Peptides Academy", "06-lesson-card-key-and-lock.png", "01-welcome.png", "10-streak.png"),
    ("Fact-checking social media science claims", "Always ask where the evidence comes from", "Blorb AI inside Peptides Academy", "12-blorb-answers-bpc-157.png", "04-lesson-card-melatonin.png", "02-home.png"),
    ("How daily streaks lock in knowledge", "Consistency beats cramming every time", "Peptides Academy learning tracker", "10-streak.png", "07-lesson-card-signal-grows.png", "09-lesson-complete.png"),
    ("Peptides explained like a game", "Visual lessons, quizzes, and research tools", "Try Peptides Academy free today", "01-welcome.png", "03-quiz-question.png", "11-blorb-study-tools.png"),
]


def wrap_lines(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.FreeTypeFont, max_w: int) -> list[str]:
    words, lines, cur = text.split(), [], ""
    for w in words:
        test = f"{cur} {w}".strip()
        if draw.textbbox((0, 0), test, font=font)[2] <= max_w:
            cur = test
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def load_phone_card(img_path: Path, target_w: int = 620, target_h: int = 1220) -> Image.Image:
    im = Image.open(img_path).convert("RGBA")
    im = im.resize((target_w, target_h), Image.Resampling.LANCZOS)
    mask = Image.new("L", (target_w, target_h), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, target_w, target_h], radius=44, fill=255)
    out = Image.new("RGBA", (target_w, target_h), (0, 0, 0, 0))
    out.paste(im, (0, 0), mask)
    return out


def make_slide(bg_col: tuple, accent: tuple, header: str, sub: str, screen_path: Path | None, mascot: Image.Image | None, out_png: Path, fonts: dict) -> None:
    im = Image.new("RGB", (W, H), bg_col)
    d = ImageDraw.Draw(im)

    # Top brand badge
    d.rounded_rectangle([310, 86, 770, 146], radius=30, fill=accent)
    bw = d.textbbox((0, 0), "PEPTIDES ACADEMY", font=fonts["sm"])[2]
    d.text(((W - bw) // 2, 100), "PEPTIDES ACADEMY", font=fonts["sm"], fill=(11, 15, 25))

    # Headline
    hlines = wrap_lines(d, header, fonts["lg"], 900)
    y = 185
    for ln in hlines:
        tw = d.textbbox((0, 0), ln, font=fonts["lg"])[2]
        d.text(((W - tw) // 2, y), ln, font=fonts["lg"], fill=(255, 255, 255))
        y += 72

    # Subtitle
    slines = wrap_lines(d, sub, fonts["md"], 880)
    y += 14
    for ln in slines:
        tw = d.textbbox((0, 0), ln, font=fonts["md"])[2]
        d.text(((W - tw) // 2, y), ln, font=fonts["md"], fill=(203, 213, 225))
        y += 48

    # App screenshot in upper-middle/center (always visible >= 3s & in first 5s!)
    if screen_path is not None:
        card = load_phone_card(screen_path, 600, 1180)
        cx, cy = (W - 600) // 2, 540
        d.rounded_rectangle([cx - 8, cy - 8, cx + 608, cy + 1188], radius=50, outline=accent, width=6)
        im.paste(card, (cx, cy), card)

    if mascot is not None:
        m = mascot.resize((210, 210), Image.Resampling.LANCZOS)
        im.paste(m, (810, 1580), m)

    im.save(out_png)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    fonts = {
        "sm": ImageFont.truetype(str(FONTS_DIR / "Lato-Black.ttf"), 28),
        "md": ImageFont.truetype(str(FONTS_DIR / "Lato-Black.ttf"), 36),
        "lg": ImageFont.truetype(str(FONTS_DIR / "Anton-Regular.ttf"), 62),
    }
    musics = sorted(MUSIC_DIR.glob("*.mp3"))
    mascots = sorted(BRAND_DIR.glob("blorb-*.png"))
    palettes = [
        ((12, 18, 32), (56, 189, 248)),
        ((17, 24, 39), (52, 211, 153)),
        ((24, 16, 40), (167, 139, 250)),
        ((15, 23, 42), (251, 191, 36)),
    ]
    manifest = []

    for idx, (hook, s2_txt, s3_txt, scr1, scr2, scr3) in enumerate(ANGLES, 1):
        bg, acc = palettes[(idx - 1) % len(palettes)]
        mascot = Image.open(mascots[(idx - 1) % len(mascots)]).convert("RGBA") if mascots else None
        out_mp4 = OUT_DIR / f"peptides-reel-{idx}.mp4"
        mus = musics[(idx - 1) % len(musics)]

        with tempfile.TemporaryDirectory() as tmp:
            tp = Path(tmp)
            p1, p2, p3, p4 = tp / "s1.png", tp / "s2.png", tp / "s3.png", tp / "s4.png"
            # Slide 1 (0-4s): Hook + real app screen ALREADY visible in first 5s!
            make_slide(bg, acc, hook, "Swipe or watch to see how it works", RAW_DIR / scr1, mascot, p1, fonts)
            # Slide 2 (4-9s): Educational fact + different real app screen
            make_slide(bg, acc, s2_txt, "Peptides Academy · Science in 5 mins/day", RAW_DIR / scr2, None, p2, fonts)
            # Slide 3 (9-14s): Interactive quiz / streak / Blorb screen
            make_slide(bg, acc, s3_txt, "Real lessons, quizzes & research tools", RAW_DIR / scr3, mascot, p3, fonts)
            # Slide 4 (14-18s): CTA slide
            make_slide(bg, acc, "LEARN PEPTIDE SCIENCE DAILY", "Free on iOS & Android · Peptides Academy", RAW_DIR / scr1, mascot, p4, fonts)

            # Smooth xfade transitions across 4 slides (total ~16.5s) + -14 LUFS music
            cmd = [
                "ffmpeg", "-y",
                "-loop", "1", "-t", "4.5", "-i", str(p1),
                "-loop", "1", "-t", "5.0", "-i", str(p2),
                "-loop", "1", "-t", "5.0", "-i", str(p3),
                "-loop", "1", "-t", "4.0", "-i", str(p4),
                "-stream_loop", "-1", "-i", str(mus),
                "-filter_complex",
                "[0:v][1:v]xfade=transition=slideleft:duration=0.4:offset=4.1[v01];"
                "[v01][2:v]xfade=transition=slideleft:duration=0.4:offset=8.7[v02];"
                "[v02][3:v]xfade=transition=fade:duration=0.4:offset=13.3,format=yuv420p[vout];"
                "[4:a]atrim=0:16.9,volume=0.35,loudnorm=I=-14:TP=-1.5:LRA=11[aout]",
                "-map", "[vout]", "-map", "[aout]",
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-r", "30",
                "-c:a", "aac", "-b:a", "192k", "-shortest", str(out_mp4),
            ]
            subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

        print(f"[{idx}/35] Built {out_mp4.name}", flush=True)
        manifest.append({
            "id": idx,
            "file": out_mp4.name,
            "hook": hook,
            "screens": [scr1, scr2, scr3],
            "caption": f"{hook}. Learning peptide science in 5 minutes a day with Peptides Academy #ad #peptides #science #edutok",
        })

    (OUT_DIR.parent / "peptides_manifest.json").write_text(json.dumps(manifest, indent=2))
    print("DONE PEPTIDES 35!")


if __name__ == "__main__":
    main()
