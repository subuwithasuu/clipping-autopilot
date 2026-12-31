"""Instruments and studio tools: real CC0 orchestra samples (engine/audio/samples), synths, room, loudness. numpy + scipy only."""
import json, os
import numpy as np
import soundfile as sf
from scipy.signal import butter, fftconvolve, lfilter, sosfilt, sosfiltfilt

SR = 48000; HERE = os.path.dirname(os.path.abspath(__file__)); META = json.load(open(f'{HERE}/samples/samples.json')); _C = {}
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
db = lambda x: 10 ** (x / 20)
T = lambda d: np.arange(max(1, int(d * SR))) / SR
stereo = lambda x: np.stack([x, x], 1) if x.ndim == 1 else x

def load(name):
    if name not in _C: _C[name] = sf.read(f'{HERE}/samples/{name}.ogg', dtype='float32', always_2d=True)[0].astype(np.float64)
    return _C[name]
def speed(x, r):                                      # resample = change pitch and length together
    if abs(r - 1) < 1e-4: return x
    n = int(len(x) / r); i = np.arange(n) * r; a = i.astype(int); f = (i - a)[:, None]; a = np.minimum(a, len(x) - 2); return x[a] * (1 - f) + x[a + 1] * f
def filt(x, lo=None, hi=None, order=2):
    if lo and hi: s = butter(order, [lo, min(hi, SR * .47)], 'band', fs=SR, output='sos')
    elif lo: s = butter(order, lo, 'high', fs=SR, output='sos')
    else: s = butter(order, min(hi, SR * .47), 'low', fs=SR, output='sos')
    return sosfilt(s, x, axis=0)
def sweep(x, fc, q=1.4):                              # band-pass that moves: fc = array of frequencies. Works in blocks, so it stays fast
    x = np.asarray(x); o = np.zeros_like(x); B = 256; z = np.zeros((2,) + x.shape[1:])
    for i in range(0, len(x), B):
        w = 2 * np.pi * min(fc[min(i, len(fc) - 1)], SR * .45) / SR; a = np.sin(w) / (2 * q); o[i:i + B], z = lfilter(np.array([a, 0, -a]) / (1 + a), np.array([1 + a, -2 * np.cos(w), 1 - a]) / (1 + a), x[i:i + B], axis=0, zi=z)
    return o
sat = lambda x, k: np.tanh(x * k) / np.tanh(k)
def env(n, a, r):                                     # attack and release in seconds
    e = np.ones(n); a = min(n, int(a * SR)); r = min(n, int(r * SR))
    if a: e[:a] *= np.sin(np.linspace(0, np.pi / 2, a)) ** 2
    if r: e[-r:] *= np.cos(np.linspace(0, np.pi / 2, r)) ** 2
    return e
def pan(x, p):                                        # -1 left .. 1 right
    x = stereo(x); a = (p + 1) * np.pi / 4; return x * np.array([np.cos(a), np.sin(a)]) * 1.414

ZONES = {}
for k, v in META.items():
    if v.get('midi'): ZONES.setdefault(k.split('_')[0], {}).setdefault(v['midi'], []).append(k)
def play(inst, midi, dur=None, a=0.0, r=0.08, rr=0): # one note of a sampled instrument; long notes loop their steady part
    z = ZONES[inst]; m = min(z, key=lambda q: abs(q - midi)); n = z[m]; x = speed(load(n[rr % len(n)]), 2 ** ((midi - m) / 12))
    if dur is None: return x
    N = int((dur + r) * SR)
    if len(x) < N:
        s, e = int(len(x) * .35), int(len(x) * .9); f = int((e - s) * .35); lo = x[s:e].copy(); w = np.linspace(0, 1, f)[:, None]; out = [x[:e - f]]; L = e - f
        while L < N: tail = x[e - f:e] * np.sqrt(1 - w) + lo[:f] * np.sqrt(w); out += [tail, lo[f:-f]]; L += len(lo) - f
        x = np.concatenate(out)
    x = x[:N]; return x * env(len(x), a, r)[:, None]
def hit(name, g=1.0, r=1.0, d=None): x = speed(load(name), r) * g; return x if d is None else x[:int(d * SR)] * env(min(len(x), int(d * SR)), 0, .05)[:, None]

