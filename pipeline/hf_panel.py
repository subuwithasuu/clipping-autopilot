"""HyperFrames top panel for split-screen clips (phase 2 upgrade of graphics.py).

build_and_render(beats, beat_times, duration, out_mp4) writes a standalone HyperFrames composition
(1080x864, the top panel of the 9:16 frame) and renders it with `npx hyperframes render`.
render.py then stacks it above the face-tracked speaker band.

Look (docs/motion-graphics-guide.md): near-black navy tinted to one accent blue, white type, Anton for big words,
Lato Black for labels. A drifting grid, a breathing glow, film grain and a progress bar keep the panel alive.
Every beat has its own move:
  keyword   letters slam in from blur with a small squash, the accent word gets a light sweep
  stat      odometer reels per digit with motion blur, a ring fills, then a landing pulse
  compare   bars grow with a moving shine, values count up, the winner glows
  flow      nodes pop on springs while an SVG connector draws between them
  checklist rows rise, check marks draw on
  quote     a big quote mark scales in, words rise one by one out of blur, an underline sweeps
Between beats: a 0.25 s zoom-blur cut with a light streak.

  python pipeline/hf_panel.py BEATS.json DURATION OUT.mp4 [--times 0,2.4,...]   (test on its own)
"""
from __future__ import annotations

import html
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
W, H = 1080, 864
FPS = 30


STYLE = None   # style recipe (state/styles/*.json) applied to custom beats of the clip being built; chosen in build()


def _weighted(r: dict) -> dict:
    """Random recipe, weighted by A/B lift (state/style_scores.json, scripts/style_ab.py) for styles with >= 2 scored clips."""
    import random
    try:
        sc = json.loads((ROOT / "state" / "style_scores.json").read_text())
    except Exception:  # noqa: BLE001
        sc = {}
    ks = list(r)
    return r[random.choices(ks, weights=[max(0.3, sc[k]["lift"]) if (sc.get(k, {}).get("n", 0) >= 2 or sc.get(k, {}).get("source") == "anim_proxy") else 1.0 for k in ks])[0]]


def pick_style(out_dir) -> dict | None:
    """~40% of clips get a random recipe (A/B vs the beat's own colours); CLIP_STYLE=<id> forces one, CLIP_STYLE=none disables. Logged to state/style_uses.json."""
    import random
    import sys
    sys.path.insert(0, str(ROOT / "scripts"))
    import styles
    r, force = styles.recipes(), os.environ.get("CLIP_STYLE", "")
    p_style = float(os.environ.get("STYLE_P") or 0.4)       # growth reels set 1: every faceless reel gets a multi-colour recipe, never the default blue
    try:
        import brain
        if brain.open_actions("style"):          # the trend stage asked for fresh looks: use a recipe far more often, then mark it handled
            p_style = 0.8
            brain.close("style")
    except Exception:  # noqa: BLE001
        pass
    rec = None if force == "none" or not r else r.get(force) if force else (_weighted(r) if random.random() < p_style else None)
    f = ROOT / "state" / "style_uses.json"
    try:
        log = json.loads(f.read_text()) if f.exists() else {}
        log[f"{Path(out_dir).parent.name}/{Path(out_dir).name}"] = rec["id"] if rec else "none"
        f.write_text(json.dumps(dict(list(log.items())[-300:]), indent=1))
    except Exception:  # noqa: BLE001
        pass
    return rec


def custom_beats() -> dict:
    """Beat types written by scripts/grow_animations.py: pipeline/custom_beats/<slug>.json = {html, css, js, ...}."""
    out = {}
    for f in sorted((ROOT / "pipeline" / "custom_beats").glob("*.json")):
        try:
            out[f.stem] = json.loads(f.read_text())
        except Exception:  # noqa: BLE001 - a bad file must never break rendering
            pass
    if STYLE:
        import styles
        out = {k: {**styles.apply_recipe(v, STYLE), "slug": k} for k, v in out.items()}   # keep the slug: css classes are keyed on it
    return out


def fill(tpl: str, b: dict) -> str:
    items = (b.get("items") or []) + [{}] * 6
    rep = {"text": esc(b.get("text")), "kicker": esc(b.get("kicker"))}
    for i in range(6):
        rep[f"label{i}"] = esc(items[i].get("label"))
        rep[f"value{i}"] = esc(items[i].get("value", ""))
    for k, v in rep.items():
        tpl = tpl.replace("{{" + k + "}}", v)
    return tpl


def esc(s) -> str:
    return html.escape(str(s or ""), quote=True)


def accent_html(text: str, accent: str | None) -> str:
    """Words as spans; the accent word gets the accent class."""
    out = []
    for w in str(text).split():
        cls = "w acc" if accent and re.sub(r"\W", "", w).lower() == re.sub(r"\W", "", accent).lower() else "w"
        out.append(f'<span class="{cls}">{esc(w)}</span>')
    return " ".join(out)


def fmt_value(v, prefix="", suffix="") -> str:
    if v is None:
        return ""
    v = float(v)
    s = f"{v:,.0f}" if v >= 100 or v == int(v) else f"{v:,.1f}"
    if v == int(v) and 1800 <= v <= 2100 and not (prefix or "").strip().startswith(("$", "€", "£")) and not suffix:
        s = f"{v:.0f}"                      # a year: "2020", never "2,020"
    return f"{(prefix or '').replace(' ', chr(160))}{s}{suffix or ''}"      # nbsp: a trailing space in the prefix was collapsed ("Year2,020")


def reels(text: str) -> str:
    """Odometer markup: each digit is a reel of 0-9 repeated 3 times; other characters are static."""
    out = []
    for ch in text:
        if ch.isdigit():
            cells = "".join(f"<i>{d % 10}</i>" for d in range(30))
            out.append(f'<span class="reel" data-d="{ch}"><span class="strip">{cells}</span></span>')
        else:
            out.append(f'<span class="ch">{esc(ch)}</span>')
    return "".join(out)


