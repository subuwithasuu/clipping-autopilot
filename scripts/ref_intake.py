"""Reference-reel intake -> style recipe. Owner drops reel/short links, one per line, into state/ref_reels.txt (or a GitHub issue labelled `ref-reel`; the
cloud copies its links into the file). For each new link: download (yt-dlp, no login, no proxy for non-YouTube), 8 frames, Groq whisper transcript,
free vision model (pipeline/vlm.py) -> state/styles/ref-<id>.json in the same schema as the mg-styles recipes (colours, fonts, easing, pace, caption style,
signature) PLUS camera / hook / sound / text notes. Recipes are mixed and A/B tested by scripts/styles.py + pipeline/hf_panel.py.
  ref_intake.py run            process state/ref_reels.txt
  ref_intake.py seed           analyse the frames already in state/refs/<id>/ (the 10 researched reels), no download"""
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "pipeline")); sys.path.insert(0, str(ROOT / "scripts"))
STYLES, DONE = ROOT / "state" / "styles", ROOT / "state" / "ref_done.json"
PROMPT = """You are a motion designer studying a short vertical reel from these frames (in time order){tr}.
Describe its LOOK so another editor can imitate it. JSON only, keys:
name (2-4 words), colors {{bg, accent, text, extra [up to 3]}} as #RRGGBB, fonts {{head, body}} (closest Google font names), easing (list of GSAP ease names that fit),
pace (cut rhythm, e.g. "cuts every 1.2 s"), caption_style, camera (framing/zoom/movement), hook (what the first 2 s do), sound (music/sfx feel), text (on-screen text rules), signature (3 short phrases)."""


def vid(url: str) -> str:
    m = re.search(r"(?:reel/|reels/|shorts/|v=|youtu\.be/|/p/)([\w-]{6,})", url)
    return m.group(1) if m else re.sub(r"\W+", "", url)[-14:]


def transcript(mp4: str) -> str:
    key = os.environ.get("GROQ_API_KEY")
    if not key:
        return ""
    try:
        import requests
        with tempfile.TemporaryDirectory() as d:
            mp3 = f"{d}/a.mp3"
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", mp4, "-ac", "1", "-ar", "16000", "-b:a", "32k", mp3], check=True)
            r = requests.post("https://api.groq.com/openai/v1/audio/transcriptions", headers={"Authorization": f"Bearer {key}"},
                              files={"file": ("a.mp3", open(mp3, "rb"), "audio/mpeg")}, data={"model": "whisper-large-v3-turbo", "language": "en"}, timeout=120)
        return r.json().get("text", "")[:600] if r.status_code == 200 else ""
    except Exception:  # noqa: BLE001
        return ""


def analyse(rid: str, frames: list, tr: str, src: str) -> Path:
    from vlm import ask_vision_json
    j = ask_vision_json(PROMPT.format(tr=f'; transcript: "{tr}"' if tr else ""), frames[:8])
    c = j.get("colors", {})
    for k in ("bg", "accent", "text"):
        if not re.fullmatch(r"#[0-9a-fA-F]{6}", str(c.get(k, ""))):
            raise RuntimeError(f"vision gave no valid {k} colour")
    c["extra"] = [x for x in c.get("extra", []) if re.fullmatch(r"#[0-9a-fA-F]{6}", str(x))][:3]
    rec = {"id": f"ref-{rid}", "name": j.get("name", rid), "colors": c, "fonts": j.get("fonts", {}), "easing": j.get("easing", []), "pace": j.get("pace", ""),
           "caption_style": j.get("caption_style", ""), "camera": j.get("camera", ""), "hook": j.get("hook", ""), "sound": j.get("sound", ""),
           "text": j.get("text", ""), "signature": j.get("signature", []), "source": f"reference reel {src}"}
    STYLES.mkdir(parents=True, exist_ok=True)
    out = STYLES / f"ref-{rid}.json"
    out.write_text(json.dumps(rec, indent=1))
    return out


def run() -> int:
    done = json.loads(DONE.read_text()) if DONE.exists() else {}
    f = ROOT / "state" / "ref_reels.txt"
    urls = [ln.split("#")[0].strip() for ln in (f.read_text().splitlines() if f.exists() else [])]
    import sources
    n = 0
    for u in filter(None, urls):
        rid = vid(u)
        if rid in done:
            continue
        with tempfile.TemporaryDirectory() as d:
            mp4 = Path(d) / "r.mp4"
            err = sources.download(u, mp4, seconds=75, height=720)
            if err or not mp4.exists():
                done[rid] = f"download failed: {str(err)[:100]}"; continue
            dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(mp4)], capture_output=True, text=True).stdout or 20)
            frames = []
            for i in range(8):
                p = Path(d) / f"f{i}.jpg"
                subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{dur * (i + 0.5) / 8:.2f}", "-i", str(mp4), "-frames:v", "1", "-vf", "scale=360:-1", str(p)])
                if p.exists():
                    frames.append(p)
            try:
                done[rid] = str(analyse(rid, frames, transcript(str(mp4)), u).name); n += 1
            except Exception as e:  # noqa: BLE001
                done[rid] = f"analysis failed: {str(e)[:100]}"
    DONE.write_text(json.dumps(done, indent=1))
    print(f"ref_intake: {n} new recipe(s)")
    return 0


def seed() -> int:
    n = 0
    for d in sorted((ROOT / "state" / "refs").iterdir()):
        if (STYLES / f"ref-{d.name}.json").exists():
            continue
        fr = sorted(d.glob("hq[123].jpg")) or sorted(d.glob("*.jpg"))
        try:
            print(analyse(d.name, fr, "", f"state/refs/{d.name}").name); n += 1
        except Exception as e:  # noqa: BLE001
            print(f"{d.name}: {str(e)[:100]}")
    print(f"ref_intake seed: {n} recipe(s)")
    return 0


if __name__ == "__main__":
    sys.exit(seed() if sys.argv[1:] == ["seed"] else run() if sys.argv[1:] == ["run"] else print(__doc__) or 1)
