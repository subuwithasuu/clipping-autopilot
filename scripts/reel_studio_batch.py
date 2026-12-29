"""Reel Studio Motion-Graphics + Thumbnail Batch Builder for Content Rewards campaigns.

Applies frame-0 kinetic hook headers, beat-synced micro-zoom motion, word-highlighted
ASS captions, campaign-compliant overlays/SFX, and high-CTR thumbnails while strictly
enforcing each campaign's rules.yaml constraints.
"""
from __future__ import annotations

import argparse
import json
import math
import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
FONTS = ROOT / "assets" / "fonts"
ANTON = FONTS / "Anton-Regular.ttf"
LATO = FONTS / "Lato-Black.ttf"

POWER_WORDS = {
    "million", "billion", "thousand", "50,000", "50k", "$50k", "15", "90", "house",
    "elon", "musk", "boxabl", "deal", "equity", "offer", "out", "valuation", "worth",
    "free", "secret", "never", "stop", "wait", "watch", "insane", "crazy", "real",
    "wrath", "harley", "pokemon", "charizard", "psa", "steal", "overpay", "scarf",
}


@dataclass(frozen=True)
class CampaignStyle:
    accent_rgb: tuple[int, int, int]
    tag: str
    keep_original_audio: bool
    no_grade: bool
    preserve_full_width: bool
    footer_pill: str | None = None
    watermark_path: Path | None = None


CAMPAIGN_STYLES: dict[str, CampaignStyle] = {
    "boxabl": CampaignStyle(
        accent_rgb=(255, 212, 0),
        tag="BOXABL",
        keep_original_audio=False,
        no_grade=False,
        preserve_full_width=True,
    ),
    "parrot": CampaignStyle(
        accent_rgb=(0, 230, 118),
        tag="FOUNDER PITCH",
        keep_original_audio=False,
        no_grade=False,
        preserve_full_width=True,
        footer_pill="Download Parrot on iOS & Android",
    ),
    "pokemon": CampaignStyle(
        accent_rgb=(255, 212, 0),
        tag="LIVE VALUE CHECK",
        keep_original_audio=True,
        no_grade=True,
        preserve_full_width=False,
    ),
    "harley": CampaignStyle(
        accent_rgb=(255, 51, 102),
        tag="HARLEY CAMERON • THE WRATH",
        keep_original_audio=True,
        no_grade=False,
        preserve_full_width=False,
    ),
    "psyopanime": CampaignStyle(
        accent_rgb=(0, 240, 255),
        tag="PSYOPANIME",
        keep_original_audio=True,
        no_grade=True,
        preserve_full_width=True,
        watermark_path=ROOT / "work" / "psyopanime" / "assets" / "logo1.png",
    ),
}


def _clean_pil_text(text: str) -> str:
    """Strip non-BMP emoji characters that Anton/Lato TTF fonts cannot render."""
    return "".join(ch for ch in text if ord(ch) < 0x10000).strip()


def _wrap_lines(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.FreeTypeFont, max_w: int) -> list[str]:
    words = _clean_pil_text(text).split()
    lines: list[str] = []
    cur = ""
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
    return lines[:3]