# hand-drawn 64x64 stroke icons (own artwork, no licence needed); name -> svg inner markup
ICONS = {
    "money": '<circle cx="32" cy="32" r="22"/><path d="M32 18 V46 M39 24 H28 a5 5 0 0 0 0 10 H36 a5 5 0 0 1 0 10 H25"/>',
    "rocket": '<path d="M32 8 C42 16 44 30 40 44 H24 C20 30 22 16 32 8 Z"/><circle cx="32" cy="26" r="4"/><path d="M24 40 L14 48 L22 50 M40 40 L50 48 L42 50 M32 48 V58"/>',
    "clock": '<circle cx="32" cy="32" r="23"/><path d="M32 16 V32 L43 38"/>',
    "chart": '<path d="M8 8 V56 H58"/><path d="M16 44 L28 30 L38 38 L56 14 M44 14 H56 V26"/>',
    "lock": '<rect x="14" y="28" width="36" height="26" rx="5"/><path d="M22 28 V20 a10 10 0 0 1 20 0 V28"/>',
    "fire": '<path d="M32 6 C34 18 48 22 48 38 a16 16 0 0 1 -32 0 C16 30 22 26 24 18 C28 22 30 20 32 6 Z"/>',
    "warning": '<path d="M32 8 L58 54 H6 Z"/><path d="M32 24 V38 M32 45 V47"/>',
    "spark": '<path d="M32 6 L38 26 L58 32 L38 38 L32 58 L26 38 L6 32 L26 26 Z"/>',
}


def env_html(b: dict) -> str:
    """Parallax environment layers (Blender scenes, assets/scenes) behind an obj3d beat; emitted by the section builders of hf_panel.build and hf_clip.build."""
    if b.get("type") != "obj3d" or not b.get("scene"):
        return ""
    sc = esc(b["scene"]); lk = b.get("look") if b.get("look") in ("halftone", "glitch", "thermal", "duotone") else ""
    return (f'<div class="envf" data-cam="{esc(b.get("camera") or "push")}" style="background-image:url(scenes/{sc}_far.jpg)"></div><div class="envn" style="background-image:url(scenes/{sc}_near.png)"></div>'
            + '<div class="fxr"></div><div class="fxp"></div><div class="vig"></div>' + (f'<div class="lk lk-{lk}"></div>' if lk else ""))


def beat_html(b: dict, k: int) -> str:
    t = b.get("type", "keyword")
    if t in custom_beats():
        return f'<div class="cb cb-{t}">{fill(custom_beats()[t]["html"], b)}</div>'
    kick = f'<div class="kicker">{esc(b.get("kicker"))}</div>' if b.get("kicker") else ""
    if t == "obj3d":       # Blender sprite-sheet object (assets/obj3d/<name>.png, 4x4 frames of a turntable) + caption
        return (f'<div class="o3"><div class="o3obj" style="background-image:url(obj3d/{esc(b.get("object", "chip"))}.png)"></div>'
                + (f'<div class="o3obj o3b" style="background-image:url(obj3d/{esc(b["object2"])}.png)"></div>' if b.get("object2") else "") + f'<div class="o3sh"></div>'
                + (f'<div class="o3m" style="background-image:url(obj3d/{esc(b["mascot"])}.png)"></div>' if b.get("mascot") else "")
                + f'<div class="big">{accent_html(b.get("text"), b.get("accent_word"))}</div></div>')
    if t == "stat":
        return (f'<div class="stat">{kick}<div class="ring"><svg viewBox="0 0 200 200"><circle class="track" cx="100" '
                f'cy="100" r="88"/><circle class="fill" cx="100" cy="100" r="88"/></svg></div>'
                f'<div class="num">{reels(fmt_value(b.get("value"), b.get("prefix"), b.get("suffix")))}</div>'
                f'<div class="label">{accent_html(b.get("text"), b.get("accent_word"))}</div></div>')
    if t == "compare":
        items = (b.get("items") or [])[:3]
        mx = max([float(i.get("value") or 0) for i in items] + [1])
        rows = "".join(
            f'<div class="row"><div class="rl">{esc(i.get("label"))}</div><div class="bar">'
            f'<div class="barfill" data-w="{max(0.06, float(i.get("value") or 0) / mx):.3f}"><div class="shine"></div>'
            f'</div></div><div class="rv">{reels(fmt_value(i.get("value"), b.get("prefix"), b.get("suffix")))}</div></div>'
            for i in items)
        return f'<div class="compare"><div class="title">{accent_html(b.get("text"), b.get("accent_word"))}</div>{rows}</div>'
    if t == "flow":
        items = (b.get("items") or [])[:4]
        nodes = "".join(f'<div class="node"><span>{esc(i.get("label"))}</span></div>' for i in items)
        return (f'<div class="flow"><div class="title">{accent_html(b.get("text"), b.get("accent_word"))}</div>'
                f'<div class="nodes n{len(items)}"><svg class="link" viewBox="0 0 1000 20" preserveAspectRatio="none">'
                f'<line x1="40" y1="10" x2="960" y2="10"/></svg>{nodes}</div></div>')
    if t == "checklist":
        items = (b.get("items") or [])[:4]
        rows = "".join(f'<div class="ck"><svg viewBox="0 0 40 40"><rect x="2" y="2" width="36" height="36" rx="9"/>'
                       f'<path d="M10 21 L17 28 L30 13"/></svg><span>{esc(i.get("label"))}</span></div>' for i in items)
        return f'<div class="check"><div class="title">{accent_html(b.get("text"), b.get("accent_word"))}</div>{rows}</div>'
    if t == "quote":
        return (f'<div class="quote"><div class="qm">&ldquo;</div><div class="qt">'
                f'{accent_html(b.get("text"), b.get("accent_word"))}</div><div class="ul"></div></div>')
    if t == "annotate":
        return (f'<div class="ann"><div class="big">{accent_html(b.get("text"), b.get("accent_word"))}</div>'
                f'<svg class="mark" viewBox="0 0 1080 864"><ellipse class="m-circ"/><path class="m-ul"/><path class="m-arr"/></svg></div>')
    if t == "ranking":
        items = (b.get("items") or [])[:4]
        rows = "".join(f'<div class="rk"><b>{i + 1}</b><span>{esc(it.get("label"))}</span></div>' for i, it in enumerate(items))
        return f'<div class="rank"><div class="title">{accent_html(b.get("text"), b.get("accent_word"))}</div>{rows}</div>'
    if t == "timeline":
        items = (b.get("items") or [])[:4]
        pts = "".join(f'<div class="tp"><i></i><span>{esc(it.get("label"))}</span></div>' for it in items)
        return (f'<div class="tline"><div class="title">{accent_html(b.get("text"), b.get("accent_word"))}</div>'
                f'<div class="tl"><div class="rail"></div>{pts}</div></div>')
    if t == "before_after":
        it = (b.get("items") or [{}, {}]) + [{}, {}]
        return (f'<div class="ba"><div class="title">{accent_html(b.get("text"), b.get("accent_word"))}</div><div class="pair">'
                f'<div class="side bef"><small>BEFORE</small>{esc(it[0].get("label"))}</div>'
                f'<svg class="arr" viewBox="0 0 80 40"><path d="M4 20 H68 M52 6 L68 20 L52 34"/></svg>'
                f'<div class="side aft"><small>AFTER</small>{esc(it[1].get("label"))}</div></div></div>')
    if t == "icon":
        ic = ICONS.get(b.get("icon"), ICONS["spark"])
        return (f'<div class="icon"><div class="ico"><svg viewBox="0 0 64 64">{ic}</svg></div>'
                f'<div class="label">{accent_html(b.get("text"), b.get("accent_word"))}</div></div>')
    # keyword (default)
    return f'<div class="keyword">{kick}<div class="big">{accent_html(b.get("text"), b.get("accent_word"))}</div></div>'


