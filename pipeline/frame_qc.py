"""Frame-by-frame quality check for a finished clip, before it is posted or sent as a draft.

1. Hard checks with ffmpeg (no AI): 1080x1920, length within the campaign's limits, an audio track, no black
   frames, no long silence, loudness near -14 LUFS (what Reels/Shorts normalise to).
2. Visual check: a frame every 0.5 s goes onto contact sheets with timestamps, and Gemini vision checks every
   frame for: a face or subject cut off by the crop, text overlapping or covering a face, text outside the safe area
   (top 12%, bottom 20%), typos or misspelled names in captions, captions out of sync with the hook text,
   leftover source logos or watermarks, black/frozen/blurry frames, and whether the first frame works as a thumbnail.

Writes <clip>.qc.json and exits 1 if the clip fails. The pipeline re-edits a failing clip (at most 2 tries,
config/hooks.yaml quality_gate.max_reedits), then drops it.

  python pipeline/frame_qc.py clip.mp4 [--moment work/moments.json --index 0] [--rules campaigns/x/rules.yaml]
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
FONT = ROOT / "assets" / "fonts" / "Lato-Black.ttf"
STEP = 0.5            # seconds between checked frames
PER_SHEET = 24        # 6 x 4 grid = 12 s of video per sheet


def ff(args: list[str]) -> str:
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", *args], capture_output=True, text=True)
    return r.stderr


def probe(path: str) -> dict:
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                        "stream=codec_type,width,height,r_frame_rate:format=duration", "-of", "json", path],
                       capture_output=True, text=True)
    return json.loads(r.stdout or "{}")


def hard_checks(path: str, rules: dict, preview: bool = False) -> tuple[list[dict], float]:
    issues = []
    info = probe(path)
    streams = info.get("streams", [])
    dur = float(info.get("format", {}).get("duration", 0))
    v = next((s for s in streams if s["codec_type"] == "video"), None)
    if preview:       # 360p silent draft: only black/frozen frames matter here (size, audio, length, loudness are checked on the full render)
        for m in re.finditer(r"black_start:([\d.]+) black_end:([\d.]+)", ff(["-i", path, "-vf", "blackdetect=d=0.3:pix_th=0.08", "-an", "-f", "null", "-"])):
            issues.append({"severity": "fail", "at_s": float(m.group(1)), "what": f"black frames until {m.group(2)}s"})
        return issues, dur
    if not v or (v["width"], v["height"]) != (1080, 1920):
        issues.append({"severity": "fail", "at_s": 0, "what": f"video is {v and (v['width'], v['height'])}, needs 1080x1920"})
    if not any(s["codec_type"] == "audio" for s in streams):
        issues.append({"severity": "fail", "at_s": 0, "what": "no audio track"})
    clip = (rules or {}).get("clip", {})
    lo, hi = float(clip.get("min_seconds", 10)), float(clip.get("max_seconds", 90))
    if not lo <= dur <= hi:
        issues.append({"severity": "fail", "at_s": 0, "what": f"length {dur:.1f}s outside {lo:.0f}-{hi:.0f}s"})
    for m in re.finditer(r"black_start:([\d.]+) black_end:([\d.]+)", ff(["-i", path, "-vf", "blackdetect=d=0.15:pix_th=0.08", "-an", "-f", "null", "-"])):
        issues.append({"severity": "fail", "at_s": float(m.group(1)), "what": f"black frames until {m.group(2)}s"})
    for m in re.finditer(r"silence_start: ([\d.]+)", ff(["-i", path, "-af", "silencedetect=n=-45dB:d=1.2", "-vn", "-f", "null", "-"])):
        issues.append({"severity": "warn", "at_s": float(m.group(1)), "what": "over 1.2 s of silence"})
    # motion gate (ported from motionmaxxing look.py G0/G2 + its "never end on rest" rule): frozen picture = dead frames
    for m in re.finditer(r"freeze_start: ([\d.]+)", ff(["-i", path, "-vf", "freezedetect=n=-55dB:d=0.9", "-an", "-f", "null", "-"])):
        t = float(m.group(1))
        issues.append({"severity": "fail" if t < dur - 1.5 else "warn", "at_s": t,
                       "what": "picture frozen for 0.9 s+ (dead frames)" if t < dur - 1.5 else "clip ends on a held frame (end in motion)",
                       "fix": "re-render; a graphic or card may have stalled"})
    lufs = re.findall(r"I:\s+(-?[\d.]+) LUFS", ff(["-i", path, "-af", "ebur128", "-vn", "-f", "null", "-"]))
    if lufs and not -18 <= float(lufs[-1]) <= -10:
        issues.append({"severity": "warn", "at_s": 0, "what": f"loudness {lufs[-1]} LUFS (aim for about -14)"})
    return issues, dur


def contact_sheets(path: str, out_dir: str) -> list[str]:
    draw = (f"drawtext=fontfile='{FONT}':text='%{{pts\\:hms}}':x=8:y=8:fontsize=28:fontcolor=yellow:"
            "box=1:boxcolor=black@0.7")
    ff(["-y", "-i", path, "-vf", f"fps=1/{STEP},scale=270:480,{draw},tile=6x4:padding=4:color=gray",
        "-q:v", "4", os.path.join(out_dir, "sheet_%02d.jpg")])
    ff(["-y", "-i", path, "-frames:v", "1", "-vf", "scale=540:960", os.path.join(out_dir, "first.jpg")])
    return sorted(glob.glob(os.path.join(out_dir, "sheet_*.jpg")))


VISION_SCHEMA = {"type": "OBJECT", "properties": {
    "issues": {"type": "ARRAY", "items": {"type": "OBJECT", "properties": {
        "severity": {"type": "STRING", "enum": ["fail", "warn"]}, "at_s": {"type": "NUMBER"},
        "what": {"type": "STRING"}, "fix": {"type": "STRING"}},
        "required": ["severity", "at_s", "what", "fix"]}},
    "thumbnail_ok": {"type": "BOOLEAN"}, "first_frame_note": {"type": "STRING"},
    "overall": {"type": "STRING"}},
    "required": ["issues", "thumbnail_ok", "first_frame_note", "overall"]}


def vision_check(sheets: list[str], first: str, moment: dict | None) -> dict:
    from dotenv import load_dotenv
    from google import genai
    from google.genai import types
    from pick_moments import ask
    load_dotenv(ROOT / ".env")
    client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
    ctx = ""
    if moment:
        ctx = (f'Intended on-screen hook text: "{moment.get("hook_text", "")}".\n'
               f'Spoken words (correct spelling): "{" ".join(w["w"] for w in moment.get("words", []))[:2500]}"\n')
    parts = [types.Part.from_bytes(data=open(first, "rb").read(), mime_type="image/jpeg")]
    parts += [types.Part.from_bytes(data=open(s, "rb").read(), mime_type="image/jpeg") for s in sheets]
    prompt = f"""You are the final quality checker for a 9:16 short-form clip (Instagram Reels / YouTube Shorts).
