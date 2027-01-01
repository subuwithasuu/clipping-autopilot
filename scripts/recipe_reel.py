#!/usr/bin/env python3
"""Builds a reel in the form that wins right now (state/formats/*-study.md) from a short order file: full screen, one headline on top, a small story, own music whose drop falls on the turn of the story.
Needs ffmpeg, Pillow, numpy, scipy, soundfile. No browser, no model: the same on the Mac and on GitHub.
  python scripts/recipe_reel.py campaigns/boxabl/reels/NAME.yaml [--out DIR]     -> DIR/NAME.mp4 and DIR/NAME.jpg (one picture per second, to look at)
Order file:
  headline: ["first line", "a *yellow* word 😭"]     stays on top; head_until: seconds
  shots: [{src: VIDEO_ID, in: 12.0, out: 15.5, x: 0.5, y: 0.5, zoom: 1.0, speed: 1, say: true, fx: whoosh}]     x, y = where the 9:16 window sits in the picture (0 left/top, 1 right/bottom); say = keep the voice and write captions
  voice: [{src: VIDEO_ID, in: 1.0, out: 4.2, at: 0.5}]     somebody speaks over other pictures, with captions
  bubbles: [{at: 0.2, until: 5, who: them|me, text: ...}]    a chat      notes: [{at: 1, until: 2, text: ..., y: 900, size: 90}]    big words
  clock: [[at, seconds on the clock], ...]     a stopwatch between known times      list: {title: ..., rows: [{at: 1.5, text: ...}]}    a ranking, last row first
  board: {y: 250, boxes: [{n: 5, name: "app $0.48", steps: [[0.4, "$4"], [2.9, "$42"]]}, ...]}     a row of boxes whose numbers jump, the last step of each rings the till; before the first step only its place n and "?"
  box: true     black text on white boxes in TikTok Sans      plain: true     no colour filter, no sharpening, no slow zoom (brands that forbid them)
  tall: 1400     height of the picture when a whole house must be seen: black above (headline) and below; pic_y = its top edge
  music: {genre: phonk, seed: 3, turn: 4.2, gain: 0.8}     turn = second of the drop"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import tempfile
import threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import yaml
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
SCORE = ROOT / "pipeline" / "score"
W, H, FPS, SR = 1080, 1920, 30, 48000
FONT, YELLOW, WHITE, BLACK = str(ROOT / "assets" / "fonts" / "Montserrat-ExtraBold.ttf"), (255, 214, 10), (255, 255, 255), (12, 12, 12)
TIKTOK = str(ROOT / "assets" / "fonts" / "TikTokSans.ttf")      # SIL Open Font License 1.1, github.com/tiktok/TikTokSans
EMOJI = re.compile(r"([\U0001F000-\U0001FAFF☀-➿⌚-⏿]️?)")
SPELL = {"boxable": "BOXABL", "boxables": "BOXABLs", "boxabl": "BOXABL", "scissor": "Scizor"}


def sh(*a, **k) -> subprocess.CompletedProcess:
    r = subprocess.run([str(x) for x in a], capture_output=True, **k)
    if r.returncode:
        raise SystemExit(f"{a[0]} failed: {r.stderr.decode(errors='replace')[-600:]}")
    return r


ONE = threading.Lock()


def source(campaign: str, src: str) -> Path:
    """The film on this computer, from the brand's own link, or from the GitHub release `sources` (scripts/fetch_sources.py puts it there)."""
    with ONE:                                                               # several shots are cut at once: one of them fetches the film, the others wait
        for f in (ROOT / src, ROOT / "campaigns" / campaign / "source" / f"{src}.mp4", ROOT / "work" / "sources" / f"{campaign}__{src}.mp4"):
            if f.is_file():
                return f
        f.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=f.parent) as t:                # a download that breaks off never looks like a film
            import sources
            if link := sources.brand_films(campaign).get(src):
                if bad := sources.download(link, Path(t) / f.name):
                    raise SystemExit(f"{campaign} {src}: {bad}")
            else:
                sh("gh", "release", "download", "sources", "--pattern", f.name, "--dir", t)
            (Path(t) / f.name).replace(f)
        return f