CSS = """
@font-face { font-family: Anton; src: url(fonts/Anton-Regular.ttf); }
@font-face { font-family: LatoBlack; src: url(fonts/Lato-Black.ttf); }
html, body { margin: 0; background: #070b18; }
#root { position: relative; width: 100%; height: 100%; overflow: hidden; color: #f5f7fc;
  font-family: LatoBlack, sans-serif; }
.bg { position: absolute; inset: 0; background: radial-gradient(120% 90% at 50% 110%, #12204a 0%, #0a1024 55%, #070b18 100%); }
.grid { position: absolute; left: -100px; top: -100px; width: 1280px; height: 1064px; opacity: .16;
  background-image: linear-gradient(#60a5fa 1px, transparent 1px), linear-gradient(90deg, #60a5fa 1px, transparent 1px);
  background-size: 72px 72px; }
.glow { position: absolute; left: 290px; top: 230px; width: 500px; height: 500px; border-radius: 50%;
  background: radial-gradient(circle, rgba(37,99,235,.55) 0%, rgba(37,99,235,0) 70%); }
.grain { position: absolute; inset: 0; opacity: .07; mix-blend-mode: overlay;
  background-image: url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='160' height='160'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='.9' numOctaves='2' seed='7'/></filter><rect width='160' height='160' filter='url(%23n)'/></svg>"); }
.progress { position: absolute; left: 0; bottom: 0; height: 6px; width: 1080px; background: #60a5fa;
  transform-origin: 0 50%; box-shadow: 0 0 18px #60a5fa; }
.streak { position: absolute; left: 0; top: 380px; width: 1080px; height: 90px; opacity: 0;
  background: linear-gradient(90deg, transparent, rgba(147,197,253,.9), transparent); filter: blur(18px); }
.scene { position: absolute; inset: 0; display: flex; align-items: center; justify-content: center;
  padding: 230px 70px 70px; box-sizing: border-box; }
.inner { transform-style: preserve-3d; perspective: 1200px; width: 100%; display: flex; flex-direction: column; align-items: center; text-align: center; }
.w { display: inline-block; }
.acc { color: #60a5fa; background: linear-gradient(100deg, #60a5fa 30%, #e0f2fe 50%, #60a5fa 70%);
  background-size: 300% 100%; background-position: 100% 0; -webkit-background-clip: text; background-clip: text;
  -webkit-text-fill-color: transparent; }
.kicker { font-size: 34px; letter-spacing: 6px; color: #93c5fd; text-transform: uppercase; margin-bottom: 18px; }
.envf, .envn { position: absolute; left: 0; top: 0; width: 100%; height: 100%; background-size: cover; background-position: center; }
.envn { z-index: 1; }
.envf { filter: contrast(1.22) saturate(1.25) brightness(1.05) blur(2.5px); }   /* depth of field: far layer soft */
.fxp { position: absolute; inset: -10% 0; z-index: 3; pointer-events: none; opacity: .75; background: radial-gradient(circle, rgba(255,255,255,.9) 0 2px, transparent 3px) 0 0 / 130px 170px, radial-gradient(circle, rgba(255,230,160,.8) 0 3px, transparent 4px) 60px 80px / 210px 250px; }
.fxr { position: absolute; inset: 0; z-index: 3; pointer-events: none; mix-blend-mode: screen; opacity: .5; background: conic-gradient(from 200deg at 15% -10%, transparent 0deg, rgba(255,240,200,.55) 8deg, transparent 18deg, rgba(255,240,200,.35) 30deg, transparent 42deg); }
.envn { filter: contrast(1.15) saturate(1.2); }
.vig { position: absolute; inset: 0; z-index: 4; pointer-events: none; background: radial-gradient(ellipse at 50% 45%, transparent 45%, rgba(0,0,10,.55) 100%); }
.lk { position: absolute; inset: 0; z-index: 5; pointer-events: none; }
.lk-halftone { background: radial-gradient(circle, #000 32%, transparent 36%) 0 0 / 16px 16px; mix-blend-mode: multiply; opacity: .55; }
.lk-thermal { background: linear-gradient(0deg, #ff1e00 0%, #ffb300 35%, #fff200 55%, #00d5ff 80%, #3d1bff 100%); mix-blend-mode: color; opacity: .9; }
.lk-duotone { background: linear-gradient(160deg, #2b0a6b, #ff3c8e); mix-blend-mode: color; opacity: .95; }
.lk-glitch { background: repeating-linear-gradient(0deg, rgba(255,0,80,.28) 0 3px, rgba(0,255,255,.22) 3px 6px, transparent 6px 12px); mix-blend-mode: screen; opacity: .6; }
.o3 { position: relative; z-index: 2; display: flex; flex-direction: column; align-items: center; margin-top: -330px; }       /* keep the caption above the bottom 20% safe zone */
.o3obj { width: 540px; height: 540px; background-size: 2160px 2160px; background-repeat: no-repeat; filter: hue-rotate(calc(-1 * var(--hr, 0deg))) drop-shadow(0 30px 40px rgba(0,0,0,.45)); }   /* the scene hue-rotate must not recolour the 3D object */
.o3b { position: absolute; width: 300px; height: 300px; background-size: 1200px 1200px; right: -90px; bottom: 90px; }
.o3m { position: absolute; left: -330px; bottom: -150px; width: 700px; height: 700px; background-size: 2800px 2800px; z-index: 3; filter: saturate(1.7) contrast(1.1) hue-rotate(calc(-1 * var(--hr, 0deg))) drop-shadow(0 24px 30px rgba(0,0,0,.5)); }
.o3tag { font: 700 26px LatoBlack, sans-serif; letter-spacing: 4px; color: #bfe9ff; text-transform: uppercase; margin-top: 14px; padding: 4px 14px; border: 2px solid rgba(191,233,255,.6); border-radius: 6px; }
.o3sh { width: 380px; height: 36px; margin-top: -30px; border-radius: 50%; background: radial-gradient(ellipse, rgba(0,0,0,.5), transparent 70%); }
.o3 .big { font-family: Anton; font-size: 58px; line-height: 1.05; text-transform: uppercase; max-width: 860px; margin-top: -10px; padding: 14px 30px; border-radius: 20px; border-left: 10px solid #fbbf24; margin-top: 8px; background: rgba(8,10,26,.68); text-shadow: 0 3px 10px rgba(0,0,0,.6); text-align: center; }
.keyword .big { font-family: Anton; font-size: 118px; line-height: 1.02; text-transform: uppercase; max-width: 940px; }
.stat { position: relative; display: flex; flex-direction: column; align-items: center; }
.ring { position: absolute; top: 30px; width: 330px; height: 330px; opacity: .9; }
.ring svg { width: 100%; height: 100%; transform: rotate(-90deg); }
.ring circle { fill: none; stroke-width: 7; }
.ring .track { stroke: rgba(96,165,250,.15); }
.ring .fill { stroke: #60a5fa; stroke-dasharray: 553; stroke-dashoffset: 553; stroke-linecap: round; }
.num { font-family: Anton; font-size: 170px; line-height: 1; display: flex; margin-top: 90px; height: 172px;
  text-shadow: 0 0 40px rgba(96,165,250,.45); }
.reel { display: inline-block; height: 1em; overflow: hidden; position: relative; }
.strip { display: flex; flex-direction: column; }
.strip i { font-style: normal; height: 1em; line-height: 1em; display: block; }
.ch { display: inline-block; line-height: 1em; }
.label { font-size: 46px; margin-top: 80px; max-width: 900px; line-height: 1.2; }
.title { font-size: 56px; margin-bottom: 40px; line-height: 1.2; max-width: 940px; }
.compare, .flow, .check { width: 100%; }
.row { display: flex; align-items: center; gap: 22px; margin: 22px 0; }
.rl { width: 300px; text-align: right; font-size: 34px; line-height: 1.1; color: #cbd5e1; }
.bar { flex: 1; height: 64px; border-radius: 14px; background: rgba(96,165,250,.12); overflow: hidden; position: relative; }
.barfill { position: absolute; left: 0; top: 0; bottom: 0; width: 100%; border-radius: 14px;
  background: linear-gradient(90deg, #2563eb, #60a5fa); transform-origin: 0 50%; overflow: hidden; }
.shine { position: absolute; top: 0; bottom: 0; width: 140px; left: -160px;
  background: linear-gradient(90deg, transparent, rgba(255,255,255,.55), transparent); }
.rv { width: 230px; text-align: left; font-family: Anton; font-size: 56px; display: flex; height: 58px; }
.nodes { position: relative; display: flex; justify-content: space-between; gap: 18px; }
.link { position: absolute; left: 0; right: 0; top: 50%; width: 100%; height: 20px; margin-top: -10px; }
.link line { stroke: #60a5fa; stroke-width: 4; stroke-dasharray: 1000; stroke-dashoffset: 1000; }
.node { position: relative; flex: 1; display: flex; align-items: center; justify-content: center; min-height: 150px;
  border-radius: 24px; padding: 14px; background: rgba(15,27,61,.92); border: 2px solid rgba(96,165,250,.6);
  box-shadow: 0 0 30px rgba(37,99,235,.35); font-size: 36px; line-height: 1.15; }
.ck { display: flex; align-items: center; gap: 28px; margin: 24px auto; width: 860px; text-align: left; font-size: 54px; }
.ck svg { width: 72px; height: 72px; flex: none; }
.ck rect { fill: rgba(37,99,235,.18); stroke: #60a5fa; stroke-width: 2.5; }
.ck path { fill: none; stroke: #e0f2fe; stroke-width: 4.5; stroke-linecap: round; stroke-linejoin: round;
  stroke-dasharray: 40; stroke-dashoffset: 40; }
.ann { position: relative; width: 100%; display: flex; justify-content: center; }
.ann .big { font-family: Anton; font-size: 104px; line-height: 1.1; text-transform: uppercase; max-width: 900px; }
.mark { position: absolute; left: -70px; top: -230px; width: 1080px; height: 864px; pointer-events: none; overflow: visible; }
.mark * { fill: none; stroke: #fbbf24; stroke-width: 7; stroke-linecap: round; stroke-linejoin: round; filter: drop-shadow(0 0 8px rgba(251,191,36,.7)); }
.cb { overflow: hidden; max-height: 720px; max-width: 960px; }
.rank, .tline, .ba, .icon { width: 100%; }
.rk { display: flex; align-items: center; gap: 30px; margin: 20px auto; width: 860px; padding: 16px 28px; font-size: 52px;
  text-align: left; border-radius: 22px; background: rgba(15,27,61,.92); border: 2px solid rgba(96,165,250,.5); }
.rk b { font-family: Anton; font-size: 84px; line-height: 1; color: #60a5fa; width: 70px; text-align: center; }
.tl { position: relative; display: flex; justify-content: space-between; padding-top: 40px; }
.rail { position: absolute; left: 4%; right: 4%; top: 52px; height: 6px; border-radius: 3px; background: #60a5fa;
  transform-origin: 0 50%; box-shadow: 0 0 18px #60a5fa; }
.tp { position: relative; flex: 1; display: flex; flex-direction: column; align-items: center; font-size: 34px; line-height: 1.15; padding: 0 8px; }
.tp i { width: 34px; height: 34px; border-radius: 50%; background: #e0f2fe; border: 6px solid #2563eb; margin-bottom: 26px;
  box-shadow: 0 0 24px #60a5fa; }
.pair { display: flex; align-items: center; justify-content: center; gap: 18px; }
.side { flex: 1; min-height: 250px; display: flex; flex-direction: column; align-items: center; justify-content: center;
  border-radius: 26px; padding: 20px; font-family: Anton; font-size: 62px; line-height: 1.1; text-transform: uppercase; }
.side small { font-family: LatoBlack; font-size: 30px; letter-spacing: 5px; margin-bottom: 14px; opacity: .8; }
.bef { background: rgba(100,116,139,.18); border: 2px solid rgba(148,163,184,.4); color: #94a3b8; }
.aft { background: rgba(37,99,235,.28); border: 2px solid #60a5fa; box-shadow: 0 0 40px rgba(96,165,250,.5); }
.arr { width: 90px; height: 50px; flex: none; }
.arr path { fill: none; stroke: #60a5fa; stroke-width: 5; stroke-linecap: round; stroke-linejoin: round;
  stroke-dasharray: 120; stroke-dashoffset: 120; }
.icon { display: flex; flex-direction: column; align-items: center; }
.ico { width: 300px; height: 300px; }
.ico svg { width: 100%; height: 100%; fill: none; stroke: #60a5fa; stroke-width: 2.6; stroke-linecap: round;
  stroke-linejoin: round; filter: drop-shadow(0 0 16px rgba(96,165,250,.7)); }
.ico path, .ico circle, .ico rect { stroke-dasharray: 400; stroke-dashoffset: 400; }
.icon .label { margin-top: 36px; font-size: 64px; }
.node, .rk, .side { transform: perspective(900px) rotateX(0deg); }
.quote { position: relative; display: flex; flex-direction: column; align-items: center; }
.qm { font-family: Anton; font-size: 260px; line-height: .6; color: #2563eb; height: 130px; }
.qt { font-family: Anton; font-size: 92px; line-height: 1.08; max-width: 940px; text-transform: uppercase; }
.ul { width: 520px; height: 8px; margin-top: 26px; border-radius: 4px; background: #60a5fa; transform-origin: 0 50%;
  box-shadow: 0 0 20px #60a5fa; }
"""

