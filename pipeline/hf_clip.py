"""Full-frame HyperFrames clip engine: one 1080x1920 composition per clip, layouts change through the clip.

Inputs come from render.py (after cutting/cropping the speaker footage) and plan_edit.py (the edit plan):
  speaker video (9:16, already cut), word timeline in output time, caption chunks, duration, plan segments.
Each plan segment has a layout (config/formats.yaml vocabulary):
  speaker_full   speaker fills the frame; punch-ins on key words
  speaker_card   speaker full + a glass card with the beat graphic between the chin and the captions
  graphic_full   full-screen animated graphic while the voice continues (speaker hidden)
  kinetic_text   full-screen words of the line being spoken, word by word, in sync
  pip            graphic on top, speaker in a rounded card bottom-right
  split          graphic panel on top, speaker band below (only when a campaign needs it)
Layout changes are animated (0.4 s expo moves of the speaker frame, zoom-blur graphic entrances, light streak).
Captions are word-by-word with the spoken word highlighted, and move to fit each layout.
The beat graphics reuse hf_panel.py (odometers, rings, bars, flows, checklists, quotes).

render_clip(...) -> renders video with HyperFrames, then muxes the original cut audio (loudness -14 LUFS).
"""
from __future__ import annotations

import html
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import hf_panel

ROOT = Path(__file__).resolve().parent.parent
W, H, FPS = 1080, 1920, 30
PANEL_W, PANEL_H = 1080, 864
BEAT_LAYOUTS = {"speaker_card", "graphic_full", "pip", "split"}
FACE_LAYOUTS = {"speaker_full", "speaker_card", "pip", "split"}

# where things go per layout (1080x1920; Reels/Shorts UI covers roughly the top 230 px and bottom 384 px)
BOX = {   # beat graphic box: top-left x, y, scale of the 1080x864 panel
    "graphic_full": (-108, 290, 1.2), "pip": (0, 200, 0.86), "split": (0, 0, 1.0), "speaker_card": (238, 990, 0.56),
}
KT_SCENES = ["skyline", "city", "space", "stage", "office", "factory"]


def kt_env(k: int, hook: bool) -> str:
    """Hook/CTA/kinetic cards are full photographic scenes (Poly Haven backdrops), not plain text cards: dimmed for legibility, drifting camera; the hook gets a duotone look."""
    sc = KT_SCENES[k % len(KT_SCENES)]
    if not (hf_panel.ROOT / "assets" / "scenes" / f"{sc}_far.jpg").exists():
        return ""
    return hf_panel.env_html({"type": "obj3d", "scene": sc, "camera": ("push", "pan", "drift")[k % 3], "look": "duotone" if hook else "none"}) + '<div class="ktdim"></div>'


SPK = {   # speaker frame: x, y, scale, radius, opacity
    "speaker_full": (0, 0, 1, 0, 1), "speaker_card": (0, 0, 1, 0, 1), "graphic_full": (0, 0, 1, 0, 0),
    "kinetic_text": (0, 0, 1, 0, 0), "pip": (735, 985, 0.29, 120, 1), "split": (0, 534, 1, 0, 1),
}
CAP = {   # captions: y, x shift, scale
    "speaker_full": (1380, 0, 1), "speaker_card": (895, 0, 0.92), "graphic_full": (1290, 0, 0.8),
    "kinetic_text": (1270, 0, 0.78), "pip": (1250, -175, 0.78), "split": (905, 0, 0.9),
}

