"""Render one hook-first 9:16 clip from a moment (see docs/editing-spec.md, docs/style-guide.md).

Usage: render.py SOURCE.mp4 MOMENTS.json INDEX OUT.mp4 [--style cold_open|bold_line|open_loop]
Pass 1 (ffmpeg): cut speech runs (dead air + fillers removed), face-centred 9:16 crop, jump-cut punch-ins.
Pass 2 (Python + Pillow): hook overlay, word-by-word captions with key words, flash transition; encode.
"""
import argparse
import json
import os
import re
import subprocess
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import graphics

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H, FPS = 1080, 1920, 24000 / 1001
FONT = os.path.join(ROOT, "assets/fonts/Lato-Black.ttf")
FILLERS = {"um", "uh", "erm", "uhm", "hmm", "ah"}
GAP = 0.35            # max silence kept inside the clip
PAD_IN, PAD_OUT = 0.05, 0.10
PIECE = 3.2           # punch-in / jump-cut rhythm (seconds)
ZOOM = 1.12
BLUE = (37, 99, 235)
KEY = (96, 165, 250)


def clean(w):
    return re.sub(r"[^\w']", "", w).lower()


def probe(src):
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                          "stream=width,height", "-of", "csv=p=0", src], capture_output=True, text=True).stdout
    w, h = out.strip().split(",")[:2]
    return int(w), int(h)


def runs_from(words, lo=None, hi=None):
    """Speech runs (src_start, src_end, [word idx]) for words in [lo, hi], cutting fillers and long gaps."""
    runs, cur, last_e = [], None, None
    for i, w in enumerate(words):
        if lo is not None and w["s"] < lo - 0.05:
            continue
        if hi is not None and w["s"] > hi:
            break
        if clean(w["w"]) in FILLERS:
            cur = None          # a filler forces a cut
            continue
        if cur is None or w["s"] - last_e > GAP:
            cur = [w["s"] - PAD_IN, w["e"] + PAD_OUT, [i]]
            runs.append(cur)
        else:
            cur[1] = w["e"] + PAD_OUT
            cur[2].append(i)
        last_e = w["e"]
    for a, b in zip(runs, runs[1:]):       # no overlap after padding
        if a[1] > b[0]:
            a[1] = b[0] = (a[1] + b[0]) / 2
    return runs


def analyse(src, t0, t1, sw, sh):
    """Sample 4 fps: shot cuts and face x per shot (source pixels)."""
    w, h = 640, 360
    p = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t0:.3f}", "-t", f"{t1 - t0:.3f}", "-i", src,
                        "-vf", f"fps=4,scale={w}:{h}", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"],
                       capture_output=True)
    frames = np.frombuffer(p.stdout, np.uint8).reshape(-1, h, w, 3)
    det = cv2.FaceDetectorYN.create(os.path.join(ROOT, "assets/models/face_detection_yunet_2023mar.onnx"),
                                    "", (w, h), 0.6)
    cuts, faces, prev = [t0], [], None
    for k, f in enumerate(frames):
        t = t0 + k / 4
        g = cv2.resize(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), (64, 36)).astype(np.int16)
        if prev is not None and np.abs(g - prev).mean() > 28:
            cuts.append(t)
        prev = g
        _, fs = det.detect(f)
        if fs is not None and len(fs):
            best = max(fs, key=lambda x: x[2] * x[3])
            faces.append((t, (best[0] + best[2] / 2) * sw / w, (best[1] + best[3] / 2) * sh / h, best[3] * sh / h))
    cuts.append(t1 + 1)
    shots = []
    for a, b in zip(cuts, cuts[1:]):
        fx = [x for t, x, _, _ in faces if a <= t < b]
        fy = [y for t, _, y, _ in faces if a <= t < b]
        fh = [hh for t, _, _, hh in faces if a <= t < b]
        FACE_H[a] = float(np.median(fh)) if fh else sh * 0.25
        shots.append((a, b, float(np.median(fx)) if fx else None, float(np.median(fy)) if fy else None))
    last = (sw / 2, sh / 3)
    out = []
    for a, b, x, y in shots:            # fill shots without a face from the previous one
        if x is None:
            x, y = last
        last = (x, y)
        out.append((a, b, x, y))
    return out