JS = """
const CUSTOM = __CUSTOM__; // stagger cap (hyperframes-animation: items x stagger <= ~0.5 s so an arrival reads as one beat)
const SG = (n, g) => Math.min(g, 0.5 / Math.max(n || 1, 1));
const B = __BEATS__; const DUR = __DUR__;
const tl = gsap.timeline({ paused: true });
// ambient life over the whole clip
tl.fromTo(".grid", { x: 0, y: 0 }, { x: -72, y: -72, duration: DUR, ease: "none" }, 0);
tl.fromTo(".glow", { scale: 0.9, opacity: 0.7 }, { scale: 1.15, opacity: 1, duration: 2.2, ease: "sine.inOut",
  yoyo: true, repeat: Math.max(0, Math.floor(DUR / 2.2) - 1) }, 0);
tl.fromTo(".progress", { scaleX: 0 }, { scaleX: 1, duration: DUR, ease: "none" }, 0);

function odometer(scope, at, dur) {
  scope.querySelectorAll(".reel").forEach((r, i) => {
    const d = +r.dataset.d, strip = r.querySelector(".strip");
    tl.fromTo(strip, { y: "0em", filter: "blur(6px)" },
      { y: -(20 + d) + "em", filter: "blur(0px)", duration: dur, ease: "power4.out" }, at + i * 0.06);
  });
}
B.forEach((b, k) => {
  const s = document.getElementById("s" + k), t0 = b.t, len = b.len;
  const inner = s.querySelector(".inner");
  // entrance cut (zoom-blur) and exit
  const first = k === 0;   // frame 0 is the thumbnail and must read with sound off: no blur-in on the first beat
  if (!first) {
    tl.fromTo(inner, { scale: 1.18, filter: "blur(14px)", opacity: 0 },
      { scale: 1, filter: "blur(0px)", opacity: 1, duration: 0.32, ease: "expo.out", immediateRender: false }, t0);
    tl.fromTo(".streak", { opacity: 0.85, x: -300 },
      { opacity: 0, x: 300, duration: 0.3, ease: "power2.out", immediateRender: false }, t0);
  }
  tl.fromTo(inner, { y: 0, rotationX: 2.5 }, { y: -14, rotationX: -2.5, duration: Math.max(len, 0.5), ease: "sine.inOut" }, t0);   // slow drift + gentle 3D tilt, never still
  tl.fromTo(".glow", { x: 0 }, { x: -40, duration: Math.max(len, 0.5), ease: "sine.inOut" }, t0);   // parallax: background moves slower, opposite way
  tl.fromTo(".grid", { rotation: 0 }, { rotation: 0.6, duration: Math.max(len, 0.5), ease: "sine.inOut" }, t0);
  if (len > 0.7) tl.to(inner, { opacity: 0, scale: 0.96, duration: 0.22, ease: "power3.in" }, t0 + len - 0.24);   // exit = ~70% of entrance, ease-in
  const kick = s.querySelector(".kicker");
  if (kick) tl.fromTo(kick, { opacity: 0, y: -24 }, { opacity: 1, y: 0, duration: 0.5, ease: "expo.out" }, t0 + 0.05);
  const words = s.querySelectorAll(".big .w, .qt .w, .label .w, .title .w");
  if (b.type === "keyword" && first) {
    tl.fromTo(s.querySelector(".big"), { scale: 1.12 }, { scale: 1, duration: 0.6, ease: "back.out(2)" }, 0);
  } else if (b.type === "obj3d") {
    const ef = s.querySelector(".envf"), en = s.querySelector(".envn");
    const cam = ef ? ef.dataset.cam : "push", L = Math.max(len, 0.6);
    if (ef) tl.fromTo(ef, cam === "pan" ? { scale: 1.2, x: -50 } : cam === "drift" ? { scale: 1.1, rotation: -1.2 } : { scale: 1.04, y: 0 },
      cam === "pan" ? { scale: 1.2, x: 50, duration: L, ease: "none" } : cam === "drift" ? { scale: 1.16, rotation: 1.2, y: -20, duration: L, ease: "none" } : { scale: 1.16, y: -26, duration: L, ease: "none" }, t0);   // continuous camera: push-in / pan / drift
    const fp = s.querySelector(".fxp"); if (fp) tl.fromTo(fp, { y: 0 }, { y: -170, duration: L, ease: "none" }, t0);   // drifting dust = depth cue
    const fr = s.querySelector(".fxr"); if (fr) tl.fromTo(fr, { rotation: -3, opacity: 0.35 }, { rotation: 3, opacity: 0.6, duration: L, ease: "sine.inOut" }, t0);
    const lkEl = s.querySelector(".lk-glitch"); if (lkEl) tl.fromTo(lkEl, { x: -14 }, { x: 14, duration: 0.12, ease: "steps(3)", yoyo: true, repeat: Math.ceil(L / 0.12) }, t0);      // far layer: slow push-in
    if (en) tl.fromTo(en, { scale: 1.0, y: 0, x: 18 }, { scale: 1.3, y: 60, x: -30, duration: Math.max(len, 0.6), ease: "none" }, t0);   // near layer: faster = parallax depth
    const ob = s.querySelector(".o3obj"), sh = s.querySelector(".o3sh"), st = {f: 0}, turns = Math.max(1, len / 1.8);
    tl.fromTo(ob, { scale: 0.2, y: 120, opacity: 0 }, { scale: 1, y: 0, opacity: 1, duration: 0.55, ease: "back.out(2.4)", immediateRender: false }, t0 + 0.02);
    tl.to(st, { f: 6.28 * turns, duration: Math.max(len, 0.6), ease: "none", onUpdate: () => {   // sway +-45 deg around face-on (frame 0), never edge-on
      const i = (16 + Math.round(Math.sin(st.f) * 2)) % 16, sz = 540;
      ob.style.backgroundPosition = (-(i % 4) * sz) + "px " + (-Math.floor(i / 4) * sz) + "px";
      const mo = s.querySelector(".o3m"); if (mo) { const k = (16 + Math.round(Math.sin(st.f * 0.8) * 2)) % 16; mo.style.backgroundPosition = (-(k % 4) * 700) + "px " + (-Math.floor(k / 4) * 700) + "px"; }
      const o2 = s.querySelector(".o3b"); if (o2) { const j = (16 - Math.round(Math.sin(st.f) * 2)) % 16; o2.style.backgroundPosition = (-(j % 4) * 300) + "px " + (-Math.floor(j / 4) * 300) + "px"; } } }, t0);
    tl.fromTo(ob, { y: -6 }, { y: 18, duration: 1.1, ease: "sine.inOut", yoyo: true, repeat: Math.ceil(len / 1.1) }, t0 + 0.55);
    const mm = s.querySelector(".o3m");
    if (mm) { tl.fromTo(mm, { x: -200, opacity: 0, rotation: -8 }, { x: 0, opacity: 1, rotation: 0, duration: 0.5, ease: "back.out(1.8)", immediateRender: false }, t0 + 0.35);
      tl.fromTo(mm, { y: 0, rotation: -4, scaleY: 1 }, { y: -26, rotation: 4, scaleY: 1.06, duration: 0.45, ease: "sine.inOut", yoyo: true, repeat: Math.ceil(len / 0.45) }, t0 + 0.85);   // idle: bob + sway + squash
      tl.to(st, { f: st.f, duration: 0.001, onUpdate: () => {} }, t0); }
    tl.fromTo(sh, { scaleX: 0.5, opacity: 0 }, { scaleX: 1, opacity: 1, duration: 0.5, ease: "power2.out", immediateRender: false }, t0 + 0.1);
    tl.fromTo(words, { y: 60, opacity: 0, scale: 1.3 }, { y: 0, opacity: 1, scale: 1, duration: 0.4, ease: "back.out(2)", stagger: SG(words.length, 0.08) }, t0 + 0.25);
  } else if (b.type === "keyword") {
    tl.fromTo(words, { scale: 1.7, opacity: 0, filter: "blur(10px)", scaleY: 0.82 },
      { scale: 1, scaleY: 1, opacity: 1, filter: "blur(0px)", duration: 0.45, ease: "back.out(2.2)", stagger: SG(words.length, 0.08) }, t0 + 0.08);
  } else if (b.type === "quote") {
    tl.fromTo(s.querySelector(".qm"), { scale: 0, rotation: -12 }, { scale: 1, rotation: 0, duration: 0.5, ease: "back.out(2)" }, t0);
    tl.fromTo(words, { y: 50, opacity: 0, filter: "blur(8px)" },
      { y: 0, opacity: 1, filter: "blur(0px)", duration: 0.4, ease: "expo.out", stagger: SG(words.length, 0.07) }, t0 + 0.15);
    tl.fromTo(s.querySelector(".ul"), { scaleX: 0 }, { scaleX: 1, duration: 0.6, ease: "expo.inOut" }, t0 + 0.2 + words.length * 0.07);
  } else {
    tl.fromTo(words, { y: 34, opacity: 0, filter: "blur(6px)" },
      { y: 0, opacity: 1, filter: "blur(0px)", duration: 0.4, ease: "expo.out", stagger: SG(words.length, 0.05) }, t0 + 0.1);
  }
  if (b.type === "stat") {
    tl.fromTo(s.querySelector(".ring .fill"), { strokeDashoffset: 553 }, { strokeDashoffset: 60, duration: 1.1, ease: "power3.out" }, t0 + 0.1);
    odometer(s.querySelector(".num"), t0 + 0.1, 1.0);
    tl.fromTo(s.querySelector(".num"), { scale: 1 }, { scale: 1.08, duration: 0.14, yoyo: true, repeat: 1, ease: "power2.out" }, t0 + 1.25);
  }
  if (b.type === "compare") {
    s.querySelectorAll(".row").forEach((r, i) => {
      const f = r.querySelector(".barfill"), at = t0 + 0.25 + i * 0.22;
      tl.fromTo(r, { x: -60, opacity: 0 }, { x: 0, opacity: 1, duration: 0.35, ease: "expo.out" }, at - 0.1);
      tl.fromTo(f, { scaleX: 0 }, { scaleX: +f.dataset.w, duration: 0.9, ease: "power3.out" }, at);
      tl.fromTo(r.querySelector(".shine"), { x: 0 }, { x: 1100, duration: 0.9, ease: "power2.inOut" }, at + 0.6);
      odometer(r.querySelector(".rv"), at, 0.9);
    });
  }
  if (b.type === "flow") {
    tl.fromTo(s.querySelector(".link line"), { strokeDashoffset: 1000 }, { strokeDashoffset: 0, duration: 1.0, ease: "power2.inOut" }, t0 + 0.25);
    tl.fromTo(s.querySelectorAll(".node"), { scale: 0.4, opacity: 0, y: 30 },
      { scale: 1, opacity: 1, y: 0, duration: 0.5, ease: "back.out(2.4)", stagger: SG(s.querySelectorAll(".node").length, 0.28) }, t0 + 0.2);
  }
  if (b.type === "checklist") {
    s.querySelectorAll(".ck").forEach((r, i) => {
      const at = t0 + 0.25 + i * 0.35;
      tl.fromTo(r, { y: 40, opacity: 0 }, { y: 0, opacity: 1, duration: 0.4, ease: "expo.out" }, at);
      tl.fromTo(r.querySelector("path"), { strokeDashoffset: 40 }, { strokeDashoffset: 0, duration: 0.35, ease: "power2.out" }, at + 0.2);
    });
  }
  if (b.type === "annotate") {
    const a = s.querySelector(".acc") || s.querySelector(".big .w"), box = s.querySelector(".ann").getBoundingClientRect();
    const r = a.getBoundingClientRect(), svg = s.querySelector(".mark"), sb = svg.getBoundingClientRect();
    const cx = r.left + r.width / 2 - sb.left, cy = r.top + r.height / 2 - sb.top, rx = r.width / 2 + 30, ry = r.height / 2 + 18;
    const ell = s.querySelector(".m-circ");   // hand-drawn: slightly open, wobbly ellipse as a path
    const pts = []; for (let i = 0; i <= 40; i++) { const t2 = -0.3 + i / 40 * (Math.PI * 2 + 0.6), w = 1 + 0.04 * Math.sin(i * 1.7);
      pts.push((cx + Math.cos(t2) * rx * w).toFixed(1) + " " + (cy + Math.sin(t2) * ry * w).toFixed(1)); }
    const circ = document.createElementNS("http://www.w3.org/2000/svg", "path"); circ.setAttribute("d", "M" + pts.join(" L")); ell.replaceWith(circ);
    const ul = s.querySelector(".m-ul"), ar = s.querySelector(".m-arr"), by = cy + ry + 26;
    ul.setAttribute("d", `M${cx - rx} ${by} q ${rx * 0.5} -14 ${rx} 0 t ${rx} 0`);
    const sx = cx + rx + 120, sy = cy + ry + 110, ex = sx - 100, ey = sy - 70;   // arrow comes from lower right, points at the circle
    ar.setAttribute("d", `M${sx} ${sy} q -70 0 -100 -70 M${ex} ${ey} l 32 4 M${ex} ${ey} l 6 34`);
    [circ, ul, ar].forEach(el => { const L = el.getTotalLength(); el.style.strokeDasharray = L; el.style.strokeDashoffset = L; });
    tl.fromTo(circ, { strokeDashoffset: circ.getTotalLength() }, { strokeDashoffset: 0, duration: 0.55, ease: "power2.inOut" }, t0 + 0.7);
    tl.fromTo(ul, { strokeDashoffset: ul.getTotalLength() }, { strokeDashoffset: 0, duration: 0.4, ease: "power2.out" }, t0 + 1.2);
    tl.fromTo(ar, { strokeDashoffset: ar.getTotalLength() }, { strokeDashoffset: 0, duration: 0.45, ease: "power2.out" }, t0 + 1.5);
  }
  if (b.type === "ranking") {
    s.querySelectorAll(".rk").forEach((r, i) => {
      tl.fromTo(r, { x: -140, rotationX: 40, opacity: 0 }, { x: 0, rotationX: 0, opacity: 1, duration: 0.5, ease: "expo.out" }, t0 + 0.25 + i * 0.3);
      tl.fromTo(r.querySelector("b"), { scale: 2.2 }, { scale: 1, duration: 0.4, ease: "back.out(2.4)" }, t0 + 0.3 + i * 0.3);
    });
  }
  if (b.type === "timeline") {
    tl.fromTo(s.querySelector(".rail"), { scaleX: 0 }, { scaleX: 1, duration: 1.1, ease: "power2.inOut" }, t0 + 0.2);
    s.querySelectorAll(".tp").forEach((p, i, a) => {
      tl.fromTo(p.querySelector("i"), { scale: 0 }, { scale: 1, duration: 0.4, ease: "back.out(3)" }, t0 + 0.3 + i * (1.0 / a.length));
      tl.fromTo(p.querySelector("span"), { y: 24, opacity: 0 }, { y: 0, opacity: 1, duration: 0.4, ease: "expo.out" }, t0 + 0.4 + i * (1.0 / a.length));
    });
  }
  if (b.type === "before_after") {
    tl.fromTo(s.querySelector(".bef"), { x: -80, rotationY: 25, opacity: 0 }, { x: 0, rotationY: 0, opacity: 1, duration: 0.5, ease: "expo.out" }, t0 + 0.2);
    tl.fromTo(s.querySelector(".arr path"), { strokeDashoffset: 120 }, { strokeDashoffset: 0, duration: 0.5, ease: "power2.inOut" }, t0 + 0.6);
    tl.fromTo(s.querySelector(".aft"), { x: 80, scale: 0.8, rotationY: -25, opacity: 0 }, { x: 0, scale: 1, rotationY: 0, opacity: 1, duration: 0.6, ease: "back.out(2)" }, t0 + 0.9);
  }
  if (b.type === "icon") {
    tl.fromTo(s.querySelectorAll(".ico path, .ico circle, .ico rect"), { strokeDashoffset: 400 }, { strokeDashoffset: 0, duration: 0.9, ease: "power2.inOut", stagger: 0.1 }, t0 + 0.1);
    tl.fromTo(s.querySelector(".ico"), { scale: 0.7, rotation: -8 }, { scale: 1, rotation: 0, duration: 0.7, ease: "back.out(2)" }, t0 + 0.1);
  }
  if (CUSTOM[b.type]) CUSTOM[b.type](s, t0, len, b, tl);
  const acc = s.querySelectorAll(".acc");
  if (acc.length) tl.fromTo(acc, { backgroundPosition: "100% 0" }, { backgroundPosition: "0% 0", duration: 0.9, ease: "power2.inOut" }, t0 + 0.5);
});
window.__timelines["panel"] = tl;
"""