CLIP_CSS = """
#spk { position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; transform-origin: 0 0; overflow: hidden; }
#punch { position: absolute; inset: 0; transform-origin: 50% 35%; }
#v { position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; object-fit: cover; }
#spkframe { position: absolute; inset: 0; border: 0 solid #60a5fa; box-sizing: border-box; pointer-events: none; }
.gbg { position: absolute; inset: 0; opacity: 0; }
.gbg .bg2 { position: absolute; inset: 0; background: radial-gradient(120% 70% at 50% 60%, #12204a 0%, #0a1024 55%, #070b18 100%); }
.gbg .grid { width: 1280px; height: 2120px; }
.gbg .glow { left: 240px; top: 560px; width: 600px; height: 600px; }
.layer { position: absolute; inset: 0; }
.box { position: absolute; width: 1080px; height: 864px; transform-origin: 0 0; }
.box.card { border-radius: 40px; background: rgba(9,14,32,.82); border: 2px solid rgba(96,165,250,.55);
  box-shadow: 0 20px 60px rgba(0,0,0,.5), 0 0 40px rgba(37,99,235,.35); overflow: hidden; }
.box.paneltop { background: #070b18; }
.box .scene { padding: 40px 60px; }
.box.paneltop .scene { padding-top: 230px; }
.kt { display: flex; flex-wrap: wrap; justify-content: center; align-content: center; gap: 10px 26px;
  position: absolute; left: 80px; right: 80px; top: 420px; height: 900px; font-family: Anton; font-size: 128px;
  line-height: 1.05; text-transform: uppercase; text-align: center; }
.kt .kw { display: inline-block; color: #f5f7fc; }
.kt .kw.key { color: #60a5fa; }
.ktdim { position: absolute; inset: 0; z-index: 4; background: linear-gradient(180deg, rgba(0,0,12,.55), rgba(0,0,12,.35) 50%, rgba(0,0,12,.6)); }
.kt { position: relative; z-index: 6; }
#caps { position: absolute; left: 0; top: 0; width: 1080px; transform-origin: 50% 0; }
.o3 .big { display: none; }   /* clips already show the spoken word captions: no duplicate caption on 3D beats */
.cap { position: absolute; left: 0; top: 0; width: 1080px; display: flex; justify-content: center; }
.cap .row { display: flex; gap: 18px; font-family: LatoBlack; font-size: 66px; text-transform: uppercase; }
.cap .cw { display: inline-block; padding: 4px 14px; border-radius: 14px; color: #fff; background-color: rgba(37,99,235,0);
  text-shadow: 0 4px 0 #000, 0 0 3px #000, 3px 3px 0 #000, -3px -3px 0 #000, 3px -3px 0 #000, -3px 3px 0 #000; }
.cap .cw.key { color: #93c5fd; }
.flash { position: absolute; inset: 0; background: #fff; opacity: 0; }
.progress.top { top: 0; bottom: auto; }
#banner { position: absolute; left: 70px; right: 70px; top: 180px; display: flex; justify-content: center; }
#banner span { font-family: Anton; font-size: 64px; line-height: 1.08; text-transform: uppercase; text-align: center;
  color: #fff; background: rgba(0,0,0,.8); padding: 14px 30px; border-radius: 18px; border-bottom: 8px solid var(--acc); }
#hbar { position: absolute; left: 0; top: 0; width: 1080px; height: 330px; background: #000; display: flex;
  align-items: flex-end; justify-content: center; padding: 0 60px 34px; box-sizing: border-box; }
#hbar .t { font-family: Anton; font-size: 82px; line-height: 1.06; text-transform: uppercase; text-align: center;
  color: #fff; }
#hbar .t b { font-weight: normal; color: var(--acc); }
#zoomhook .zbg { position: absolute; inset: 0; background: radial-gradient(120% 70% at 50% 50%, #161a2e 0%, #05060c 100%); }
"""

# headline_bar: video moves down under the bar so the face is not covered (bottom 200 px stays black, like rivals).
# shortcut: pip/split layouts also get the 200 px shift, fine while this look is speaker-led; revisit if it looks off.
BAR_CSS = "#v { top: 200px; } .progress.top { top: 330px; }"

# Looks = caption + hook skin, picked per clip by scripts/produce.py and learned per campaign by scripts/learn.py
# (docs/viral-formats.md). pop: spoken word pops (scale + colour) instead of a highlight box.
LOOKS = {
    "clean_blue": {"pop": False, "on": "#ffffff", "key": "#93c5fd", "banner": False, "zoom": False, "face_first": True},
    "pop_banner": {"pop": True, "on": "#ffe14d", "key": "#4ade80", "banner": True, "zoom": False, "face_first": True},
    "zoom_hook": {"pop": True, "on": "#4ade80", "key": "#ffe14d", "banner": False, "zoom": True},
    # competitor look (docs/competitor-benchmark.md): face on frame 0 + solid black headline bar that stays all clip
    "headline_bar": {"pop": True, "on": "#ffe14d", "key": "#4ade80", "banner": False, "zoom": False,
                     "bar": True, "face_first": True},
}