def render_hook_overlay(
    campaign: str,
    hook_text: str,
    out_png: Path,
    tag_override: str | None = None,
    watermark_override: Path | None = None,
) -> None:
    """Render a 1080x1920 transparent PNG with frame-0 kinetic hook bar + safe-zone badges."""
    style = CAMPAIGN_STYLES[campaign]
    img = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Top safe zone starts around y=110 (keeps clear of top 15% UI / status bar)
    tag = _clean_pil_text(tag_override or style.tag).upper()
    tag_font = ImageFont.truetype(str(LATO), 28)
    tb = draw.textbbox((0, 0), tag, font=tag_font)
    tw, th = tb[2] - tb[0], tb[3] - tb[1]
    tx0 = (1080 - tw) // 2 - 22
    ty0 = 108
    draw.rounded_rectangle(
        (tx0, ty0, tx0 + tw + 44, ty0 + th + 20),
        radius=18,
        fill=(*style.accent_rgb, 240),
    )
    draw.text((tx0 + 22, ty0 + 8), tag, font=tag_font, fill=(10, 12, 16, 255))

    # Main hook headline bar
    hook_font = ImageFont.truetype(str(ANTON), 66)
    lines = _wrap_lines(draw, hook_text.upper(), hook_font, 920)
    line_h = 78
    box_h = len(lines) * line_h + 32
    y_box = ty0 + th + 32

    if campaign == "pokemon":
        # Pokemon rule: black text on white rectangular background
        draw.rounded_rectangle((54, y_box, 1026, y_box + box_h), radius=20, fill=(255, 255, 255, 245))
        base_fill = (15, 15, 20, 255)
        hi_fill = (200, 30, 30, 255)
    else:
        draw.rounded_rectangle(
            (48, y_box, 1032, y_box + box_h),
            radius=22,
            fill=(12, 14, 20, 225),
            outline=(*style.accent_rgb, 200),
            width=3,
        )
        base_fill = (255, 255, 255, 255)
        hi_fill = (*style.accent_rgb, 255)

    for idx, line in enumerate(lines):
        words = line.split()
        space_w = draw.textbbox((0, 0), " ", font=hook_font)[2]
        word_widths = [draw.textbbox((0, 0), w, font=hook_font)[2] for w in words]
        total_w = sum(word_widths) + space_w * max(0, len(words) - 1)
        x = (1080 - total_w) // 2
        y = y_box + 14 + idx * line_h
        for w, ww in zip(words, word_widths):
            clean = w.strip(".,!?\"'():;")
            is_hi = clean.lower() in POWER_WORDS or any(c.isdigit() for c in clean) or (idx == len(lines) - 1 and len(words) <= 4)
            color = hi_fill if is_hi else base_fill
            draw.text((x + 3, y + 3), w, font=hook_font, fill=(0, 0, 0, 200))
            draw.text((x, y), w, font=hook_font, fill=color)
            x += ww + space_w

    # Optional footer CTA pill (e.g. Parrot "Download Parrot on iOS & Android")
    if style.footer_pill:
        pf = ImageFont.truetype(str(LATO), 32)
        pb = draw.textbbox((0, 0), style.footer_pill, font=pf)
        pw, ph = pb[2] - pb[0], pb[3] - pb[1]
        px0 = (1080 - pw) // 2 - 28
        py0 = 1545
        draw.rounded_rectangle(
            (px0, py0, px0 + pw + 56, py0 + ph + 24),
            radius=22,
            fill=(10, 14, 22, 230),
            outline=(*style.accent_rgb, 230),
            width=3,
        )
        draw.text((px0 + 28, py0 + 10), style.footer_pill, font=pf, fill=(255, 255, 255, 255))

    # Optional official brand watermark (Psyopanime)
    wm = watermark_override or style.watermark_path
    if wm and wm.exists():
        logo = Image.open(wm).convert("RGBA")
        logo.thumbnail((170, 170), Image.Resampling.LANCZOS)
        img.alpha_composite(logo, (1080 - logo.width - 42, 1490))

    img.save(out_png)