FACE_H = {}                     # shot start -> face height in source px
LOGO = (0.0, 0.0, 0.20, 0.17)  # source show's logo corner (fraction of frame); kept out of every crop


def crop_for(shots, t, sw, sh, zoom):
    x, y = next(((x, y) for a, b, x, y in shots if a <= t < b), (sw / 2, sh / 3))
    lx1, ly1 = LOGO[2] * sw, LOGO[3] * sh
    z = zoom
    while True:
        ch = sh / z
        cw = ch * W / H
        cx = min(max(x - cw / 2, 0), sw - cw)
        cy = min(max(y - ch * 0.38, 0), sh - ch)    # face a bit above centre
        if cx >= lx1 or cy >= ly1 or z >= 1.6:      # crop clear of the logo corner
            break
        z += 0.05
    return int(cw) // 2 * 2, int(ch) // 2 * 2, int(cx), int(cy)


def split_at(pieces, shots):
    """Split pieces at shot cuts, then into ~PIECE-second chunks with alternating punch-in."""
    cut_times = [a for a, *_ in shots[1:]]
    out = []
    for s, e, tag in pieces:
        bounds = [s] + [c for c in cut_times if s + 0.3 < c < e - 0.3] + [e]
        for a, b in zip(bounds, bounds[1:]):
            n = max(1, round((b - a) / PIECE))
            step = (b - a) / n
            for k in range(n):
                out.append([a + k * step, a + (k + 1) * step, tag])
    for k, p in enumerate(out):
        p.append(1.0 if k % 2 == 0 else ZOOM)
    return out