# ---------- synths ----------
def boom(d, f0, f1, k, dec, drive=1.6): t = T(d); return sat(np.sin(2 * np.pi * (f1 * t + (f0 - f1) / k * (1 - np.exp(-k * t)))) * np.exp(-dec * t), drive) * env(len(t), .001, .03)
def kick(p=1.0): x = boom(.36, 180, 48, 34, 9, 2.0) * p; t = T(.012); c = np.random.default_rng(1).standard_normal(len(t)) * np.exp(-400 * t) * .35 * p; x[:len(c)] += c; return x
def e808(m, d, glide=None, drive=2.6):                # long distorted sub, can slide from another note
    t = T(d); f = np.full(len(t), hz(m)); f += 110 * np.exp(-55 * t)
    if glide is not None: f += (hz(glide) - hz(m)) * np.exp(-14 * t)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR); return filt(sat(x * (np.exp(-1.1 * t) * .9 + .1), drive), hi=2600) * env(len(t), .002, .06)
_S = {}
def saw(f, d, cut=3000, res=0, det=0.0, seed=0):      # band-limited saw with a soft filter; cut may be an array
    if np.isscalar(cut):
        k = (round(f, 2), round(d, 3), round(cut / 120), det, seed % 4)
        if k not in _S: _S[k] = _saw(f, d, round(cut / 120) * 120 + 60, det, seed % 4)
        return _S[k]
    return _saw(f, d, cut, det, seed)
def _saw(f, d, cut, det, seed):
    t = T(d); K = int(min(60, SR * .42 / f)); cut = np.asarray(cut, float) * np.ones(len(t)); R = np.random.default_rng(seed); x = np.zeros(len(t))
    for dt in ((0,) if not det else (-det, 0.13 * det, det)):
        w = 2 * np.pi * f * (1 + dt) * t; ph = R.uniform(0, 6.28)
        for k in range(1, K + 1): x += np.sin(k * (w + ph)) / k / (1 + (k * f / cut) ** 4)
    return x * .55
def cowbell(m, d=.32):                                # the phonk lead: two square tones through a narrow band
    t = T(d); f = hz(m); q = sum(np.sign(np.sin(2 * np.pi * f * k * t)) for k in (1, 1.4995)); x = filt(q, 380, 5200, 1) * (np.exp(-9 * t) * .6 + np.exp(-60 * t) * .7); return sat(x, 2.2) * env(len(t), .001, .03)
def choir(m, d, a=.35, r=.5, vowel=0):                # breathy voices from formants
    t = T(d + r); R = np.random.default_rng(int(m)); src = np.zeros(len(t))
    for i in range(5): v = 1 + .004 * np.sin(2 * np.pi * (4.6 + .5 * i) * t + R.uniform(0, 6)) + R.uniform(-.004, .004); p = np.cumsum(hz(m) * v) / SR; src += sum(np.sin(2 * np.pi * k * p + i) / k ** 1.1 for k in range(1, 18))
    src += R.standard_normal(len(t)) * .25; F = ((700, 1100, 2700), (430, 820, 2650))[vowel]; return sum(filt(src, f * .86, f * 1.16, 1) * g for f, g in zip(F, (1, .7, .3))) * env(len(t), a, r) * .3
def noise(d, seed=0, ch=2): return np.random.default_rng(seed).standard_normal((int(d * SR), ch))
def riser(d, seed=0, m=48):                           # ends exactly at d
    n = int(d * SR); u = np.linspace(0, 1, n); x = sweep(noise(d, seed)[:n], 300 * (30 ** (u ** 1.4)), 2.2) * (u ** 2.4)[:, None]
    p = np.cumsum(hz(m) * 2 ** (u ** 2 * 1.0)) / SR; tone = sum(np.sin(2 * np.pi * p * k * (1 + .003 * s)) / k for k in (1, 2, 3, 5) for s in (-1, 1)); tr = .55 + .45 * np.sin(2 * np.pi * np.cumsum(4 + 20 * u ** 2) / SR); return x * 1.2 + (filt(tone, 150, 3800, 1) * u ** 2 * tr * .10)[:, None]