def custom_css() -> str:
    return "".join(c.get("css", "") for c in custom_beats().values())


def js_for(meta: list[dict], duration: float) -> str:
    """Panel/beat JS with beats, duration and custom beat functions filled in (hf_clip.py uses this too)."""
    custom = "{" + ",".join(f"{json.dumps(k)}: function(s, t0, len, b, tl) {{ {c.get('js', '')} }}"
                            for k, c in custom_beats().items()) + "}"
    return JS.replace("__CUSTOM__", custom).replace("__BEATS__", json.dumps(meta)).replace("__DUR__", f"{duration:.3f}")


def apply_palette(doc: str, nbeats: int, duration: float, out_dir: Path, tl: str) -> str:
    """Colour engine (pipeline/palette.py): blue family -> OKLCH harmony palette, multi-stop gradient bg, per-scene hue rotation, slow bg hue drift. PALETTE=off disables."""
    for nm in set(re.findall(r"obj3d/([a-z0-9_]+)\.png", doc)):       # Blender sprite sheets used by obj3d beats
        src = ROOT / "assets" / "obj3d" / f"{nm}.png"
        if src.exists():
            (Path(out_dir) / "obj3d").mkdir(exist_ok=True); shutil.copy(src, Path(out_dir) / "obj3d" / f"{nm}.png")
    for nm in set(re.findall(r"scenes/([a-z0-9_]+)_(?:far|near)\.(?:jpg|png)", doc)):
        for ext in ("far.jpg", "near.png"):
            src = ROOT / "assets" / "scenes" / f"{nm}_{ext}"
            if src.exists():
                (Path(out_dir) / "scenes").mkdir(exist_ok=True); shutil.copy(src, Path(out_dir) / "scenes" / f"{nm}_{ext}")
    if os.environ.get("PALETTE") == "off":
        return doc
    import palette
    th = palette.theme(STYLE, Path(out_dir).name + str(nbeats))
    doc = palette.retheme(doc, th)
    doc = re.sub(r"(\.bg2? \{ position: absolute; inset: 0; )background:[^;]*;", lambda m: m.group(1) + palette.gradient_css(th), doc)
    fl = palette.scene_filters(th, max(nbeats, 1))
    doc = re.sub(r'<section id="s(\d+)" class="clip (scene|layer)"', lambda m: f'<section id="s{m.group(1)}" class="clip {m.group(2)}" style="--hr:{fl[int(m.group(1)) % len(fl)]}deg;filter:hue-rotate(var(--hr))"', doc)
    doc = doc.replace(f'window.__timelines["{tl}"] = tl;', 'tl.fromTo(".bg, .bg2", {filter: "hue-rotate(0deg)"}, {filter: "hue-rotate(50deg)", duration: %.3f, ease: "none"}, 0);\nwindow.__timelines["%s"] = tl;' % (duration, tl), 1)
    # bible motion: zoom punch on every scene entrance (1.10 -> 1 in 0.35 s expo.out) + slow push-in (1 -> 1.05) for the rest of the scene
    tw = []
    for m in re.finditer(r'<section id="([a-z]+\d+)" class="clip (?:scene|layer)"[^>]*?data-start="([\d.]+)" data-duration="([\d.]+)"', doc):
        sid, t0, ln = m.group(1), float(m.group(2)), float(m.group(3))
        tw.append(f'tl.fromTo("#{sid}", {{scale: 1.10}}, {{scale: 1, duration: 0.35, ease: "expo.out", immediateRender: false}}, {t0});')
        if sid.startswith("kt"):                                                # camera drift on the scene behind kinetic text
            tw.append(f'tl.fromTo("#{sid} .envf", {{scale: 1.06, x: -30}}, {{scale: 1.2, x: 30, duration: {max(ln, 0.6):.3f}, ease: "none"}}, {t0});')
        if ln > 0.6:
            tw.append(f'tl.to("#{sid}", {{scale: 1.05, duration: {ln - 0.35:.3f}, ease: "none"}}, {t0 + 0.35:.3f});')
    first = min(((float(m.group(2)), m.group(1)) for m in re.finditer(r'<section id="([a-z]+\d+)" class="clip (?:scene|layer)"[^>]*?data-start="([\d.]+)"', doc)), default=None)   # earliest section of any kind (kt0 = kinetic hook)
    if first:                                                                   # hook spike on the section that starts first (not always s0)
        h0, hid = first
        tw.append(f'tl.fromTo("#{hid}", {{scale: 1.55, rotation: -6, x: -90}}, {{scale: 1, rotation: 0, x: 0, duration: 0.7, ease: "expo.out", immediateRender: false}}, {h0});')
        tw.append(f'tl.fromTo("#{hid}", {{y: -60, x: -28}}, {{y: 60, x: 28, duration: 0.07, ease: "steps(2)", yoyo: true, repeat: 17, immediateRender: false}}, {h0 + 0.3});')
    else:
        print("hook spike: no first scene section found", file=sys.stderr)
    doc = doc.replace(f'window.__timelines["{tl}"] = tl;', "\n".join(tw) + f'\nwindow.__timelines["{tl}"] = tl;', 1)
    (Path(out_dir) / "theme.json").write_text(json.dumps(th))
    return doc