def lengths(shots: list[dict]) -> list[tuple[float, float]]:
    """(start, end) of every shot in the reel, on whole frames."""
    out, n = [], 0
    for s in shots:
        k = max(1, round((s["out"] - s["in"]) / s.get("speed", 1) * FPS))
        out.append((n / FPS, (n + k) / FPS)); n += k
    return out


def spoken(shots: list[dict], words: dict[str, list], voice=()) -> list[dict]:
    """Captions of the shots with a voice: one to three words at a time, on the reel's clock."""
    out = []
    over = [(v | {"say": True}, (v["at"], v["at"] + v["out"] - v["in"])) for v in voice]
    for s, (a, b) in sorted([*zip(shots, lengths(shots)), *over], key=lambda p: p[1][0]):
        if not s.get("say") or s.get("mute_words"):
            continue
        v, line = s.get("speed", 1), []
        inside = [w for w in words.get(s["src"], []) if s["in"] - .08 <= w[1] < s["out"] - .1 and w[2] <= s["out"] + .25]
        for i, (w, x, y) in enumerate(inside):
            end = w.strip()[-1:] in ".?!"
            w = re.sub(r"\s+", "", w).strip(",").rstrip(".")
            line.append((SPELL.get(w.lower().strip("?!"), w) if w.lower().strip("?!") in SPELL else w, a + (x - s["in"]) / v, a + (y - s["in"]) / v))
            nxt = inside[i + 1] if i + 1 < len(inside) else None
            if len(line) == 3 or sum(len(q[0]) for q in line) > 13 or not nxt or nxt[1] - y > .35 or end:
                out.append({"at": max(a, line[0][1]), "until": min(b, line[-1][2] + .12), "text": " ".join(q[0] for q in line)}); line = []
    for p, q in zip(out, out[1:]):
        p["until"] = q["at"] if 0 <= q["at"] - p["until"] < .3 or p["until"] > q["at"] else p["until"]
    return out


RUDE = re.compile(r"\b(motherf|fuck|shit|bitch|cunt|nigg|faggot|asshole|pussy|whore|slut)", re.I)


def rude(o: dict, words: dict[str, list]) -> list[str]:
    """Swear words that would be heard, with or without captions. Cut them out, or show the shot without its sound."""
    return [f"{w} at {a:.1f} s of {s['src']}" for s in [*o["shots"], *o.get("voice", [])] if s.get("say") or "at" in s for w, a, b in words.get(s["src"], []) if RUDE.search(w) and b > s["in"] + .05 and a < s["out"] - .05]


def joined(ws: list) -> list:
    """The speech model writes "$50" and ",000" as two words."""
    out = []
    for w, a, b in ws:
        if out and re.match(r"[,.]\d", w):
            out[-1] = (out[-1][0] + w, out[-1][1], b)
        else:
            out.append((w, a, b))
    return out


def pcm(film: Path, rate: int, *cut, ac: int = 1, af: str = "anull"):
    """The sound of a film on the film's own clock: a hole in it becomes silence. Left out, every word behind it would sit too early."""
    import numpy as np
    return np.frombuffer(sh("ffmpeg", "-nostdin", "-v", "error", *cut, "-i", film, "-vn", "-af", f"aresample=async=1:first_pts=0,{af}", "-ac", ac, "-ar", rate, "-f", "f32le", "-").stdout, np.float32)


def transcript(src: str, film: Path | None = None) -> list:
    """Every spoken word with its time: from the Mac's transcript, or state/words (made here once when the film is at hand)."""
    name = Path(src).stem if Path(src).suffix else src.replace("/", "_")         # fresh1/13 and fresh2/13 are two films
    f, kept = ROOT / "work" / f"{name}.transcript.json", ROOT / "state" / "words" / f"{name}.json"
    if kept.exists():
        return [tuple(w) for w in json.loads(kept.read_text())]
    if not f.exists() and not film:
        return []
    if f.exists():
        d = json.loads(f.read_text())
    else:
        from faster_whisper import WhisperModel
        sound = pcm(film, 16000)                                                # not the file: its own reader breaks with new versions of PyAV
        d = [{"w": w.word, "s": w.start, "e": w.end} for x in WhisperModel("small.en", compute_type="int8").transcribe(sound, word_timestamps=True, vad_filter=True)[0] for w in x.words]
    ws = d["words"] if isinstance(d, dict) and "words" in d else [w for s in d["segments"] for w in s.get("words") or []] if isinstance(d, dict) else d
    out = joined([((w.get("word") or w.get("w") or w.get("text") or "").strip(), float(w.get("start", w.get("s", 0))), float(w.get("end", w.get("e", 0)))) for w in ws])
    kept.parent.mkdir(parents=True, exist_ok=True); kept.write_text(json.dumps([[w, round(a, 2), round(b, 2)] for w, a, b in out], ensure_ascii=False))
    return out


