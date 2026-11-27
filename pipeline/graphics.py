"""Animated top-panel graphics for split-screen clips (docs/motion-graphics-guide.md).

Pure functions of time: draw_panel(beat, t_local, t_global, size) -> RGB PIL image.
Look: dark navy panel, one accent blue, glass cards with bright edges, italic-serif accent words, springs with
overshoot, odometer count-ups, bars with a moving shine, a scrolling ticker strip.
"""
import math
import os

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F_SANS = os.path.join(ROOT, "assets/fonts/Lato-Black.ttf")
F_DISPLAY = os.path.join(ROOT, "assets/fonts/Anton-Regular.ttf")
F_SERIF = "/System/Library/Fonts/Supplemental/Georgia Italic.ttf"
BG_TOP, BG_BOT = (9, 13, 28), (14, 22, 48)
ACCENT, ACCENT2 = (96, 165, 250), (37, 99, 235)
WHITE, MUTED = (245, 247, 252), (148, 163, 184)
_fonts = {}


def font(path, size):
    k = (path, size)
    if k not in _fonts:
        _fonts[k] = ImageFont.truetype(path, size)
    return _fonts[k]


# ---------- easing ----------
def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def spring(t, f=2.2, z=0.45):
    """Damped spring 0->1 with overshoot (closed form)."""
    if t <= 0:
        return 0.0
    w = 2 * math.pi * f
    wd = w * math.sqrt(1 - z * z)
    return 1 - math.exp(-z * w * t) * (math.cos(wd * t) + (z * w / wd) * math.sin(wd * t))


def expo_out(t):
    t = clamp(t)
    return 1 if t >= 1 else 1 - 2 ** (-10 * t)


# ---------- background ----------
_bg_cache = {}


def background(size, t):
    W, H = size
    if size not in _bg_cache:
        bg = Image.new("RGB", size)
        d = ImageDraw.Draw(bg)
        for y in range(H):
            k = y / H
            d.line([(0, y), (W, y)], fill=tuple(int(BG_TOP[i] + (BG_BOT[i] - BG_TOP[i]) * k) for i in range(3)))
        for x in range(0, W, 54):            # faint grid
            d.line([(x, 0), (x, H)], fill=(20, 30, 60))
        for y in range(0, H, 54):
            d.line([(0, y), (W, y)], fill=(20, 30, 60))
        _bg_cache[size] = bg
    img = _bg_cache[size].copy()
    # breathing glow
    glow = Image.new("L", size, 0)
    gd = ImageDraw.Draw(glow)
    r = int(W * (0.42 + 0.03 * math.sin(t * 1.3)))
    cx, cy = W // 2, int(H * 0.45)
    gd.ellipse([cx - r, cy - r * 0.7, cx + r, cy + r * 0.7], fill=70)
    glow = glow.filter(ImageFilter.GaussianBlur(120))
    img = Image.composite(Image.new("RGB", size, ACCENT2), img, glow)
    return img


def ticker(img, t, text="SCALE MINDSET DAILY  •  BUSINESS  •  MINDSET  •  GROWTH  •  "):
    W, H = img.size
    d = ImageDraw.Draw(img, "RGBA")
    y = H - 46
    d.rectangle([0, y, W, H], fill=(6, 9, 20, 230))
    d.line([(0, y), (W, y)], fill=ACCENT + (120,), width=2)
    f = font(F_SANS, 22)
    tw = d.textlength(text, font=f)
    x = -((t * 70) % tw)
    while x < W:
        d.text((x, y + 11), text, font=f, fill=MUTED)
        x += tw