def build(beats: list[dict], times: list[float], duration: float, out_dir: Path) -> Path:
    global STYLE
    STYLE = pick_style(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "fonts").mkdir(exist_ok=True)
    for f in ("Anton-Regular.ttf", "Lato-Black.ttf"):
        shutil.copy(ROOT / "assets" / "fonts" / f, out_dir / "fonts" / f)
    shutil.copy(ROOT / "assets" / "vendor" / "gsap.min.js", out_dir / "gsap.min.js")
    scenes, meta = [], []
    for k, b in enumerate(beats):
        t0 = round(times[k], 3)
        t1 = round(times[k + 1] if k + 1 < len(beats) else duration, 3)
        ln = max(0.2, t1 - t0)
        meta.append({"t": t0, "len": round(ln, 3), "type": b.get("type", "keyword")})
        scenes.append(f'<section id="s{k}" class="clip scene" data-start="{t0}" data-duration="{ln:.3f}" '
                      f'data-track-index="2">{env_html(b)}<div class="inner">{beat_html(b, k)}</div></section>')
    doc = f"""<!doctype html>
<html lang="en"><head><meta charset="UTF-8"/><meta name="viewport" content="width={W}, height={H}"/>
<title>panel</title><script src="gsap.min.js"></script><style>{CSS}{custom_css()}</style></head>
<body>
<div id="root" data-composition-id="panel" data-start="0" data-width="{W}" data-height="{H}" data-fps="{FPS}"
  data-duration="{duration:.3f}">
  <div class="bg"></div><div class="grid"></div><div class="glow"></div>
  {''.join(scenes)}
  <div class="streak"></div><div class="grain"></div><div class="progress"></div>
</div>
<script>{js_for(meta, duration)}</script>
</body></html>"""
    doc = apply_palette(doc, len(beats), duration, out_dir, "panel")
    (out_dir / "index.html").write_text(doc, encoding="utf-8")
    return out_dir / "index.html"


