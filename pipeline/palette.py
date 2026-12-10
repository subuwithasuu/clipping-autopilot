"""Colour engine: OKLCH harmony palettes, WCAG contrast, animated gradients, blue->palette retheme, hue-spread QC.
No dependency beyond numpy (QC only). Theory: palettes come from harmony rules on the OKLCH hue wheel (perceptually even lightness/chroma), text is
pushed to WCAG >= 4.5 on the background, accents keep L .70-.86 and C >= .13 so they stay vibrant on a dark tinted base.
  theme(rec, seed)            -> dict(bg=[3 dark stops], accents=[4 hex], text, hues=[4], scheme)
  retheme(doc, theme)         -> doc with the hard-coded blue family (hue 190-260) recoloured to the theme (lightness kept)
  scene_filters(theme, n)     -> per-scene CSS hue-rotate degrees (palette rotation)
  hue_spread(mp4)             -> (n_hue_bins>=5%, ratio_saturated)  QC gate: reject single-hue renders"""
import colorsys
import math
import random
import re
import subprocess

SCHEMES = {"analogous": [0, 30, -30, 60], "complementary": [0, 180, 20, 200], "split": [0, 150, 210, 30],
           "triadic": [0, 120, 240, 60], "tetradic": [0, 90, 180, 270]}


def _lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def _gam(c):
    return 12.92 * c if c <= 0.0031308 else 1.055 * (max(c, 0) ** (1 / 2.4)) - 0.055


def hex_to_oklch(h):
    r, g, b = (_lin(int(h[i:i + 2], 16) / 255) for i in (1, 3, 5))
    l = (0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b) ** (1 / 3)
    m = (0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b) ** (1 / 3)
    s = (0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b) ** (1 / 3)
    L = 0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s
    a = 1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s
    bb = 0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s
    return L, math.hypot(a, bb), math.degrees(math.atan2(bb, a)) % 360


def _rgb(L, C, H):
    a, b = C * math.cos(math.radians(H)), C * math.sin(math.radians(H))
    l, m, s = (L + 0.3963377774 * a + 0.2158037573 * b) ** 3, (L - 0.1055613458 * a - 0.0638541728 * b) ** 3, (L - 0.0894841775 * a - 1.2914855480 * b) ** 3
    return (4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s, -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s,
            -0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s)


def oklch_to_hex(L, C, H):
    while C > 0 and not all(-0.001 <= x <= 1.001 for x in _rgb(L, C, H)):
        C -= 0.005                                                      # gamut-map by reducing chroma, never clipping hue
    return "#" + "".join(f"{round(min(1, max(0, _gam(x))) * 255):02x}" for x in _rgb(L, max(C, 0), H))


def contrast(h1, h2):
    def lum(h):
        r, g, b = (_lin(int(h[i:i + 2], 16) / 255) for i in (1, 3, 5))
        return 0.2126 * r + 0.7152 * g + 0.0722 * b
    a, b = sorted((lum(h1), lum(h2)), reverse=True)
    return (a + 0.05) / (b + 0.05)


def _hues_of(rec):
    c = (rec or {}).get("colors") or {}
    cols = [c.get("accent")] + list(c.get("extra") or []) if isinstance(c.get("extra"), list) else [c.get("accent")]
    out = []
    for x in cols:
        if isinstance(x, str) and re.fullmatch(r"#[0-9a-fA-F]{6}", x):
            L, C, H = hex_to_oklch(x)
            if C > 0.08 and L > 0.35 and all(min(abs(H - o), 360 - abs(H - o)) > 35 for o in out):
                out.append(H)                                           # distinct saturated hue families only
    return out