# ---------- text helpers ----------
def rich_text(d, xy_center, text, accent_word, size, t, stagger=0.06, maxw=940, rise=40):
    """Words rise out of transparency with stagger; the accent word is italic serif in the accent colour."""
    fs, fa = font(F_SANS, size), font(F_SERIF, int(size * 1.08))
    words = text.split()
    acc = (accent_word or "").lower().strip(".,!?")
    lines, cur, curw = [], [], 0
    sp = d.textlength(" ", font=fs)
    for w in words:
        f = fa if w.lower().strip(".,!?") == acc else fs
        ww = d.textlength(w, font=f)
        if cur and curw + sp + ww > maxw:
            lines.append((cur, curw)); cur, curw = [], 0
        cur.append((w, f, ww)); curw += (sp if curw else 0) + ww
    if cur:
        lines.append((cur, curw))
    lh = int(size * 1.22)
    y = xy_center[1] - lh * len(lines) / 2
    i = 0
    for ln, lw in lines:
        x = xy_center[0] - lw / 2
        for w, f, ww in ln:
            k = clamp((t - i * stagger) / 0.45)
            e = expo_out(k)
            col = ACCENT if f is fa else WHITE
            a = int(255 * e)
            d.text((x, y + (1 - e) * rise), w, font=f, fill=col + (a,))
            x += ww + sp
            i += 1
        y += lh
    return y


def kicker(d, x, y, text, t):
    if not text:
        return
    f = font(F_SANS, 26)
    e = expo_out(t / 0.5)
    txt = "// " + text.lower()
    d.text((x, y - (1 - e) * 12), txt, font=f, fill=MUTED + (int(220 * e),))


def glass_card(d, box, t_pop, radius=26):
    """Frosted card with a bright edge; pops in with a spring from 0.6 scale."""
    s = 0.6 + 0.4 * spring(t_pop)
    x0, y0, x1, y1 = box
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    w, h = (x1 - x0) * s / 2, (y1 - y0) * s / 2
    a = clamp(t_pop / 0.2)
    b = [cx - w, cy - h, cx + w, cy + h]
    d.rounded_rectangle(b, radius, fill=(255, 255, 255, int(22 * a)), outline=(170, 200, 255, int(140 * a)), width=2)
    d.line([(b[0] + radius, b[1] + 1), (b[2] - radius, b[1] + 1)], fill=(255, 255, 255, int(90 * a)), width=2)
    return b, s, a


def fmt_num(v, prefix, suffix):
    if abs(v) >= 1000 and float(v).is_integer():
        s = f"{int(v):,}"
    elif float(v).is_integer():
        s = str(int(v))
    else:
        s = f"{v:.1f}"
    return f"{prefix or ''}{s}{suffix or ''}"