def wrap(draw, text, font, maxw):
    lines, cur = [], ""
    for word in text.split():
        t = (cur + " " + word).strip()
        if draw.textlength(t, font=font) <= maxw:
            cur = t
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src"); ap.add_argument("moments"); ap.add_argument("index", type=int); ap.add_argument("out")
    ap.add_argument("--style")
    ap.add_argument("--look", default="clean_blue", help="caption/hook skin, see hf_clip.LOOKS")
    ap.add_argument("--layout", choices=["full", "split"], default="full")
    ap.add_argument("--beats", help="beats.json from plan_beats.py (split layout)")
    ap.add_argument("--engine", choices=["hf", "pil"], default="hf",
                    help="hf = full-frame HyperFrames engine with a planned format (hf_clip.py + plan_edit.py); "
                         "pil = old Python overlay renderer (full / split layouts)")
    ap.add_argument("--plan", help="edit plan JSON from plan_edit.py (default: plan it now)")
    ap.add_argument("--rules", help="campaign rules.yaml (format limits)")
    ap.add_argument("--keep-project", help="keep the HyperFrames project folder here (debugging)")
    ap.add_argument("--panel", choices=["hf", "pil"], default="hf",
                    help="split-layout panel: hf = HyperFrames (hf_panel.py, default), pil = old graphics.py")
    a = ap.parse_args()
    m = json.load(open(a.moments))[a.index]
    style = a.style or m["hook_style"]
    words = m["words"]
    sw, sh = probe(a.src)

    # 1. edit decision list in source time
    main_lo = m["hook_start"] if style == "bold_line" else None
    pieces = [(r[0], r[1], "main") for r in runs_from(words, lo=main_lo)]
    if not pieces and main_lo is not None:             # bold_line start fell after every word: use the whole clip
        pieces = [(r[0], r[1], "main") for r in runs_from(words, lo=None)]
    prefix = []
    if style == "cold_open":
        prefix = [(r[0], r[1], "cold") for r in runs_from(words, lo=m["hook_start"], hi=m["hook_end"])]
        if sum(b - a for a, b, _ in prefix) > 4.5:      # keep the cold open to ~4s
            keep, tot = [], 0
            for p in prefix:
                if tot > 3.0:
                    break
                keep.append(p); tot += p[1] - p[0]
            prefix = keep
    t0 = min(p[0] for p in prefix + pieces) - 0.5
    t1 = max(p[1] for p in prefix + pieces) + 0.5
    shots = analyse(a.src, t0, t1, sw, sh)
    edl = split_at(prefix, shots) + split_at(pieces, shots)

    # 2. pass 1: cut + crop + concat
    base = os.path.splitext(a.out)[0]
    inter = base + ".pass1.mp4"
    fc, n = [], len(edl)
    for k, (s, e, tag, z) in enumerate(edl):
        cw, ch, cx, cy = crop_for(shots, (s + e) / 2, sw, sh, z)
        rs, re_ = s - t0, e - t0
        fc.append(f"[0:v]trim={rs:.3f}:{re_:.3f},setpts=PTS-STARTPTS,crop={cw}:{ch}:{cx}:{cy},"
                  f"scale={W}:{H}:flags=lanczos,unsharp=5:5:0.5,setsar=1,fps={FPS:.5f}[v{k}]")
        d = e - s
        fc.append(f"[0:a]atrim={rs:.3f}:{re_:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.012,"
                  f"afade=t=out:st={max(d - 0.015, 0):.3f}:d=0.015[a{k}]")
    fc.append("".join(f"[v{k}][a{k}]" for k in range(n)) + f"concat=n={n}:v=1:a=1[v][a]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t0:.3f}", "-t", f"{t1 - t0:.3f}", "-i", a.src,
                    "-filter_complex", ";".join(fc), "-map", "[v]", "-map", "[a]",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "14", "-c:a", "pcm_s16le",
                    inter.replace(".mp4", ".mov")], check=True)
    inter = inter.replace(".mp4", ".mov")

    # 3. map words to output time
    timeline, out_t = [], 0.0
    cold_end = 0.0
    for s, e, tag, z in edl:
        for i, w in enumerate(words):
            if s <= w["s"] < e and clean(w["w"]) not in FILLERS:
                timeline.append({"i": i, "w": w["w"], "s": out_t + (w["s"] - s), "e": out_t + min(w["e"], e) - s,
                                 "key": i in m["key_words"], "tag": tag})
        out_t += e - s
        if tag == "cold":
            cold_end = out_t
    dur = out_t
    chunks, cur = [], []
    for tw in timeline:
        cur.append(tw)
        txt = " ".join(x["w"] for x in cur)
        if len(cur) >= 3 or len(txt) >= 14 or re.search(r"[.,?!]$", tw["w"]):
            chunks.append(cur); cur = []
    if cur:
        chunks.append(cur)
    for k, c in enumerate(chunks):
        c_end = chunks[k + 1][0]["s"] if k + 1 < len(chunks) else c[-1]["e"] + 0.3
        for x in c:
            x["chunk_end"] = min(c_end, c[-1]["e"] + 0.6)

    # 4a. full-frame HyperFrames engine (default): plan the format, render everything in one composition
    if a.engine == "hf":
        import hf_clip
        import plan_edit
        import yaml
        rules = yaml.safe_load(open(a.rules)) if a.rules else {}
        if a.plan:
            ed = json.load(open(a.plan))
        else:
            print("planning the edit...", file=sys.stderr)
            ed = plan_edit.plan(m, timeline, dur, rules)
            json.dump(ed, open(base + ".plan.json", "w"), indent=1)
        try:      # campaign clips: full-frame cutaways (graphic_full) get a Blender 3D object + scene; face/pip/split graphics stay as planned
            import obj3d
            n3, t3 = obj3d.bind([x for x in ed["segments"] if x.get("layout") == "graphic_full"])
            print(f"3D objects on {n3}/{t3} graphic_full cutaways", file=sys.stderr)
        except Exception as e:  # noqa: BLE001
            print("obj3d skipped:", str(e)[:100], file=sys.stderr)
        print(f"format {ed['format_id']}; rendering with HyperFrames...", file=sys.stderr)
        info = hf_clip.render_clip(inter, timeline, chunks, dur, ed["segments"], a.out, cold_end, a.keep_project,
                                   hook_text=m["hook_text"], look=a.look)
        os.remove(inter)
        report = {"engine": "hf", "format_id": ed["format_id"], "style": style, "duration": round(dur, 2),
                  "pieces": len(edl), "hook_text": m["hook_text"], **info,
                  "payoff_in_clip": any(s - 0.5 <= m["payoff_at"] <= e + 0.5 for s, e, tag, z in edl if tag == "main"),
                  "cold_open_s": round(cold_end, 2), "captions_words": len(timeline),
                  "beats": [(x.get("beat") or {}).get("type") for x in ed["segments"] if x.get("beat")]}
        json.dump(report, open(base + ".report.json", "w"), indent=1)
        print(json.dumps(report))
        return

    # 4. pass 2: overlays (old PIL engine)
    split = a.layout == "split"
    PANEL_H, BAND_Y = 864, 330
    beats, beat_times = [], [0.0]
    if split:
        beats = json.load(open(a.beats))
        beat_times = []
        for k, b in enumerate(beats):
            hits = [x["s"] for x in timeline if x["i"] >= b["start_word"] and x["tag"] == "main"]
            beat_times.append(0.0 if k == 0 or not hits else min(hits))
        for k in range(1, len(beat_times)):       # keep order, at least 1.2 s per beat
            beat_times[k] = max(beat_times[k], beat_times[k - 1] + 1.2)
        while len(beat_times) > 1 and beat_times[-1] > dur - 0.6:   # drop beats that would start at the very end
            beat_times.pop(); beats.pop()
    panel_dec = None
    if split and a.panel == "hf":
        import hf_panel
        panel_mp4 = base + ".panel.mp4"
        print("rendering HyperFrames panel...", file=sys.stderr)
        hf_panel.build_and_render(beats, beat_times, dur + 0.1, panel_mp4)
        panel_dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", panel_mp4, "-vf", f"fps={FPS:.5f}",
                                      "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE,
                                     stderr=subprocess.DEVNULL)
        panel_size = W * 864 * 3
        last_panel = None
    fcap = ImageFont.truetype(FONT, 64 if split else 74)
    fhook = ImageFont.truetype(FONT, 68)
    # hook position: top safe area unless that covers the face, then just below the face
    probe_d = ImageDraw.Draw(Image.new("RGB", (W, H)))
    n_lines = len(wrap(probe_d, m["hook_text"].upper(), fhook, 900))
    hook_h = n_lines * 100
    face_top, face_bot, out_t2 = H, 0, 0.0
    for s, e, tag, z in edl:
        if out_t2 > 2.6:
            break
        cw_, ch_, cx_, cy_ = crop_for(shots, (s + e) / 2, sw, sh, z)
        sx, sy = next(((x, y) for a_, b_, x, y in shots if a_ <= (s + e) / 2 < b_), (sw / 2, sh / 3))
        fh = next((FACE_H.get(a_, sh * 0.25) for a_, b_, x, y in shots if a_ <= (s + e) / 2 < b_), sh * 0.25)
        face_top = min(face_top, (sy - fh * 0.75 - cy_) * H / ch_)
        face_bot = max(face_bot, (sy + fh * 0.65 - cy_) * H / ch_)
        out_t2 += e - s
    cap_top = H * 0.68 - 30
    if 240 + hook_h < face_top - 10:
        hook_y = 240
    elif face_bot + 30 + hook_h < cap_top:
        hook_y = int(face_bot + 30)
    else:
        hook_y = int(cap_top - hook_h - 10)
    hook_lines = None
    hook_until = 2.2 if style != "open_loop" else 2.6
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", inter, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                           stdout=subprocess.PIPE)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                            "-r", f"{FPS:.5f}", "-i", "-", "-i", inter, "-map", "0:v", "-map", "1:a",
                            "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p",
                            "-profile:v", "high", "-movflags", "+faststart",
                            "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                            a.out], stdin=subprocess.PIPE)
    fsize = W * H * 3
    f = 0
    while True:
        buf = dec.stdout.read(fsize)
        if len(buf) < fsize:
            break
        t = f / FPS
        img = Image.frombuffer("RGB", (W, H), buf)
        img = img.copy()
        cap_y = int(H * 0.68)
        if split:
            # top: animated graphic panel; bottom: speaker band (face sits ~40% into the band)
            if panel_dec:
                pbuf = panel_dec.stdout.read(panel_size)
                if len(pbuf) == panel_size:
                    last_panel = Image.frombuffer("RGB", (W, PANEL_H), pbuf).copy()
                panel = last_panel
            else:
                bi = max(k for k, bt in enumerate(beat_times) if bt <= t + 1e-6)
                panel = graphics.draw_panel(beats[bi], t - beat_times[bi], t, (W, PANEL_H),
                                            since_cut=(t - beat_times[bi]) if bi else None)
            canvas = Image.new("RGB", (W, H))
            canvas.paste(panel, (0, 0))
            canvas.paste(img.crop((0, BAND_Y, W, BAND_Y + H - PANEL_H)), (0, PANEL_H))
            img = canvas
            ImageDraw.Draw(img).line([(0, PANEL_H), (W, PANEL_H)], fill=(96, 165, 250), width=3)
            cap_y = PANEL_H + 40
        d = ImageDraw.Draw(img, "RGBA")
        # hook overlay (top safe area, from frame 0 so it reads with sound off)
        if t < hook_until and not split:
            if hook_lines is None:
                hook_lines = wrap(d, m["hook_text"].upper(), fhook, 900)
            y = hook_y
            for ln in hook_lines:
                tw = d.textlength(ln, font=fhook)
                d.rounded_rectangle([(W - tw) / 2 - 24, y - 10, (W + tw) / 2 + 24, y + 84], 16, fill=(255, 255, 255, 250))
                d.text(((W - tw) / 2, y), ln, font=fhook, fill=(10, 10, 10))
                y += 100
        # captions
        live = [x for x in timeline if x["s"] <= t < x["chunk_end"]]
        if live:
            cur_word = live[-1]
            chunk = next(c for c in chunks if cur_word in c)
            items = [(x, x["w"].upper()) for x in chunk]
            space = d.textlength(" ", font=fcap)
            total = sum(d.textlength(s, font=fcap) for _, s in items) + space * (len(items) - 1)
            x0, y0 = (W - total) / 2, cap_y
            for x, s in items:
                tw = d.textlength(s, font=fcap)
                if x is cur_word:
                    d.rounded_rectangle([x0 - 14, y0 - 8, x0 + tw + 14, y0 + 86], 14, fill=BLUE + (255,))
                    col = (255, 255, 255)
                else:
                    col = KEY if x["key"] else (255, 255, 255)
                d.text((x0, y0), s, font=fcap, fill=col, stroke_width=0 if x is cur_word else 6,
                       stroke_fill=(0, 0, 0))
                x0 += tw + space
        # white flash at the cold-open jump
        if style == "cold_open" and cold_end and abs(t - cold_end) < 0.12:
            alpha = int(255 * (1 - abs(t - cold_end) / 0.12) * 0.85)
            img = Image.blend(img, Image.new("RGB", (W, H), (255, 255, 255)), alpha / 255)
        enc.stdin.write(img.tobytes())
        f += 1
    enc.stdin.close(); enc.wait(); dec.wait()
    if panel_dec:
        panel_dec.stdout.close(); panel_dec.wait()
        os.remove(base + ".panel.mp4")
    os.remove(inter)

    report = {"style": style, "duration": round(dur, 2), "pieces": len(edl), "hook_text": m["hook_text"],
              "payoff_in_clip": any(s - 0.5 <= m["payoff_at"] <= e + 0.5 for s, e, tag, z in edl if tag == "main"),
              "cold_open_s": round(cold_end, 2), "captions_words": len(timeline)}
    json.dump(report, open(base + ".report.json", "w"), indent=1)
    print(json.dumps(report))


if __name__ == "__main__":
    main()