def braam(m, d=2.6, g=1.0):                           # the low brass blast of a trailer
    x = np.zeros((int((d + .6) * SR), 2))
    def add(y, k=1.0, p=0.0): y = pan(y, p) * k; x[:min(len(x), len(y))] += y[:len(x)]
    for i, (n, q) in enumerate((('tuba', 0), ('tbn', 0), ('tbn', 7), ('tbn', 12), ('horn', 12), ('horn', 19))): add(play(n, m + q, d, .02, .6), (.9, .9, .6, .7, .5, .35)[i], (0, -.4, .4, -.2, .5, -.6)[i])
    t = T(d + .6); lo = saw(hz(m), d + .6, 260 + 2400 * np.exp(-2.2 * t), det=.006, seed=3) * np.exp(-.9 * t); add(sat(lo, 2.4), .55); add(boom(min(1.8, d), 120, hz(m - 12) if m > 36 else hz(m), 7, 2.0, 2), .8); return sat(x * .7, 1.5) * env(len(x), .003, .6)[:, None] * g

# ---------- rooms and level ----------
_IR = {}
def ir(sec, bright=6000, pre=.012, seed=5):
    k = (sec, bright, pre)
    if k not in _IR:
        n = int(sec * SR); t = np.arange(n) / SR; R = np.random.default_rng(seed); w = R.standard_normal((n, 2)); x = sum(filt(w, a, b, 1) * np.exp(-6.9 * t / (sec * q))[:, None] for a, b, q in ((90, 500, 1), (500, 2500, .82), (2500, bright, .5)))
        for _ in range(14): i = int(R.uniform(.004, .07) * SR); x[i, R.integers(2)] += R.uniform(-1, 1) * 9 * np.exp(-i / SR * 20)
        x = np.concatenate([np.zeros((int(pre * SR), 2)), x]); _IR[k] = x / np.sqrt((x ** 2).sum(0))
    return _IR[k]
def room(x, sec=1.8, bright=6000, pre=.012): x = stereo(x); h = ir(sec, bright, pre); return np.stack([fftconvolve(x[:, c], h[:, c]) for c in (0, 1)], 1)
def lufs(x):                                          # BS.1770 loudness, gated
    x = stereo(x); y = lfilter([1.53512485958697, -2.69169618940638, 1.19839281085285], [1, -1.69065929318241, .73248077421585], x, axis=0); y = lfilter([1, -2, 1], [1, -1.99004745483398, .99007225036621], y, axis=0)
    n, h = int(.4 * SR), int(.1 * SR); P = np.array([(y[i:i + n] ** 2).mean(0).sum() for i in range(0, max(1, len(y) - n), h)]) + 1e-12; L = -.691 + 10 * np.log10(P); g = L > -70
    if not g.any(): return -99.0
    g &= L > -.691 + 10 * np.log10(P[g].mean()) - 10; return float(-.691 + 10 * np.log10(P[g].mean()))
def limit(x, ceil=.89, look=.004, rel=.09):           # true look-ahead limiter
    from scipy.ndimage import maximum_filter1d, uniform_filter1d
    n = int(look * SR); p = maximum_filter1d(np.abs(x).max(1), 2 * n + 1); g = np.minimum(1, ceil / np.maximum(p, 1e-9)); k = np.exp(-1 / (rel * SR)); o = np.empty_like(g); s = 1.0
    B = 48; q = np.minimum.reduceat(g, np.arange(0, len(g), B)); kb = k ** B; e = np.empty(len(q))
    for i, v in enumerate(q): s = v if v < s else 1 - (1 - s) * kb if 1 - (1 - s) * kb < v else v; e[i] = s
    o = np.minimum(np.repeat(e, B)[:len(g)], g); return x * uniform_filter1d(o, n)[:, None]
class Bus:
    def __init__(s, sec): s.x = np.zeros((int(sec * SR), 2))
    def put(s, y, at, g=1.0, p=0.0):
        y = pan(y, p) * g if p else stereo(y) * g; i = int(round(at * SR)); j = max(0, -i); i = max(0, i); n = min(len(y) - j, len(s.x) - i)
        if n > 0: s.x[i:i + n] += y[j:j + n]