# ---------- pictures of words
_F: dict = {}
face = FONT


def font(size: int):
    if (face, size) not in _F:
        _F[face, size] = f = ImageFont.truetype(face, size)
        if face == TIKTOK:
            f.set_variation_by_name("ExtraBold")
    return _F[face, size]


def smile(ch: str, size: int) -> Image.Image | None:
    for f, n in (("/System/Library/Fonts/Apple Color Emoji.ttc", 160), ("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf", 109)):
        if Path(f).exists():
            im = Image.new("RGBA", (n + 40, n + 40)); ImageDraw.Draw(im).text((10, 10), ch.replace("️", ""), font=ImageFont.truetype(f, n), embedded_color=True)
            box = im.getbbox()
            return im.crop(box).resize((size, round(size * (box[3] - box[1]) / (box[2] - box[0])))) if box else None
    return None


def words_img(text: str, size: int, fill=WHITE, key=YELLOW, edge: int = 0) -> Image.Image:
    """One line. *word* = the key colour, emojis in colour."""
    parts, x, on = [], 0, False
    for bit in re.split(r"(\*)", text):
        if bit == "*":
            on = not on; continue
        for t in filter(None, EMOJI.split(bit)):
            if EMOJI.fullmatch(t):
                if im := smile(t, round(size * 1.05)):
                    parts.append((im, x + size // 8, None)); x += im.width + size // 5
            else:
                parts.append((t, x, key if on else fill)); x += round(font(size).getlength(t))
    im = Image.new("RGBA", (max(1, x) + 2 * edge + 8, round(size * 1.34) + 2 * edge)); d = ImageDraw.Draw(im)
    for t, px, col in parts:
        if col is None:
            im.alpha_composite(t, (px + edge, edge + round(size * .16)))
        else:
            d.text((px + edge + 2, edge), t, font=font(size), fill=(*col, 255), stroke_width=edge, stroke_fill=(0, 0, 0, 255))
    return im


def fit(text: str, size: int, wide: int, **k) -> Image.Image:
    im = words_img(text, size, **k)
    return im if im.width <= wide else words_img(text, max(12, int(size * wide / im.width)), **k)


def pill(ims: list[Image.Image], back=(0, 0, 0, 235), pad=(38, 22), gap=-6, r=30) -> Image.Image:
    w, h = max(i.width for i in ims) + 2 * pad[0], sum(i.height for i in ims) + gap * (len(ims) - 1) + 2 * pad[1]
    im = Image.new("RGBA", (w, h)); ImageDraw.Draw(im).rounded_rectangle((0, 0, w - 1, h - 1), r, fill=back); y = pad[1]
    for i in ims:
        im.alpha_composite(i, ((w - i.width) // 2, y)); y += i.height + gap
    return im


def bubble(text: str, me: bool) -> Image.Image:
    lines, line = [], ""
    for w in text.split():
        if line and font(50).getlength(f"{line} {w}") > 640:
            lines.append(line); line = w
        else:
            line = f"{line} {w}".strip()
    ims = [words_img(x, 50, fill=WHITE if me else (17, 17, 17), key=WHITE if me else (17, 17, 17)) for x in [*lines, line]]
    w, h = max(i.width for i in ims) + 68, sum(i.height for i in ims) - 8 * (len(ims) - 1) + 44
    im = Image.new("RGBA", (w + 24, h + 14)); d = ImageDraw.Draw(im); col = (10, 132, 255, 255) if me else (236, 236, 240, 255); x = 0 if me else 24
    d.rounded_rectangle((x, 0, x + w - 1, h - 1), 44, fill=col)
    d.polygon([(w - 40, h - 26), (w + 22, h + 8), (w - 70, h - 4)] if me else [(64, h - 26), (2, h + 8), (94, h - 4)], fill=col)
    y = 20
    for i in ims:
        im.alpha_composite(i, (x + 34, y)); y += i.height - 8
    return im


def pop(im: Image.Image, age: float) -> Image.Image:
    """Lands in four frames: small, a bit too big, right."""
    z = {0: .72, 1: 1.07, 2: 1.03}.get(int(age * FPS + .01), 1)
    return im if z == 1 else im.resize((max(1, round(im.width * z)), max(1, round(im.height * z))))


def put(page: Image.Image, im: Image.Image, cx: float, cy: float) -> None:
    page.alpha_composite(im, (max(0, min(W - im.width, round(cx - im.width / 2))), max(0, min(H - im.height, round(cy - im.height / 2)))))


class Words:
    """All text of the reel. state(t) says what stands there, page(t) draws it: a new picture only when something changed."""

    def __init__(self, o: dict, caps: list[dict]):
        global face
        self.o, self.caps, self.made, face = o, caps, {}, TIKTOK if o.get("box") else FONT
        self.head = None if not o.get("headline") else self.boxed(o["headline"], 54) if o.get("box") else pill([fit(x, 66, 900) for x in o["headline"]], back=(0, 0, 0, 0 if "tall" in o else 235))
        self.top = o.get("head_y", 330)

    def boxed(self, lines: list[str], size: int, back=(*WHITE, 255)) -> Image.Image:
        return pill([fit(x, size, 960, fill=BLACK, key=BLACK) for x in lines], back=back, pad=(26, 12), gap=-8, r=14)

    def text(self, t: str, size: int, wide: int, fill=WHITE) -> Image.Image:
        return self.boxed(t.split("\n"), round(size * .62)) if self.o.get("box") else fit(t, size, wide, fill=fill, edge=9)

    def board(self, t: float) -> tuple:
        """(which step, frames since it came) of every box; -1 = still waiting."""
        out = []
        for b in (self.o.get("board") or {}).get("boxes", []):
            k = max((i for i, (at, _) in enumerate(b["steps"]) if at <= t + 1e-6), default=-1); out.append((k, min(3, int((t - b["steps"][k][0]) * FPS + .01)) if k >= 0 else 0))
        return tuple(out)

    def label(self, i: int, k: int) -> str:
        b = self.o["board"]["boxes"][i]; return b["name"] if k >= 0 or "n" not in b else ""

    def price(self, i: int, k: int, wide: int, live: bool) -> Image.Image:
        b = self.o["board"]["boxes"][i]; up = 26 if "n" in b else 0          # the place number sits on the upper edge, never on a letter
        im = Image.new("RGBA", (wide, 150 + up)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((0, 10 + up // 2, wide - 1, 149 + up), 14, fill=(*WHITE, 255 if k >= 0 else 150), outline=(46, 224, 60, 255) if live else None, width=7 if live else 0)
        for text, size, y in ((self.label(i, k), 38, 22 + up), (b["steps"][k][1] if k >= 0 else "?", 70, 56 + up if self.label(i, k) else 36 + up // 2)):
            p = fit(text, size, wide - 24, fill=BLACK, key=BLACK); im.alpha_composite(p, (max(0, (wide - p.width) // 2), y + (round(size * 1.34) - p.height) // 2))
        if "n" in b:
            x = wide // 2 - 24; d.ellipse((x, 0, x + 47, 47), fill=(*BLACK, 255), outline=(*WHITE, 255), width=3); d.text((x + 24, 24), str(b["n"]), font=font(30), fill=(*WHITE, 255), anchor="mm")
        return im

    def clock(self, t: float) -> str:
        c = self.o.get("clock")
        if not c or not c[0][0] <= t <= c[-1][0] + self.o.get("clock_hold", 1.5):
            return ""
        s = next((p[1] + (q[1] - p[1]) * (t - p[0]) / max(q[0] - p[0], .01) for p, q in zip(c, c[1:]) if p[0] <= t < q[0]), c[-1][1])
        return f"{int(s) // 60:02d}:{int(s) % 60:02d}"

    def state(self, t: float) -> tuple:
        live = lambda xs: tuple((i, min(3, int((t - x["at"]) * FPS + .01))) for i, x in enumerate(xs) if x["at"] <= t + 1e-6 and t < x.get("until", 1e9))
        rows = (self.o.get("list") or {}).get("rows", [])
        return t < self.o.get("head_until", 1e9), live(self.caps), live(self.o.get("bubbles", [])), live(self.o.get("notes", [])), live(rows), self.clock(t), self.board(t)

    def page(self, t: float) -> Image.Image:
        head, caps, bubs, notes, rows, clock, board = self.state(t)
        im = Image.new("RGBA", (W, H)); get = lambda k, f: self.made[k] if k in self.made else self.made.setdefault(k, f())
        if head and self.head:
            put(im, self.head, W / 2, self.top)
        if g := self.o.get("logo"):                                             # a brand's own logo, on the whole reel
            put(im, get("logo", lambda: (lambda p: p.resize((g["wide"], round(p.height * g["wide"] / p.width)), Image.LANCZOS))(Image.open(ROOT / g["file"]).convert("RGBA"))), g.get("x", W / 2), g["y"])
        y = self.o.get("bubbles_y", 560)
        for i, age in bubs:
            b = self.o["bubbles"][i]; p = get(("b", i), lambda: bubble(b["text"], b["who"] == "me"))
            put(im, pop(p, age / FPS), W - 70 - p.width / 2 if b["who"] == "me" else 70 + p.width / 2, y + p.height / 2); y += p.height + 20
        for i, age in notes:
            n = self.o["notes"][i]; col = tuple(n.get("color", WHITE))
            put(im, pop(get(("n", i), lambda: self.text(n["text"], n.get("size", 92), 960, col)), age / FPS), n.get("x", W / 2), n.get("y", 1240))
        for i, age in caps:
            put(im, pop(get(("c", i), lambda: self.text(self.caps[i]["text"], 84, 940)), age / FPS), W / 2, self.o.get("caps_y", 1290))
        if board:
            n, wide = len(board), (W - 60 - 12 * (len(board) - 1)) // len(board); live = max((i for i in range(n) if board[i][0] >= 0), key=lambda i: self.o["board"]["boxes"][i]["steps"][board[i][0]][0], default=-1)
            for i, (k, age) in enumerate(board):
                put(im, pop(get(("p", i, k, i == live), lambda: self.price(i, k, wide, i == live)), age / FPS), 30 + wide / 2 + i * (wide + 12), self.o["board"].get("y", 250))
        if clock:
            put(im, get(("t", clock), lambda: pill([words_img(clock, 74, fill=(255, 69, 58))], pad=(30, 8), r=24)), W / 2, self.o.get("clock_y", 505))
        if self.o.get("list"):
            n = len(self.o["list"]["rows"])
            for k in range(1, n + 1):                                       # the first row that appears is the last place
                hit = next((a for i, a in rows if n - i == k), None)
                line = get(("l", k, hit is not None), lambda: words_img(f"*{k}.* {self.o['list']['rows'][n - k]['text']}" if hit is not None else f"*{k}.*", 54, edge=7))
                p = pop(line, 1 if hit is None else hit / FPS); im.alpha_composite(p, (48, self.o.get("list_y", 560) + (k - 1) * 92))
        return im


# ---------- film and sound
def steady(s: dict, cuts: list[float]) -> dict:
    """A shot must not begin or end with a few frames of its neighbour: move it by that much. cuts = seconds after its start. A shot with a voice stays, its words are timed. So does one with sync: it belongs to a sound that runs on under several shots."""
    n = s["out"] - s["in"]; head, tail = max((x for x in cuts if x < .6), default=0), min((x for x in cuts if x > n - .5), default=n)
    by = head + .04 if head else tail - n - .04 if tail < n else 0
    return s if not by or s.get("say") or s.get("sync") else s | {"in": round(s["in"] + by, 3), "out": round(s["out"] + by, 3)}


def cuts_in(f: Path, a: float, b: float) -> list[float]:
    r = sh("ffmpeg", "-nostdin", "-hide_banner", "-ss", a, "-t", b - a, "-i", f, "-an", "-vf", "scale=160:-2,select='gt(scene,0.25)',showinfo", "-f", "null", "-")
    return [float(x) for x in re.findall(rb"pts_time:([\d.]+)", r.stderr)]


def look(o: dict) -> str:
    return "" if o.get("plain") else "unsharp=5:5:0.5,eq=contrast=1.05:saturation=1.12,"


def cut(f: Path, s: dict, frames: int, out: Path, tall: int = H, top: int = 0, grade: str = look({})) -> None:
    w, h = (int(x) for x in sh("ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", f).stdout.decode().strip().strip(",").split(",")[:2])
    ch = min(h, w * tall / W) / s.get("zoom", 1); cw = ch * W / tall; d, p = frames / FPS, s.get("push", .05 if grade else 0)
    size = lambda n: f"trunc({n}*(1+{p}*t/{d:.3f})/2)*2"
    sh("ffmpeg", "-nostdin", "-y", "-v", "error", "-ss", s["in"], "-t", s["out"] - s["in"] + .3, "-i", f, "-an", "-vf",
       f"setpts=(PTS-STARTPTS)/{s.get('speed', 1)},fps={FPS},crop={cw:.0f}:{ch:.0f}:{(w - cw) * s.get('x', .5):.0f}:{(h - ch) * s.get('y', .5):.0f},scale=w='{size(W)}':h='{size(tall)}':eval=frame:flags=bicubic:out_range=tv,crop={W}:{tall},"
       f"{grade}tpad=stop_mode=clone:stop_duration=2,pad={W}:{H}:0:{top}:black,setsar=1,format=yuv420p", "-frames:v", frames, "-c:v", "libx264", "-preset", "veryfast", "-crf", 15, out)


def sound(o: dict, shots: list[dict], when: list, total: float, d: Path) -> Path:
    import numpy as np
    import soundfile as sf
    n = int(round(total * SR)); voice, fx = np.zeros((n, 2)), np.zeros((n, 2))
    for s, (a, b) in [*zip(shots, when), *[(v | {"say": True}, (v["at"], v["at"] + v["out"] - v["in"])) for v in o.get("voice", [])]]:
        if s.get("say") or s.get("noise"):
            v = s.get("speed", 1); raw = pcm(source(o["campaign"], s["src"]), SR, "-ss", s["in"], "-t", s["out"] - s["in"], ac=2, af=f"atempo={min(2, max(.5, v))}")
            x = raw.reshape(-1, 2).astype(float)[: int((b - a) * SR)]; k = min(720, len(x) // 4)
            x[:k] *= np.linspace(0, 1, k)[:, None]; x[-k:] *= np.linspace(1, 0, k)[:, None]
            r = np.sqrt((x ** 2).mean()) + 1e-6; i = int(a * SR); x = x * (min(4, .11 / r) if s.get("say") else s["noise"]); voice[i:i + len(x)] += x[: n - i]
    sys.path.insert(0, str(SCORE))
    import fx as F
    R = np.random.default_rng(o.get("music", {}).get("seed", 1))
    marks = [(a, s["fx"], .32) for s, (a, _) in zip(shots, when) if s.get("fx")] + [(b["at"], "pop", .30) for b in o.get("bubbles", [])] + [(r["at"], "ding", .34) for r in (o.get("list") or {}).get("rows", [])] + [(x["at"], x["fx"], .34) for x in o.get("notes", []) if x.get("fx")]
    marks += [(at, "cash" if i == len(b["steps"]) - 1 else "tick", .4 if i == len(b["steps"]) - 1 else .2) for b in (o.get("board") or {}).get("boxes", []) for i, (at, _) in enumerate(b["steps"])]
    for t, kind, g in marks:
        made = F.make(kind if kind in F.KINDS else "pop", R, .5); x, lead = made if isinstance(made, tuple) else (made, 0)
        i = max(0, int((t - lead) * SR)); x = x[: n - i]; fx[i:i + len(x)] += x * g
    m, bed = o.get("music"), np.zeros((n, 2))
    if m:
        turn = m.get("turn", total / 2)
        plan = {"genre": m.get("genre", "phonk"), "seed": m.get("seed", 1), "mode": m.get("mode", "minor"), "duration": total + .1, "hits": m.get("hits", []), "gap": m.get("gap", .3),
                "sections": [{"at": 0, "role": m.get("start", "hook")}, {"at": turn, "role": "turn"}] + ([{"at": total - 3.5, "role": "payoff"}] if total - turn > 8 else [])}
        (d / "plan.json").write_text(json.dumps(plan)); sh(sys.executable, SCORE / "score.py", d / "plan.json", d / "bed.wav", cwd=SCORE)
        x = sf.read(d / "bed.wav", always_2d=True)[0][:n]; bed[: len(x)] = x * (.16 / (np.sqrt((x ** 2).mean()) + 1e-6)) * m.get("gain", .8)
        env = np.sqrt(np.convolve((voice ** 2).mean(1), np.ones(4800) / 4800, "same")); duck = 1 - m.get("duck", .62) * np.clip(env / .05, 0, 1); bed *= duck[:, None]
        k = int(.25 * SR); bed[-k:] *= np.linspace(1, 0, k)[:, None]
    mix = voice + fx + bed
    sf.write(d / "mix.wav", mix / max(1, np.abs(mix).max() / .97), SR)
    return d / "mix.wav"


def build(o: dict, out: Path) -> Path:
    with ThreadPoolExecutor(4) as ex:
        shots = o["shots"] = list(ex.map(lambda s: steady(s, cuts_in(source(o["campaign"], s["src"]), s["in"], s["out"])), o["shots"]))
    when = lengths(shots); total = when[-1][1]; words = {s["src"]: transcript(s["src"]) for s in [*shots, *o.get("voice", [])] if s.get("say") or "at" in s}
    if bad := rude(o, words):
        raise SystemExit(f"{o['id']}: a swear word would be heard: {', '.join(bad)}")
    out.mkdir(parents=True, exist_ok=True); film = out / f"{o['id']}.mp4"
    with tempfile.TemporaryDirectory() as t:
        d = Path(t)
        with ThreadPoolExecutor(4) as ex:
            wav = ex.submit(sound, o, shots, when, total, d)
            list(ex.map(lambda k: cut(source(o["campaign"], shots[k]["src"]), shots[k], round((when[k][1] - when[k][0]) * FPS), d / f"{k:03d}.mp4", o.get("tall", H), o.get("pic_y", (H - o.get("tall", H)) // 2 + (45 if "tall" in o else 0)), look(o)), range(len(shots))))
            wav = wav.result()
        (d / "all.txt").write_text("".join(f"file '{d}/{k:03d}.mp4'\n" for k in range(len(shots))))
        p = subprocess.Popen(["ffmpeg", "-nostdin", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(d / "all.txt"), "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "pipe:0", "-i", str(wav),
                              "-filter_complex", "[0:v][1:v]overlay=format=auto,format=yuv420p[v]", "-map", "[v]", "-map", "2:a", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", str(SR), "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-c:a", "aac", "-b:a", "192k",
                              "-movflags", "+faststart", "-t", f"{total:.3f}", str(film)], stdin=subprocess.PIPE, stderr=subprocess.PIPE)
        w, last, raw = Words(o, spoken(shots, words, o.get("voice", []))), None, b""
        for k in range(round(total * FPS)):
            st = w.state(k / FPS)
            if st != last:
                raw, last = w.page(k / FPS).tobytes(), st
            p.stdin.write(raw)
        p.stdin.close(); err = p.stderr.read().decode(errors="replace")
        if p.wait():
            raise SystemExit(f"ffmpeg failed: {err[-600:]}")
    sh("ffmpeg", "-nostdin", "-y", "-v", "error", "-i", film, "-vf", f"fps=16/{total:.3f},scale=135:240,tile=8x2", "-frames:v", 1, "-q:v", 6, out / f"{o['id']}.jpg")
    return film


def main() -> int:
    ap = argparse.ArgumentParser(); ap.add_argument("order", nargs="+"); ap.add_argument("--out", default=str(ROOT / "work" / "recipes"))
    a = ap.parse_args()
    for f in a.order:
        o = yaml.safe_load(Path(f).read_text()); o.setdefault("id", Path(f).stem)
        film = build(o, Path(a.out)); print(f"{o['id']}: {lengths(o['shots'])[-1][1]:.1f} s, {film.stat().st_size / 1e6:.1f} MB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