def render(project: Path, out_mp4: str, quality: str = "looks") -> None:
    r = subprocess.run(["npx", "-y", "hyperframes", "render", "--quality", quality, "--fps", str(FPS),
                        "--output", os.path.abspath(out_mp4)], cwd=project, capture_output=True, text=True)
    if r.returncode or not os.path.exists(out_mp4) or os.path.getsize(out_mp4) == 0:
        raise RuntimeError(f"hyperframes render failed: {(r.stderr or r.stdout)[-1500:]}")


def build_and_render(beats, times, duration, out_mp4, keep_project: str | None = None, quality="looks") -> str:
    proj = Path(keep_project) if keep_project else Path(tempfile.mkdtemp(prefix="hfpanel_"))
    build(beats, times, duration, proj)
    render(proj, out_mp4, quality)
    if not keep_project:
        shutil.rmtree(proj, ignore_errors=True)
    return out_mp4


def main() -> int:
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("beats"); ap.add_argument("duration", type=float); ap.add_argument("out")
    ap.add_argument("--times", help="comma list of beat start times (default: evenly spaced)")
    ap.add_argument("--project", help="keep the HyperFrames project in this folder")
    ap.add_argument("--quality", default="looks")
    ap.add_argument("--build-only", action="store_true")
    a = ap.parse_args()
    beats = json.load(open(a.beats))
    times = [float(x) for x in a.times.split(",")] if a.times else [a.duration * k / len(beats) for k in range(len(beats))]
    if a.build_only:
        print(build(beats, times, a.duration, Path(a.project or "work/hf_panel")))
        return 0
    build_and_render(beats, times, a.duration, a.out, a.project, a.quality)
    print(a.out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