def theme(rec=None, seed="") -> dict:
    rnd = random.Random(str(seed))
    hs = _hues_of(rec)
    if len(hs) >= 3:
        scheme, hues = "recipe", hs[:4]
    else:
        base = hs[0] if hs else rnd.uniform(0, 360)
        scheme = rnd.choice(["split", "triadic", "tetradic"])           # >= 3 hue families; analogous/complementary read as one or two hues
        hues = [(base + o) % 360 for o in SCHEMES[scheme]]
    while len(hues) < 4:
        hues.append((hues[-1] + 90) % 360)
    acc = [oklch_to_hex(0.78 - 0.04 * (i % 2), 0.17, h) for i, h in enumerate(hues[:4])]
    h0 = hues[0]
    bg = [oklch_to_hex(L, 0.09, h0) for L in (0.30, 0.20, 0.13)]
    text = oklch_to_hex(0.97, 0.012, h0)
    L = 0.97
    while contrast(text, bg[0]) < 4.5 and L < 1:                        # WCAG AA for text on the lightest bg stop
        L += 0.01; text = oklch_to_hex(min(L, 1), 0.01, h0)
    return {"bg": bg, "accents": acc, "text": text, "hues": [round(h) for h in hues[:4]], "scheme": scheme, "contrast": round(contrast(text, bg[0]), 1)}


_COL = re.compile(r"#[0-9a-fA-F]{6}\b|rgba?\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)")


def retheme(doc: str, th: dict) -> str:
    h0 = th["hues"][0]
    def sub(m):
        s = m.group(0)
        if s.startswith("#"):
            hx = s
        else:
            hx = "#%02x%02x%02x" % tuple(int(m.group(i)) for i in (1, 2, 3))
        L, C, H = hex_to_oklch(hx)
        if C < 0.03 or not 190 <= H <= 270:                             # greys and non-blue colours stay (recipes already coloured those)
            return s
        nh = oklch_to_hex(L, max(C, 0.05) if L < 0.3 else C, h0)
        if s.startswith("#"):
            return nh
        return "rgba(%d,%d,%d" % tuple(int(nh[i:i + 2], 16) for i in (1, 3, 5)) if s.startswith("rgba") else "rgb(%d,%d,%d" % tuple(int(nh[i:i + 2], 16) for i in (1, 3, 5))
    return _COL.sub(sub, doc)


def scene_filters(th: dict, n: int) -> list[int]:
    hs = th["hues"]
    return [round((hs[(k % len(hs))] - hs[0]) % 360) for k in range(n)]


def gradient_css(th: dict) -> str:
    a = th["accents"]
    return (f"background: radial-gradient(90% 70% at 20% 0%, {a[1]}66 0%, transparent 60%), radial-gradient(80% 70% at 85% 100%, {a[2]}66 0%, transparent 60%), "
            f"radial-gradient(120% 90% at 50% 110%, {th['bg'][0]} 0%, {th['bg'][1]} 55%, {th['bg'][2]} 100%);")


def hue_spread(mp4: str, frames: int = 10) -> tuple[int, float]:
    import numpy as np
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", mp4, "-vf", "fps=1/1.5,scale=54:96", "-frames:v", str(frames), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                       capture_output=True)
    a = np.frombuffer(r.stdout, np.uint8)
    if a.size < 54 * 96 * 3:
        return 0, 0.0
    px = a[: a.size // 3 * 3].reshape(-1, 3) / 255.0
    mx, mn = px.max(1), px.min(1)
    sat = (mx - mn) / np.maximum(mx, 1e-6)
    ok = (sat > 0.35) & (mx > 0.35)
    if ok.sum() < 20:
        return 0, 0.0
    p = px[ok]
    h = np.array([colorsys.rgb_to_hsv(*c)[0] for c in p[:: max(1, len(p) // 4000)]])
    hist = np.histogram(h * 360, bins=12, range=(0, 360))[0] / len(h)
    return int((hist >= 0.05).sum()), round(float(ok.mean()), 3)


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:
        print(hue_spread(sys.argv[1]))
    else:
        for s in ("a", "b", "c"):
            print(theme(None, s))