def esc(s) -> str:
    return html.escape(str(s or ""), quote=True)


def segment_times(plan: list[dict], timeline: list[dict], dur: float) -> list[dict]:
    """Plan segments are anchored to word indexes; turn them into output times."""
    segs, prev = [], 0.0
    for k, sgm in enumerate(plan):                 # first occurrence of the word after the previous segment
        w = sgm.get("from_word", 0)                # (a cold open repeats the hook words later)
        t = 0.0 if k == 0 else next((x["s"] for x in timeline if x["i"] >= w and x["s"] >= prev), dur)
        prev = t
        segs.append({**sgm, "t": round(t, 3)})
    segs = [s for k, s in enumerate(segs) if k == 0 or s["t"] < dur - 0.4]
    for k in range(1, len(segs)):                         # monotonic, at least 1.0 s each
        segs[k]["t"] = max(segs[k]["t"], segs[k - 1]["t"] + 1.0)
    segs = [s for s in segs if s["t"] < dur - 0.4]
    for k, s in enumerate(segs):
        s["end"] = round(segs[k + 1]["t"] if k + 1 < len(segs) else dur, 3)
    return segs


def build(project: Path, speaker_mp4: str, timeline: list[dict], chunks: list[list[dict]], dur: float,
          segs: list[dict], cold_end: float = 0.0, hook_text: str = "", look: str = "clean_blue") -> Path:
    lk = LOOKS[look]
    hf_panel.STYLE = hf_panel.pick_style(project)        # style recipe for this clip's custom beats (~40%, CLIP_STYLE forces/disables)
    if lk.get("face_first") and speaker_mp4 and segs and segs[0]["layout"] == "kinetic_text":
        segs = [{**segs[0], "layout": "speaker_full"}] + segs[1:]   # the speaker, not a text card, on frame 0
    project.mkdir(parents=True, exist_ok=True)
    (project / "fonts").mkdir(exist_ok=True)
    for f in ("Anton-Regular.ttf", "Lato-Black.ttf"):
        shutil.copy(ROOT / "assets" / "fonts" / f, project / "fonts" / f)
    shutil.copy(ROOT / "assets" / "vendor" / "gsap.min.js", project / "gsap.min.js")
    if speaker_mp4:
        shutil.copy(speaker_mp4, project / "speaker.mp4")

    beats_meta, gsecs, ktsecs, capsecs = [], [], [], []
    for k, s in enumerate(segs):
        lay = s["layout"]
        ln = max(0.2, s["end"] - s["t"])
        if lay in BEAT_LAYOUTS and s.get("beat"):
            bi = len(beats_meta)
            x, y, sc = BOX[lay]
            cls = "box card" if lay == "speaker_card" else ("box paneltop" if lay == "split" else "box")
            beats_meta.append({"t": s["t"], "len": round(ln, 3), "type": s["beat"].get("type", "keyword")})
            gsecs.append(f'<section id="s{bi}" class="clip layer" data-start="{s["t"]}" data-duration="{ln:.3f}" '
                         f'data-track-index="3">{hf_panel.env_html(s["beat"]) if lay == "graphic_full" else ""}<div class="{cls}" style="left:{x}px;top:{y}px;transform:scale({sc})">'
                         f'<div class="scene"><div class="inner">{hf_panel.beat_html(s["beat"], bi)}</div></div></div>'
                         f'</section>')
        if lay == "kinetic_text" and k == 0 and hook_text:
            # opening: the hook line itself, readable on frame 0 (thumbnail, sound off); captions run below it
            hw = hook_text.split()
            spans = "".join(f'<span class="kw hk{" key" if j == len(hw) - 1 else ""}" data-t="{0.06 * j:.3f}">'
                            f'{esc(w)}</span>' for j, w in enumerate(hw))
            ktsecs.append(f'<section id="kt{k}" class="clip layer" data-start="{s["t"]}" data-duration="{ln:.3f}" '
                          f'data-track-index="4">{kt_env(k, True)}<div class="kt">{spans}</div></section>')
        elif lay == "kinetic_text":
            ws = [x for x in timeline if s["t"] <= x["s"] < s["end"]][:12]
            spans = "".join(f'<span class="kw{" key" if x["key"] else ""}" data-t="{x["s"]:.3f}">{esc(x["w"])}</span>'
                            for x in ws)
            ktsecs.append(f'<section id="kt{k}" class="clip layer" data-start="{s["t"]}" data-duration="{ln:.3f}" '
                          f'data-track-index="4">{kt_env(k, False)}<div class="kt">{spans}</div></section>')
    for c, chunk in enumerate(chunks):
        st = chunk[0]["s"]
        en = chunk[-1].get("chunk_end", chunk[-1]["e"] + 0.3)
        if en - st < 0.05:
            continue
        ends = [chunk[j + 1]["s"] for j in range(len(chunk) - 1)] + [en]   # highlight until the next word starts
        words = "".join(f'<span class="cw{" key" if x["key"] else ""}" data-t="{x["s"]:.3f}" data-e="'
                        f'{e:.3f}">{esc(x["w"].upper())}</span>' for x, e in zip(chunk, ends))
        capsecs.append(f'<section id="c{c}" class="clip cap" data-start="{st:.3f}" data-duration="{en - st:.3f}" '
                       f'data-track-index="5"><div class="row">{words}</div></section>')

    extra = ""
    if lk["banner"] and hook_text:
        extra += f'<div id="banner"><span>{esc(hook_text)}</span></div>'
    if lk.get("bar") and hook_text:              # last 2 words (or any number) in the accent colour
        hw = hook_text.split()
        extra += '<div id="hbar"><div class="t">' + " ".join(
            f"<b>{esc(w)}</b>" if j >= len(hw) - 2 or any(ch.isdigit() for ch in w) else esc(w)
            for j, w in enumerate(hw)) + '</div></div>'
    opens_kt = bool(segs) and segs[0]["layout"] == "kinetic_text" and hook_text
    if lk["zoom"] and hook_text and not opens_kt:     # kinetic hook opening already exists: zoom that instead
        hw = hook_text.split()
        spans = "".join(f'<span class="kw hk{" key" if j == len(hw) - 1 else ""}" data-t="0">{esc(w)}</span>'
                        for j, w in enumerate(hw))
        extra += (f'<section id="zoomhook" class="clip layer" data-start="0" data-duration="1.3" data-track-index="6">'
                  f'<div class="zbg"></div><div class="kt">{spans}</div></section>')
    lay_js = [{"t": s["t"], "end": s["end"], "layout": s["layout"]} for s in segs]
    punch = [round(x["s"], 3) for x in timeline if x["key"]]
    clip_js = f"""
const SEGS = {json.dumps(lay_js)}, SPK = {json.dumps(SPK)}, CAP = {json.dumps(CAP)};
const PUNCH = {json.dumps(punch)}, COLD = {cold_end:.3f}, LOOK = {json.dumps(lk)};
const BANNER = document.querySelector("#banner");
if (BANNER) tl.fromTo(BANNER, {{ y: -30 }}, {{ y: 0, duration: 0.35, ease: "back.out(2)" }}, 0);
const GBG = new Set(["graphic_full", "kinetic_text", "pip"]);
SEGS.forEach((s, k) => {{
  const [x, y, sc, r, op] = SPK[s.layout], [cy, cx, cs] = CAP[s.layout];
  const d = k === 0 ? 0 : 0.4, at = k === 0 ? 0 : s.t - 0.05;
  tl.to("#spk", {{ x: x, y: y, scale: sc, borderRadius: r, opacity: op, duration: d, ease: "expo.inOut" }}, at);
  tl.to("#spkframe", {{ borderWidth: s.layout === "pip" ? 10 : 0, duration: d }}, at);
  tl.to(".gbg", {{ opacity: GBG.has(s.layout) ? 1 : 0, duration: d * 0.8, ease: "power2.out" }}, at);
  if (BANNER) tl.to(BANNER, {{ opacity: GBG.has(s.layout) ? 0 : 1, duration: d * 0.8 }}, at);
  tl.to("#caps", {{ y: cy, x: cx, scale: cs, opacity: cs ? 1 : 0, duration: d, ease: "expo.inOut" }}, at);
  if (k > 0 && s.layout !== SEGS[k - 1].layout)
    tl.fromTo(".streak", {{ opacity: 0.9, x: -300 }}, {{ opacity: 0, x: 300, duration: 0.3, ease: "power2.out", immediateRender: false }}, s.t);
}});
// punch-ins on key words while the speaker is full screen (alternate 1.0 / 1.07, at most every 1.8 s)
let lastP = -9, big = false;
PUNCH.forEach(t => {{
  const s = SEGS.find(g => t >= g.t && t < g.end);
  if (!s || (s.layout !== "speaker_full" && s.layout !== "speaker_card") || t - lastP < 1.8) return;
  big = !big; lastP = t;
  tl.to("#punch", {{ scale: big ? 1.07 : 1.0, duration: 0.22, ease: "power3.out" }}, t);
}});
document.querySelectorAll(".cap").forEach(c => {{
  tl.fromTo(c.querySelector(".row"), {{ y: 26, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.16, ease: "power3.out" }}, +c.dataset.start);
  c.querySelectorAll(".cw").forEach(w => {{
    const endT = Math.min(+w.dataset.e, +c.dataset.start + +c.dataset.duration - 0.02);
    if (LOOK.pop) {{
      tl.to(w, {{ color: LOOK.on, scale: 1.15, duration: 0.08, ease: "power2.out" }}, +w.dataset.t);
      tl.set(w, {{ color: w.classList.contains("key") ? LOOK.key : "#ffffff", scale: 1 }}, endT);
      return;
    }}
    tl.set(w, {{ backgroundColor: "rgba(37,99,235,1)", color: "#ffffff" }}, +w.dataset.t);
    tl.set(w, {{ backgroundColor: "rgba(37,99,235,0)", color: w.classList.contains("key") ? "#93c5fd" : "#ffffff" }},
      Math.min(+w.dataset.e, +c.dataset.start + +c.dataset.duration - 0.02));
  }});
}});
document.querySelectorAll(".kt .kw").forEach(w => {{
  if (w.classList.contains("hk")) {{   // hook words: on screen from frame 0 (thumbnail), small settle
    tl.fromTo(w, {{ y: 14 }}, {{ y: 0, duration: 0.4, ease: "back.out(2)" }}, +w.dataset.t);
    return;
  }}
  tl.fromTo(w, {{ y: 60, opacity: 0, scale: 1.3, filter: "blur(8px)" }},
    {{ y: 0, opacity: 1, scale: 1, filter: "blur(0px)", duration: 0.28, ease: "back.out(2)" }}, Math.max(0, +w.dataset.t - 0.06));
}});
const ZH = LOOK.zoom && (document.querySelector("#zoomhook .kt") || document.querySelector("#kt0 .kt"));
if (ZH) {{   // tiny-text zoom hook: curiosity gap + big motion on frame 1
  tl.fromTo(ZH, {{ scale: 0.14 }}, {{ scale: 1, duration: 0.9, ease: "power4.in" }}, 0);
  tl.fromTo(".flash", {{ opacity: 0.7 }}, {{ opacity: 0, duration: 0.16, immediateRender: false }}, 0.9);
}}
if (COLD > 0) tl.fromTo(".flash", {{ opacity: 0.85 }}, {{ opacity: 0, duration: 0.18, immediateRender: false }}, COLD);
window.__timelines["clip"] = tl;
"""
    beat_js = hf_panel.js_for(beats_meta, dur)
    beat_js = beat_js.replace('window.__timelines["panel"] = tl;', "")
    spk_html = (f'<div id="spk"><div id="punch"><video id="v" src="speaker.mp4" muted data-start="0" '
                f'data-duration="{dur:.3f}"></video></div><div id="spkframe"></div></div>') if speaker_mp4 else \
        '<div id="spk"><div id="punch"></div><div id="spkframe"></div></div>'
    doc = f"""<!doctype html>
<html lang="en"><head><meta charset="UTF-8"/><meta name="viewport" content="width={W}, height={H}"/>
<title>clip</title><script src="gsap.min.js"></script><style>{hf_panel.CSS}{hf_panel.custom_css()}{CLIP_CSS}{BAR_CSS if lk.get("bar") else ""}</style></head>
<body>
<div id="root" style="--acc:{lk['on']}" data-composition-id="clip" data-start="0" data-width="{W}" data-height="{H}" data-fps="{FPS}"
  data-duration="{dur:.3f}">
  <div class="gbg"><div class="bg2"></div><div class="grid"></div><div class="glow"></div></div>
  {spk_html}
  {''.join(gsecs)}
  {''.join(ktsecs)}
  {extra}
  <div id="caps">{''.join(capsecs)}</div>
  <div class="streak"></div><div class="grain"></div><div class="progress top"></div><div class="flash"></div>
</div>
<script>{beat_js}{clip_js}</script>
</body></html>"""
    doc = hf_panel.apply_palette(doc, len(beats_meta), dur, project, "clip")
    (project / "index.html").write_text(doc, encoding="utf-8")
    return project / "index.html"