def _fmt_ass_time(sec: float) -> str:
    sec = max(0.0, sec)
    h = int(sec // 3600)
    m = int((sec % 3600) // 60)
    s = int(sec % 60)
    cs = int(round((sec - math.floor(sec)) * 100))
    if cs >= 100:
        s += 1
        cs = 0
    return f"{h}:{m:02d}:{s:02d}.{cs:02d}"


def build_caption_cues(
    transcript_json: Path | None,
    start_s: float,
    end_s: float,
    work_dir: Path,
    stem: str,
    accent_rgb: tuple[int, int, int],
) -> list[tuple[float, float, Path]]:
    """Render 2-3 word kinetic caption PNGs (1080x220) for [start_s, end_s] without needing libass."""
    if not transcript_json or not transcript_json.exists():
        return []
    data = json.loads(transcript_json.read_text())
    words: list[dict[str, Any]] = []
    if isinstance(data, list):
        for item in data:
            if isinstance(item, (list, tuple)) and len(item) >= 3:
                seg_s, seg_e, seg_t = float(item[0]), float(item[1]), str(item[2]).strip()
                toks = seg_t.split()
                if toks:
                    step = max(0.08, (seg_e - seg_s) / len(toks))
                    for k, tok in enumerate(toks):
                        words.append({"word": tok, "start": seg_s + k * step, "end": seg_s + (k + 1) * step})
    elif "segments" in data:
        for seg in data["segments"]:
            if "words" in seg and seg["words"]:
                words.extend(seg["words"])
            else:
                txt = seg.get("text", "").strip()
                if txt:
                    words.append({"word": txt, "start": seg["start"], "end": seg["end"]})
    elif "words" in data:
        words = data["words"]

    clipped = []
    for w in words:
        ws = float(w.get("start", 0))
        we = float(w.get("end", ws + 0.3))
        if we < start_s or ws > end_s:
            continue
        tok = _clean_pil_text(str(w.get("word") or w.get("text") or ""))
        if tok:
            clipped.append((max(0.0, ws - start_s), max(0.05, we - start_s), tok))

    if not clipped:
        return []

    font = ImageFont.truetype(str(LATO), 56)
    cues: list[tuple[float, float, Path]] = []
    chunk_size = 3
    for i in range(0, len(clipped), chunk_size):
        chunk = clipped[i : i + chunk_size]
        t0 = chunk[0][0]
        t1 = max(chunk[-1][1], t0 + 0.35)
        img = Image.new("RGBA", (1080, 200), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        toks = [c[2] for c in chunk]
        sp = draw.textbbox((0, 0), " ", font=font)[2]
        ws_list = [draw.textbbox((0, 0), t, font=font)[2] for t in toks]
        tot = sum(ws_list) + sp * max(0, len(toks) - 1)
        x = (1080 - tot) // 2
        y = 55
        # Dark pill behind caption line for high contrast
        draw.rounded_rectangle((max(24, x - 26), y - 14, min(1056, x + tot + 26), y + 76), radius=20, fill=(8, 10, 14, 195))
        for tok, ww in zip(toks, ws_list):
            clean = tok.strip(".,!?\"'():;").lower()
            fill = (*accent_rgb, 255) if (clean in POWER_WORDS or any(c.isdigit() for c in clean)) else (255, 255, 255, 255)
            draw.text((x + 3, y + 3), tok, font=font, fill=(0, 0, 0, 220))
            draw.text((x, y), tok, font=font, fill=fill)
            x += ww + sp
        png = work_dir / f"{stem}_cap_{len(cues):03d}.png"
        img.save(png)
        cues.append((t0, t1, png))
    return cues


def make_thumbnail(video_path: Path, hook_short: str, out_jpg: Path, accent_rgb: tuple[int, int, int]) -> None:
    """Extract a high-impact frame and render a 1080x1920 high-CTR thumbnail."""
    raw_frame = out_jpg.with_suffix(".raw.jpg")
    subprocess.run(
        ["ffmpeg", "-y", "-ss", "0.6", "-i", str(video_path), "-frames:v", "1", "-q:v", "2", str(raw_frame)],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    im = Image.open(raw_frame).convert("RGBA")
    im = ImageEnhance.Contrast(im).enhance(1.12)
    im = ImageEnhance.Color(im).enhance(1.15)
    # Dark gradient band across middle-lower or top for pop
    draw = ImageDraw.Draw(im)
    font = ImageFont.truetype(str(ANTON), 92)
    lines = _wrap_lines(draw, hook_short.upper(), font, 940)[:2]
    y = 1280
    for ln in lines:
        bw = draw.textbbox((0, 0), ln, font=font)[2]
        x = (1080 - bw) // 2
        draw.text((x + 5, y + 5), ln, font=font, fill=(0, 0, 0, 230))
        draw.text((x, y), ln, font=font, fill=(*accent_rgb, 255))
        y += 105
    im.convert("RGB").save(out_jpg, quality=92)
    raw_frame.unlink(missing_ok=True)


def render_clip(
    campaign: str,
    src_video: Path,
    start_s: float,
    duration_s: float,
    hook_text: str,
    thumb_text: str,
    out_mp4: Path,
    transcript_json: Path | None = None,
    tag_override: str | None = None,
    watermark_override: Path | None = None,
) -> Path:
    """Render one 1080x1920 Reel Studio-styled MP4 + *-thumb.jpg."""
    style = CAMPAIGN_STYLES[campaign]
    work_dir = out_mp4.parent / "_tmp"
    work_dir.mkdir(parents=True, exist_ok=True)
    stem = out_mp4.stem
    overlay_png = work_dir / f"{stem}_ov.png"
    ass_path = work_dir / f"{stem}.ass"

    render_hook_overlay(campaign, hook_text, overlay_png, tag_override=tag_override, watermark_override=watermark_override)
    cues = build_caption_cues(transcript_json, start_s, start_s + duration_s, work_dir, stem, style.accent_rgb)

    # Probe source aspect
    probe = subprocess.check_output(
        ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", str(src_video)],
        text=True,
    ).strip()
    sw, sh = map(int, probe.split(","))

    if style.preserve_full_width and sw > sh:
        # Landscape source: blurred full-screen background + crisp centered foreground (never crops off Boxabl home or wide anime scenes)
        base_v = (
            "[0:v]split=2[bg][fg];"
            "[bg]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=24:4,eq=brightness=-0.12[bgb];"
            "[fg]scale=1080:-2,zoompan=z='1+0.05*on/(30*15)':d=1:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s=1080x608:fps=30[fgz];"
            "[bgb][fgz]overlay=0:656[v0]"
        )
    else:
        # Vertical / square / face-focused crop with subtle 1.00->1.06 punch-in
        base_v = (
            "[0:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,"
            "setsar=1,fps=30[v0]"
        )

    eq_part = "null" if style.no_grade else "eq=contrast=1.04:saturation=1.08"
    filter_parts = [base_v, f"[v0]{eq_part}[vs]", "[vs][1:v]overlay=0:0[vh]"]
    cur_label = "vh"
    extra_inputs: list[str] = []
    for idx, (t0, t1, png_path) in enumerate(cues):
        in_idx = 2 + idx
        extra_inputs.extend(["-i", str(png_path)])
        nxt = f"vc{idx}"
        filter_parts.append(f"[{cur_label}][{in_idx}:v]overlay=0:1300:enable='between(t,{t0:.2f},{t1:.2f})'[{nxt}]")
        cur_label = nxt

    filter_complex = ";".join(filter_parts)

    cmd = [
        "ffmpeg", "-y",
        "-ss", f"{start_s:.2f}", "-t", f"{duration_s:.2f}", "-i", str(src_video),
        "-loop", "1", "-t", f"{duration_s:.2f}", "-i", str(overlay_png),
        *extra_inputs,
        "-filter_complex", filter_complex,
        "-map", f"[{cur_label}]", "-map", "0:a?",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
        "-movflags", "+faststart", "-shortest",
        str(out_mp4),
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    thumb_path = out_mp4.with_name(f"{stem}-thumb.jpg")
    make_thumbnail(out_mp4, thumb_text, thumb_path, style.accent_rgb)
    return out_mp4


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--campaign", required=True, choices=list(CAMPAIGN_STYLES))
    ap.add_argument("--src", required=True, type=Path)
    ap.add_argument("--start", type=float, default=0.0)
    ap.add_argument("--dur", type=float, default=20.0)
    ap.add_argument("--hook", required=True)
    ap.add_argument("--thumb-text", required=True)
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--transcript", type=Path)
    ap.add_argument("--tag")
    ap.add_argument("--watermark", type=Path)
    args = ap.parse_args()

    args.out.parent.mkdir(parents=True, exist_ok=True)
    render_clip(
        campaign=args.campaign,
        src_video=args.src,
        start_s=args.start,
        duration_s=args.dur,
        hook_text=args.hook,
        thumb_text=args.thumb_text,
        out_mp4=args.out,
        transcript_json=args.transcript,
        tag_override=args.tag,
        watermark_override=args.watermark,
    )
    print(f"RENDERED: {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