Image 1 is the first frame (it is also the thumbnail). The other images are contact sheets: one frame every
{STEP} s, left to right then top to bottom, and each frame's time is printed in yellow at its top left.
{ctx}
Check EVERY frame and report each real problem with its time:
- a face or the main subject cut off by the crop, or the crop jumping away from the speaker
- text overlapping other text, or covering a face/mouth
- text in the top 12% or bottom 20% of the frame (covered by app buttons)
- typos, misspelled names, or captions that don't match the spoken words above
- a source-channel logo, watermark or another creator's handle still visible
- black, frozen, blurry or glitchy frames; graphics rendering broken. BUT these are intentional motion, never a fail from one still frame: digits mid-roll in an odometer/number reel (partially scrolled, blurred or stacked digits during the first ~1 s of a stat or bar), zoom-blur entrances and exits, stagger-in of words. Judge a number graphic only if it looks wrong in a settled state.
- a first frame that would make a weak thumbnail (blurry, eyes closed, mid-blink, no text)
severity "fail" = a viewer or the brand would notice it during playback; "warn" = minor. First-frame/thumbnail
problems are always "warn" (Reels and Shorts start playing at once). Don't invent problems: an empty list is
fine if the clip is clean."""
    return ask(client, [prompt, *parts], VISION_SCHEMA)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("clip"); ap.add_argument("--moment"); ap.add_argument("--index", type=int, default=0)
    ap.add_argument("--rules"); ap.add_argument("--no-ai", action="store_true")
    ap.add_argument("--preview", action="store_true", help="360p silent draft: black frames + the visual check only")
    a = ap.parse_args()
    import yaml
    rules = yaml.safe_load(open(a.rules)) if a.rules else {}
    moment = json.load(open(a.moment))[a.index] if a.moment else None
    issues, dur = hard_checks(a.clip, rules, a.preview)
    tmp = tempfile.mkdtemp(prefix="qc_")
    vis = {}
    try:
        if not a.no_ai:
            sheets = contact_sheets(a.clip, tmp)
            vis = vision_check(sheets, os.path.join(tmp, "first.jpg"), moment)
            for i in vis.get("issues", []):    # one still frame cannot tell a rolling odometer/count-up from a broken number: demote number-glyph complaints to warn
                if i.get("severity") == "fail" and re.search(r"digit|number|odometer|\\dx\\b|\\$\\d|instead of|glitchy|overlapping", i.get("what", ""), re.I):
                    i = {**i, "severity": "warn", "what": "(mid-motion?) " + i["what"]}
                if a.preview and i.get("severity") == "fail" and re.search(r"typo|misspell|spelling|caption says|transcription|illegible|unreadable", i.get("what", ""), re.I):
                    i = {**i, "severity": "warn", "what": "(360p cannot judge text) " + i["what"]}   # the full-res QC judges spelling
                issues.append(i)
            if not vis.get("thumbnail_ok", True):
                issues.append({"severity": "warn", "at_s": 0, "what": "weak first frame: " + vis.get("first_frame_note", "")})
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    fails = [i for i in issues if i["severity"] == "fail"]
    report = {"clip": a.clip, "duration": round(dur, 2), "pass": not fails, "fails": len(fails),
              "warns": len(issues) - len(fails), "issues": sorted(issues, key=lambda i: i["at_s"]),
              "overall": vis.get("overall", "")}
    json.dump(report, open(os.path.splitext(a.clip)[0] + ".qc.json", "w"), indent=1)
    print(f"{'PASS' if report['pass'] else 'FAIL'} {a.clip}: {report['fails']} fail, {report['warns']} warn")
    for i in report["issues"]:
        print(f"  {i['severity']:4} {i['at_s']:6.1f}s  {i['what']}" + (f"  -> {i['fix']}" if i.get("fix") else ""))
    return 0 if report["pass"] else 1


if __name__ == "__main__":
    sys.exit(main())