def video_has_picture(path: str) -> bool:
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=codec_type",
                        "-of", "csv=p=0", path], capture_output=True, text=True)
    return "video" in r.stdout


def render_clip(inter_mov: str, timeline, chunks, dur, segs_plan, out_mp4: str, cold_end=0.0,
                keep_project: str | None = None, quality: str = "looks", hook_text: str = "",
                build_only: bool = False, look: str = "clean_blue", preview_gate: bool = False) -> dict:
    proj = Path(keep_project) if keep_project else Path(tempfile.mkdtemp(prefix="hfclip_"))
    proj.mkdir(parents=True, exist_ok=True)
    spk = None
    if video_has_picture(inter_mov):          # faceless reels pass a plain audio file (no speaker footage)
        spk = proj / "speaker_src.mp4"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", inter_mov, "-an", "-c:v", "libx264", "-preset",
                        "veryfast", "-crf", "16", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(spk)], check=True)
    segs = segment_times(segs_plan, timeline, dur)
    build(proj, str(spk) if spk else None, timeline, chunks, dur, segs, cold_end, hook_text, look)
    if spk:
        spk.unlink()
    if build_only:
        return {"project": str(proj), "segments": [{k: s[k] for k in ("t", "end", "layout")} for s in segs]}
    if preview_gate:                  # cheap 10 fps draft at 360p; frame QC on it can stop the reel before the 3x dearer full render
        pv = str(proj / "preview.mp4")
        raw = str(proj / "preview_raw.mp4")
        subprocess.run(["npx", "-y", "hyperframes", "render", "--quality", "draft", "--fps", "10", "--output", raw],
                       cwd=proj, capture_output=True, text=True, check=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-vf", "scale=360:640", "-an", pv], check=True)
        qc = subprocess.run([sys.executable, str(Path(__file__).parent / "frame_qc.py"), pv, "--preview"], capture_output=True, text=True)
        print("preview gate:", qc.stdout.strip())
        if qc.returncode:
            raise RuntimeError("preview gate failed: " + qc.stdout.strip()[-800:])
    silent = str(proj / "video.mp4")
    hf_panel.render(proj, silent, quality)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", silent, "-i", inter_mov, "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "192k",
                    "-ar", "48000", "-shortest", "-movflags", "+faststart", out_mp4], check=True)
    Path(out_mp4 + ".style").write_text((hf_panel.STYLE or {}).get("id", "none"))      # which style recipe this clip used (produce.py/growth_reel.py tag the queue item)
    if not keep_project:
        shutil.rmtree(proj, ignore_errors=True)
    face = sum(s["end"] - s["t"] for s in segs if s["layout"] in FACE_LAYOUTS) / max(dur, 0.1)
    return {"segments": [{k: s[k] for k in ("t", "end", "layout")} for s in segs], "face_share": round(face, 2),
            "look": look}
