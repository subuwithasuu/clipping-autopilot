"""Reference-reel intake -> style recipe. Owner drops reel/short links, one per line, into state/ref_reels.txt (or a GitHub issue labelled `ref-reel`; the
cloud copies its links into the file). For each new link: download (yt-dlp, no login, no proxy for non-YouTube), 8 frames, Groq whisper transcript,
free vision model (pipeline/vlm.py) -> state/styles/ref-<id>.json in the same schema as the mg-styles recipes (colours, fonts, easing, pace, caption style,
signature) PLUS camera / hook / sound / text notes. Recipes are mixed and A/B tested by scripts/styles.py + pipeline/hf_panel.py.
  ref_intake.py run            process state/ref_reels.txt
  ref_intake.py fetch          Mac: download new links into state/ref_inbox (cloud then analyses them)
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
FORMULAS = ", ".join(f["id"] for f in __import__("yaml").safe_load((ROOT / "config" / "hook_formulas.yaml").read_text()).get("formulas", []))
PROMPT = """You are a short-form video strategist and motion designer studying one vertical reel from these frames (time order){tr}.
Extract what makes it work so an editor can imitate the MECHANISM (never the content). JSON only, keys:
name (2-4 words),
colors {{bg, accent, text, extra [<=3]}} as #RRGGBB, fonts {{head, body}} (closest Google font names),
psychology {{emotional_trigger, curiosity_gap, open_loop, payoff_timing, retention_mechanics, social_proof, shareable_because}} (one short phrase each),
hook {{formula (one of: """ + FORMULAS + """, or "other"), first_3s (what the viewer sees/hears second by second), why}},
animation {{easing [GSAP ease names], speed_ramps, transitions, kinetic_type}},
graphics {{layout, type_treatment, palette_mood}},
craft {{applies (true only if it is paper-craft/clay/stop-motion/physical-material look), material, lighting, stop_motion_feel, depth}},
sound {{music, sfx, voice}}, script_structure (beats in order, e.g. "hook > problem > proof > payoff > loop"),
camera, pace (cut rhythm), caption_style, signature (3 short phrases),
notes {{hook_by_second [what is said/shown each second of the first 5], script_lines [every spoken line in order as a SHORT PARAPHRASE, <=12 words each, never verbatim: this repo is public], cut_times [seconds of each cut/beat], palette_hexes [5-8 #RRGGBB seen], motion_types [each distinct motion: e.g. zoom punch, whip pan, parallax, morph, bounce, wipe], kinetic_text (how words appear/animate), sfx_and_music, why_viral}}.
Keep every value under 25 words (script_lines may be longer)."""


def allowed(u: str) -> bool:
    """Instagram reel downloads are NOT covered by any AGENTS.md exception (only read-only trend viewing by ig_trends.py): skip them unless the owner typed an approval and
    config/autopilot.yaml has ref_instagram_fetch: true."""
    if "instagram.com" not in u:
        return True
    return bool(re.search(r"^ref_instagram_fetch:\s*true", (ROOT / "config" / "autopilot.yaml").read_text(), re.M))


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


def lessons(rid: str, j: dict) -> list[str]:
    g = lambda *k: next((str(x) for x in [j.get(k[0], {}).get(k[1]) if isinstance(j.get(k[0]), dict) else None] if x), "")  # noqa: E731
    ps, hk = j.get("psychology", {}) or {}, j.get("hook", {}) or {}
    L = [("hook", f"formula {hk.get('formula', '?')}: {hk.get('first_3s', '')} ({hk.get('why', '')})"),
         ("psychology", f"trigger {ps.get('emotional_trigger', '')}; curiosity gap {ps.get('curiosity_gap', '')}; open loop {ps.get('open_loop', '')}; payoff {ps.get('payoff_timing', '')}; retention {ps.get('retention_mechanics', '')}; shareable because {ps.get('shareable_because', '')}"),
         ("script", str(j.get("script_structure", ""))),
         ("animation", "; ".join(f"{k}: {v}" for k, v in (j.get("animation") or {}).items())),
         ("graphics", "; ".join(f"{k}: {v}" for k, v in (j.get("graphics") or {}).items()) + f"; camera {j.get('camera', '')}; captions {j.get('caption_style', '')}"),
         ("sound", "; ".join(f"{k}: {v}" for k, v in (j.get("sound") or {}).items()))]
    cr = j.get("craft") or {}
    if cr.get("applies") in (True, "true", "True"):
        L.append(("craft", f"material {cr.get('material', '')}; lighting {cr.get('lighting', '')}; stop-motion {cr.get('stop_motion_feel', '')}; depth {cr.get('depth', '')}"))
    return [f"- [{t}] (ref-{rid}) {x[:420]}" for t, x in L if x.strip(" ;:")]


def analyse(rid: str, frames: list, tr: str, src: str) -> Path:
    from vlm import ask_vision_json
    j = ask_vision_json(PROMPT.format(tr=f'; transcript: "{tr}"' if tr else ""), frames[:12], max_tokens=2600)
    c = j.get("colors", {})
    for k in ("bg", "accent", "text"):
        if not re.fullmatch(r"#[0-9a-fA-F]{6}", str(c.get(k, ""))):
            raise RuntimeError(f"vision gave no valid {k} colour")
    c["extra"] = [x for x in c.get("extra", []) if re.fullmatch(r"#[0-9a-fA-F]{6}", str(x))][:3]
    anim = j.get("animation") or {}
    rec = {**{k: j.get(k) for k in ("psychology", "hook", "animation", "graphics", "craft", "sound", "script_structure", "camera", "caption_style")},
           "id": f"ref-{rid}", "name": j.get("name", rid), "colors": c, "fonts": j.get("fonts", {}), "easing": anim.get("easing", []) if isinstance(anim, dict) else [],
           "pace": j.get("pace", ""), "signature": j.get("signature", []), "source": f"reference reel {src}"}
    nd = ROOT / "state" / "ref_notes"; nd.mkdir(parents=True, exist_ok=True)                 # per-reel notes: read one by one by scripts/style_bible.py
    (nd / f"{rid}.json").write_text(json.dumps({"src": src, "name": j.get("name"), "notes": j.get("notes", {}), "hook": j.get("hook"), "script_structure": j.get("script_structure"), "transcript": ""}, indent=1))
    STYLES.mkdir(parents=True, exist_ok=True)
    out = STYLES / f"ref-{rid}.json"
    out.write_text(json.dumps(rec, indent=1))
    lf = ROOT / "state" / "ref_learnings.md"                     # read by pick_moments / plan_edit / growth_reel via pipeline/ref_learn.py
    old = [ln for ln in (lf.read_text().splitlines() if lf.exists() else []) if f"(ref-{rid})" not in ln]
    lf.write_text("\n".join((old + lessons(rid, j))[-240:]) + "\n")
    return out


def run() -> int:
    global DONE
    inbox_only = bool(os.environ.get("REF_INBOX_ONLY"))            # Mac: analyse the downloaded files only, never download; own done file (the fetch job rewrites ref_done.json)
    if inbox_only:
        DONE = ROOT / "state" / "ref_inbox_done.json"
    done = json.loads(DONE.read_text()) if DONE.exists() else {}
    f = ROOT / "state" / "ref_reels.txt"
    urls = [ln.split("#")[0].strip() for ln in (f.read_text().splitlines() if f.exists() else [])]
    import sources
    n = 0
    inbox = ROOT / "state" / "ref_inbox"                         # fallback: owner drops mp4 files here (Mac helper commits state/ so the cloud sees them)
    jobs = [] if inbox_only else [(vid(u), u, None) for u in filter(None, urls) if allowed(u)]
    if inbox.exists():
        jobs += [(f"f{re.sub(r'[^A-Za-z0-9]', '', f.stem)[-12:]}", f.name, f) for f in sorted(inbox.glob("*.mp4")) if f.stat().st_size < 40_000_000]
    batch = int(os.environ.get("REF_BATCH") or 8)              # rate limits: a few reels per run, the rest on the next run (daily + on push)
    for rid, u, local in jobs:
        if rid in done:
            continue
        if n >= batch:
            break
        with tempfile.TemporaryDirectory() as d:
            mp4 = Path(d) / "r.mp4"
            err = None
            if local:
                mp4.write_bytes(local.read_bytes())
            else:
                err = sources.download(u, mp4, seconds=75, height=720)
            if err or not mp4.exists():
                done[rid] = f"download failed: {str(err)[:100]}"; continue
            dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(mp4)], capture_output=True, text=True).stdout or 20)
            frames = []
            for i in range(12):
                p = Path(d) / f"f{i}.jpg"
                subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{dur * (i + 0.5) / 12:.2f}", "-i", str(mp4), "-frames:v", "1", "-vf", "scale=360:-1", str(p)])
                if p.exists():
                    frames.append(p)
            try:
                done[rid] = str(analyse(rid, frames, transcript(str(mp4)), u).name); n += 1
            except Exception as e:  # noqa: BLE001
                done[rid] = f"analysis failed: {str(e)[:100]}"
    DONE.write_text(json.dumps(done, indent=1))
    print(f"ref_intake: {n} new recipe(s)")
    return 0


def fetch() -> int:
    """Mac (residential IP, inside the window): download each new link from state/ref_reels.txt into state/ref_inbox/<id>.mp4 (public videos only, no login, 75 s, 480p);
    the cloud workflow then analyses the files (GitHub runners get YouTube bot checks). Marks the link done."""
    done = json.loads(DONE.read_text()) if DONE.exists() else {}
    f = ROOT / "state" / "ref_reels.txt"
    import sources
    inbox = ROOT / "state" / "ref_inbox"; inbox.mkdir(parents=True, exist_ok=True)
    n = 0
    for u in filter(None, [ln.split("#")[0].strip() for ln in (f.read_text().splitlines() if f.exists() else [])]):
        if not allowed(u):
            continue
        rid = vid(u)
        if rid in done and not str(done[rid]).startswith("download failed"):
            continue
        err = sources.download(u, inbox / f"{rid}.mp4", seconds=75, height=480)
        done[rid] = f"fetched to ref_inbox/{rid}.mp4" if not err and (inbox / f"{rid}.mp4").exists() else f"download failed: {str(err)[:100]}"
        n += done[rid].startswith("fetched")
    DONE.write_text(json.dumps(done, indent=1))
    print(f"ref_intake fetch: {n} file(s) into state/ref_inbox")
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
    sys.exit(seed() if sys.argv[1:] == ["seed"] else fetch() if sys.argv[1:] == ["fetch"] else run() if sys.argv[1:] == ["run"] else print(__doc__) or 1)