# ---------- beat renderers ----------
def b_keyword(img, d, beat, t):
    W, H = img.size
    kicker(d, 70, 120, beat.get("kicker") or "", t)
    text = beat["text"]
    # letter-slam feel: whole block scales 1.4 -> 1 with spring, then sheen
    s = 1 + 0.4 * (1 - spring(t, f=2.4, z=0.5))
    size = 92 if len(text) < 22 else 76 if len(text) < 40 else 62
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    rich_text(ld, (W / 2, H * 0.46), text, beat.get("accent_word"), size, t, stagger=0.05)
    if s != 1:
        layer = layer.resize((int(W * s), int(H * s)))
        layer = layer.crop(((layer.width - W) // 2, (layer.height - H) // 2,
                            (layer.width - W) // 2 + W, (layer.height - H) // 2 + H))
    # sheen sweep after landing
    if 0.6 < t < 1.4:
        sh = Image.new("L", img.size, 0)
        sd = ImageDraw.Draw(sh)
        x = (t - 0.6) / 0.8 * (W + 400) - 200
        sd.polygon([(x, 0), (x + 90, 0), (x - 110, H), (x - 200, H)], fill=110)
        sh = sh.filter(ImageFilter.GaussianBlur(18))
        alpha = layer.split()[3]
        from PIL import ImageChops
        m = ImageChops.multiply(alpha, sh)
        layer = Image.composite(Image.new("RGBA", img.size, (255, 255, 255, 255)), layer, m)
    img.paste(layer, (0, 0), layer)


def b_stat(img, d, beat, t):
    W, H = img.size
    kicker(d, 70, 120, beat.get("kicker") or beat.get("text", ""), t)
    v = float(beat.get("value") or 0)
    k = expo_out(t / 1.1)
    plain = len((beat.get("prefix") or "").strip()) <= 1      # "$" or "" -> count up; "$3M-$" -> slam
    cur = v * k if plain else v
    if float(v).is_integer():
        cur = round(cur)
    txt = fmt_num(cur, beat.get("prefix"), beat.get("suffix"))
    # ring
    cx, cy, r = W / 2, H * 0.47, 250
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(40, 60, 110, 255), width=16)
    d.arc([cx - r, cy - r, cx + r, cy + r], -90, -90 + 360 * k, fill=ACCENT + (255,), width=16)
    s = 0.7 + 0.3 * spring(t, f=2.0, z=0.45)
    f = font(F_DISPLAY, int(150 * s))
    tw = d.textlength(txt, font=f)
    d.text((cx - tw / 2, cy - 105 * s), txt, font=f, fill=WHITE)
    fl = font(F_SANS, 34)
    lab = beat.get("text", "")
    lw = d.textlength(lab, font=fl)
    e = expo_out((t - 0.5) / 0.5)
    d.text((cx - lw / 2, cy + 70 + (1 - e) * 20), lab, font=fl, fill=ACCENT + (int(255 * e),))


def b_compare(img, d, beat, t):
    W, H = img.size
    items = (beat.get("items") or [])[:3]
    rich_text(d, (W / 2, 150), beat.get("text", ""), beat.get("accent_word"), 50, t)
    if not items:
        return
    vmax = max((abs(float(i.get("value") or 0)) for i in items), default=1) or 1
    top, gap, bh = 260, 40, 110
    for n, it in enumerate(items):
        tp = t - 0.25 - n * 0.18
        y = top + n * (bh + gap)
        frac = abs(float(it.get("value") or 0)) / vmax
        grow = clamp(spring(tp, f=1.6, z=0.6), 0, 1.08) * frac
        x0, x1 = 70, 70 + (W - 140) * max(grow, 0.02)
        a = int(255 * clamp(tp / 0.2))
        d.rounded_rectangle([70, y, W - 70, y + bh], 20, fill=(255, 255, 255, int(16 * a / 255)))
        d.rounded_rectangle([x0, y, x1, y + bh], 20, fill=(ACCENT2 if n else ACCENT) + (a,))
        # moving shine on the bar
        sx = x0 + ((t * 420 + n * 200) % max(1, (x1 - x0 + 200))) - 100
        if x0 < sx < x1:
            d.rectangle([sx, y + 6, min(sx + 40, x1), y + bh - 6], fill=(255, 255, 255, int(40 * a / 255)))
        d.text((100, y + 34), it.get("label", ""), font=font(F_SANS, 36), fill=WHITE + (a,))
        val = float(it.get("value") or 0)
        if val:
            shown = val * expo_out(tp / 0.9)
            txt = fmt_num(round(shown) if float(val).is_integer() else shown, beat.get("prefix") or "", beat.get("suffix") or "")
            fv = font(F_DISPLAY, 54)
            tw = d.textlength(txt, font=fv)
            d.text((W - 96 - tw, y + 22), txt, font=fv, fill=WHITE + (a,))


def b_flow(img, d, beat, t):
    W, H = img.size
    rich_text(d, (W / 2, 150), beat.get("text", ""), beat.get("accent_word"), 50, t)
    steps = (beat.get("items") or [])[:4]
    n = len(steps)
    if not n:
        return
    top, bottom = 250, H - 90
    step_h = (bottom - top) / n
    for i, st in enumerate(steps):
        tp = t - 0.3 - i * 0.35
        y0 = top + i * step_h
        box = (160, y0 + 8, W - 160, y0 + step_h - 34)
        b, s, a = glass_card(d, box, tp)
        if a > 0:
            f = font(F_SANS, 40)
            lab = st.get("label", "")
            tw = d.textlength(lab, font=f)
            d.text(((b[0] + b[2]) / 2 - tw / 2, (b[1] + b[3]) / 2 - 24), lab, font=f, fill=WHITE + (int(255 * a),))
            num = font(F_SANS, 26)
            d.ellipse([b[0] + 18, b[1] + 18, b[0] + 58, b[1] + 58], fill=ACCENT2 + (int(255 * a),))
            d.text((b[0] + 31, b[1] + 22), str(i + 1), font=num, fill=WHITE + (int(255 * a),))
        if i < n - 1:           # arrow draws down to the next step
            k = clamp((t - 0.55 - i * 0.35) / 0.25)
            ax = W / 2
            ya, yb = y0 + step_h - 30, y0 + step_h + 8
            d.line([(ax, ya), (ax, ya + (yb - ya) * k)], fill=ACCENT + (255,), width=6)
            if k >= 1:
                d.polygon([(ax - 14, yb - 8), (ax + 14, yb - 8), (ax, yb + 8)], fill=ACCENT + (255,))


def b_checklist(img, d, beat, t):
    W, H = img.size
    rich_text(d, (W / 2, 150), beat.get("text", ""), beat.get("accent_word"), 50, t)
    items = (beat.get("items") or [])[:4]
    top = 250
    for i, it in enumerate(items):
        tp = t - 0.3 - i * 0.3
        y = top + i * 130
        b, s, a = glass_card(d, (90, y, W - 90, y + 105), tp, radius=22)
        if a <= 0:
            continue
        cx, cy = b[0] + 55, (b[1] + b[3]) / 2
        d.ellipse([cx - 24, cy - 24, cx + 24, cy + 24], outline=ACCENT + (int(255 * a),), width=4)
        k = clamp((tp - 0.25) / 0.25)            # check mark draws on
        if k > 0:
            p1, p2, p3 = (cx - 11, cy + 1), (cx - 3, cy + 10), (cx + 13, cy - 10)
            if k < 0.5:
                q = k / 0.5
                d.line([p1, (p1[0] + (p2[0] - p1[0]) * q, p1[1] + (p2[1] - p1[1]) * q)], fill=ACCENT, width=6)
            else:
                q = (k - 0.5) / 0.5
                d.line([p1, p2, (p2[0] + (p3[0] - p2[0]) * q, p2[1] + (p3[1] - p2[1]) * q)], fill=ACCENT, width=6)
        d.text((cx + 50, cy - 24), it.get("label", ""), font=font(F_SANS, 40), fill=WHITE + (int(255 * a),))


def b_quote(img, d, beat, t):
    W, H = img.size
    f = font(F_SERIF, 180)
    e = expo_out(t / 0.4)
    d.text((70, 60), "“", font=f, fill=ACCENT + (int(200 * e),))
    rich_text(d, (W / 2, H * 0.5), beat.get("text", ""), beat.get("accent_word"), 62, t, stagger=0.07, maxw=900)


RENDER = {"keyword": b_keyword, "stat": b_stat, "compare": b_compare, "flow": b_flow,
          "checklist": b_checklist, "quote": b_quote}


def draw_panel(beat, t_local, t_global, size=(1080, 864), since_cut=None):
    img = background(size, t_global)
    d = ImageDraw.Draw(img, "RGBA")
    RENDER.get(beat.get("type"), b_keyword)(img, d, beat, t_local)
    ticker(img, t_global)
    # light-streak transition into a new beat (~0.2 s)
    if since_cut is not None and since_cut < 0.22:
        k = 1 - since_cut / 0.22
        st = Image.new("L", size, 0)
        sd = ImageDraw.Draw(st)
        W, H = size
        sd.ellipse([-W * 0.2, H * 0.47 - 18, W * 1.2, H * 0.47 + 18], fill=int(230 * k))
        st = st.filter(ImageFilter.GaussianBlur(14))
        img = Image.composite(Image.new("RGB", size, (190, 220, 255)), img, st)
    return img
