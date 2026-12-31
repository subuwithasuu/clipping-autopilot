"""Sound effects. Each one is layered: a recorded take (samples/fx_*.ogg, all CC0) + a synth body + a room. make(kind, rng, size, key) -> (stereo, seconds from its start to its hit)."""
import glob, os
import numpy as np
from lab import *

REC = {}
for f in sorted(glob.glob(f'{HERE}/samples/fx_*.ogg')): n = os.path.basename(f)[:-4]; REC.setdefault(n[3:].rsplit('_', 1)[0], []).append(n)
def rec(kind, R, r=1.0, d=None, start=0.0):
    if kind not in REC: return None
    x = load(REC[kind][R.integers(len(REC[kind]))]); x = speed(x[int(start * SR):], r * R.uniform(.95, 1.05)); return x if d is None else x[:int(d * SR)] * env(min(len(x), int(d * SR)), .004, min(.4, d * .3))[:, None]
def mix(*L):                                          # (sound, gain, seconds later)
    L = [x for x in L if x[0] is not None]; n = max(len(x) + int(d * SR) for x, _, d in L); o = np.zeros((n, 2))
    for x, g, d in L: i = int(d * SR); o[i:i + len(x)] += stereo(x) * g
    return o
def burst(R, d, lo, hi, dec): return filt(R.standard_normal((int(d * SR), 2)), lo, hi) * np.exp(-dec * T(d))[:, None]

def whoosh(R, z, key):
    d = .32 + .34 * z; pk = d * .55; t = T(d + .25); u = t / pk; e = np.where(u < 1, np.clip(u, 0, 1) ** 2.6, np.exp(-(9 - 4 * z) * (t - pk))); n = R.standard_normal((len(t), 2)); fc = 280 + (2400 + 900 * R.random()) * np.exp(-((t - pk) / (.11 + .08 * z)) ** 2); x = sweep(n, fc, 1.5) * 1.6 + filt(n, 5200, 14000, 1) * .16 + filt(n, 60, 240, 1) * z * .9
    side = np.clip(t / d, 0, 1) * (1 if R.random() < .5 else -1); side = side if side[-1] > 0 else 1 + side; x = x * np.stack([np.cos(side * 1.57), np.sin(side * 1.57)], 1) * 1.3 * e[:, None]; r = rec('whooshrec', R, 1.1, 1.3) if z > .45 else None
    if r is None: return x, pk
    q = int(np.convolve(np.abs(r).max(1), np.ones(2400) / 2400, 'same').argmax()) / SR; return mix((x, 1, max(0, q - pk)), (r, .55, max(0, pk - q))), max(pk, q)
def impact(R, z, key): return room(mix((hit(f'bd_{R.integers(1, 3)}', r=R.uniform(.85, 1.05), d=.9), .9, 0), (boom(.5 + .4 * z, 170, 44, 22, 6.5), .7, 0), (burst(R, .2, 900, 8000, 42), .5, 0), (rec('impact', R), .6, 0)), .9) * 1.0, .012
def drop(R, z, key): m = key if key >= 31 else key + 12; return room(mix((boom(1.2 + .8 * z, 160, hz(m), 6, 2.0, 2.4), 1, 0), (hit('bd_1', r=.75, d=1.6), .8, 0), (burst(R, .12, 200, 3000, 40), .4, 0), (rec('explosion', R, .8, 2.2), .35 * z, 0)), 1.6), .012
def slam(R, z, key): return mix((hit('tom_1', r=R.uniform(.55, .7), d=.4), .7, 0), (boom(.26, 210, 62, 30, 14), .6, 0), (burst(R, .09, 1800, 11000, 60), .42, 0), (hit('anvil_1', r=R.uniform(.7, .8), d=.35), .05, 0)), .004
def tick(R, z, key): t = T(.06); f = R.uniform(2900, 4200); return mix((np.sin(2 * np.pi * f * t) * np.exp(-140 * t), .5, 0), (burst(R, .03, 4000, 13000, 200), .8, 0)), 0
def click(R, z, key): return mix((burst(R, .06, 900, 7000, 150), 1, 0), (burst(R, .05, 1400, 9000, 170), .6, .034), (rec('click', R), .8, 0)), 0
def pop(R, z, key): t = T(.16); f = R.uniform(320, 560); return mix((np.sin(2 * np.pi * (f * t + 13 * (1 - np.exp(-30 * t)))) * np.exp(-32 * t), .9, 0), (burst(R, .03, 2500, 9000, 190), .3, 0)), .006
def rise(R, z, key): d = .8 + 1.2 * z; return riser(d, int(R.integers(99)), key + 24), d
def reverse(R, z, key): c = load('cymcresc_1'); p = int(np.abs(c).max(1).argmax()); n = min(p, int((.7 + z) * SR)); return c[p - n:p] * (np.linspace(0, 1, n) ** 1.5)[:, None], n / SR
def typing(R, z, key):
    r = rec('typing', R, d=.95)
    if r is not None: return r, 0
    o = np.zeros((int(.95 * SR), 2)); p = .01
    while p < .85: b = burst(R, .05, 1200, 8000, 110) * R.uniform(.5, 1); i = int(p * SR); o[i:i + len(b)] += b; p += R.uniform(.055, .1)
    return o, 0
def shutter(R, z, key): r = rec('shutter', R); return (r, .01) if r is not None else (mix((burst(R, .12, 1500, 9000, 110), 1, 0), (burst(R, .12, 1500, 9000, 90), .8, .07), (boom(.1, 160, 80, 30, 40), .5, 0)), .01)
def spray(R, z, key): d = 1.2 + 1.2 * z; t = T(d); n = R.standard_normal((len(t), 2)); e = np.minimum(1, t / .05) * np.exp(-.7 * t) * np.clip((d - t) / .6, 0, 1); return filt(n, 1500, 11000) * e[:, None] * .9 + filt(n, 220, 900) * (np.exp(-6 * t) * np.minimum(1, t / .03))[:, None], .05
def fire(R, z, key):                                  # a jet of flame: whoomp, roar, crackle
    d = 1.3 + 1.5 * z; t = T(d); n = R.standard_normal((len(t), 2)); e = np.minimum(1, t / .10) * np.clip((d - t) / .7, 0, 1); fl = 1 + .5 * np.interp(t, np.linspace(0, d, int(d * 22)), R.uniform(-1, 1, int(d * 22))); body = (filt(n, 70, 420) * 1.5 + filt(n, 420, 2600, 1) * .5) * (e * fl)[:, None]
    return room(mix((body, .8, 0), (boom(.6, 95, 42, 14, 5), .8, .02), (rec('flame', R, .85, d), .9, 0), (rec('firecrackle', R, 1, d), .35, 0)), .8), .09
def shatter(R, z, key):
    o = burst(R, 1.2, 2500, 14000, 32) * 1.2
    for p in np.concatenate([R.uniform(0, .08, 20), R.exponential(.2, 36)]): q = T(.16); f = R.uniform(2200, 8200); g = np.sin(2 * np.pi * f * q) * np.exp(-R.uniform(35, 90) * q) * R.uniform(.1, .45) * np.exp(-1.6 * p); i = int(min(p, 1.0) * SR); o[i:i + len(q)] += (g[:, None] * R.uniform(.3, 1, 2))[:len(o) - i]
    return room(mix((o, .6, 0), (rec('glass', R), 1, 0), (boom(.3, 180, 60, 20, 10), .4 * z, 0)), .7), .004
def roar(R, z, key):                                  # big creature: recorded beasts pitched down, plus a throat made of filtered noise
    d = 1.3 + 1.1 * z; t = T(d); u = t / d; f = (58 + 26 * R.random()) * (1 + .5 * np.sin(np.pi * u) - .3 * u) * (1 + .05 * np.sin(2 * np.pi * 27 * t)); p = np.cumsum(f) / SR; g = sum(np.sin(2 * np.pi * k * p) / k ** .7 for k in range(1, 26)) * (.6 + .4 * np.sin(2 * np.pi * np.cumsum(31 - 9 * u) / SR)) + R.standard_normal(len(t)) * 1.5
    e = np.minimum(1, t / .12) * np.clip((d - t) / (.45 * d), 0, 1) ** 1.2; th = sum(filt(g, a, b, 1) * k for a, b, k in ((90, 330, 1), (420, 900, .8), (1100, 2300, .35))) * e; r1 = rec('roar', R, .62, d); r2 = rec('roar', R, .85, d); return room(mix((sat(th * .5, 1.8), .8 if r1 is None else .34, 0), (r1, 1.0, 0), (r2, .55, .03), (boom(.9, 80, 38, 5, 3), .5, 0)), 1.9), .16
def growl(R, z, key): r = rec('growl', R, .75, 1.6); return (room(r, 1.0), .1) if r is not None else ((lambda x: (filt(x, 50, 900), .1))(roar(R, .1, key)[0] * .6))
def wing(R, z, key):                                  # one down-stroke: air pushed, then the skin snaps
    d = .34 + .16 * z; t = T(d); e = np.sin(np.pi * np.clip(t / d, 0, 1)) ** 1.8; n = R.standard_normal((len(t), 2)); return mix((sweep(n, 120 + 520 * e, .9) * e[:, None], 1.1, 0), (filt(n, 900, 5000, 1) * (np.exp(-((t - d * .62) / .03) ** 2))[:, None], .10, 0), (rec('wing', R, .8, .7), .8, 0)), d * .5
def step(R, z, key): return room(mix((boom(.3, 110, 40, 24, 11), .9, 0), (burst(R, .2, 120, 1800, 24), .5, .01), (rec('step', R, .7), .8, 0)), .8), .01
def thunder(R, z, key):
    d = 3.2; t = T(d); n = R.standard_normal((len(t), 2)); e = np.exp(-1.1 * t) * (1 + .8 * np.interp(t, np.linspace(0, d, 40), R.uniform(-1, 1, 40))); s = filt(n, 35, 260) * e[:, None] * 2.2 + burst(R, d, 300, 5000, 7) * z; r = rec('thunder', R, .95, 3.6); return room(mix((s, 1 if r is None else .5, 0), (r, 1.1, 0)), 2.6), .03
def zap(R, z, key):
    d = .5 + .5 * z; t = T(d); gate = (np.interp(t, np.linspace(0, d, int(90 * d)), R.random(int(90 * d))) > .42) * np.exp(-2.2 * t); bz = saw(62, d, 5200, seed=2) * .6; n = R.standard_normal((len(t), 2)); return room(mix((sat((filt(n, 1800, 13000) + bz[:, None] * .7) * gate[:, None], 1.6), .8, 0), (rec('zap', R, 1, d), 1, 0), (boom(.2, 240, 60, 30, 16), .4, 0)), .5), .004
def splash(R, z, key): t = T(1.2); n = R.standard_normal((len(t), 2)); return room(mix((sweep(n, 500 + 3800 * np.exp(-5 * t), .8) * (np.minimum(1, t / .02) * np.exp(-4.5 * t))[:, None], 1.2, 0), (rec('splash', R), 1, 0), (boom(.4, 130, 50, 16, 8), .5 * z, 0)), .8), .02
def heartbeat(R, z, key): return mix((boom(.24, 78, 44, 20, 14), 1, 0), (boom(.24, 66, 40, 20, 16), .7, .24)), .01
def blast(R, z, key): return braam(key if key >= 33 else key + 12, 1.2 + z), .02
def metal(R, z, key): return room(mix((hit('anvil_1', r=.7, d=1.2), .5, 0), (hit('brake_1', r=.8, d=1.2), .5, 0), (rec('metal', R, .9), 1, 0), (boom(.3, 140, 60, 20, 10), .5, 0)), 1.2), .004
def rock(R, z, key):
    o = np.zeros((int(1.6 * SR), 2))
    for p in R.exponential(.35, 26): b = burst(R, .16, R.uniform(80, 400), R.uniform(900, 3000), 26) * R.uniform(.3, 1); i = int(min(p, 1.4) * SR); o[i:i + len(b)] += b[:len(o) - i]
    return room(mix((o, .8, 0), (rec('rock', R, .85, 2), 1, 0), (boom(.6, 90, 38, 10, 5), .6 * z, 0)), 1.1), .02
def shing(R, z, key): t = T(.9); x = sum(np.sin(2 * np.pi * f * t * (1 + .02 * t)) * np.exp(-(4 + i) * t) / (i + 1) for i, f in enumerate((3150, 4420, 6230, 8110))) * .3; return room(mix((x, .7, 0), (burst(R, .3, 4000, 14000, 14), .4, 0), (rec('shing', R), 1, 0)), .8), .01
def tear(R, z, key): r = rec('tear', R); t = T(.5); return (r, .02) if r is not None else (filt(R.standard_normal((len(t), 2)), 1500, 9000) * (np.interp(t, np.linspace(0, .5, 60), R.random(60)) * np.sin(np.pi * t / .5))[:, None], .02)
def stop(R, z, key):                                  # the record stops: everything holds its breath
    d = .5; t = T(d); f = 2 ** (-3.2 * (t / d) ** 1.3); p = np.cumsum(hz(key + 24) * f) / SR; return filt(sum(np.sin(2 * np.pi * p * k * (1 + .002 * k)) / k for k in (1, 1.5, 2, 3)) * (1 - t / d) ** .6, 90, 3500, 1) * .5, 0
def glitch(R, z, key):
    o = np.zeros((int(.34 * SR), 2))
    for i in range(9): d = R.uniform(.012, .045); a = int(R.uniform(0, .28) * SR); t = T(d); x = np.sign(np.sin(2 * np.pi * R.choice([220, 440, 880, 1760, 3300]) * t)) if R.random() < .5 else R.standard_normal(len(t)); o[a:a + len(t)] += (x[:, None] * R.uniform(.1, .6, 2))[:len(o) - a]
    return filt(o, 200, 9000), 0
def cash(R, z, key): r = rec('cash', R); t = T(.5); return (r, .01) if r is not None else (sum(np.sin(2 * np.pi * f * t) * np.exp(-9 * t) for f in (2093, 2637, 3136)) * .25, 0)
def crowd(R, z, key): r = rec('crowd', R, 1, 2.6); return (r, .3) if r is not None else (choir(57, 1.2) * .5, .3)
def car(R, z, key): r = rec('car', R, 1, 2.4); return (r, .2) if r is not None else whoosh(R, 1, key)
def jet(R, z, key): r = rec('jet', R, 1, 3); return (r, .6) if r is not None else whoosh(R, 1, key)
def bell(R, z, key): r = rec('bell', R, .9, 3.5); return (r, .01) if r is not None else (room(play('glock', key + 48, 2), 2), .005)
KINDS = dict(whoosh=whoosh, impact=impact, drop=drop, slam=slam, tick=tick, click=click, pop=pop, riser=rise, reverse=reverse, type=typing, shutter=shutter, spray=spray, fire=fire, shatter=shatter, roar=roar, growl=growl, wing=wing, step=step, thunder=thunder, zap=zap, splash=splash, heartbeat=heartbeat, braam=blast, metal=metal, rock=rock, shing=shing, tear=tear, stop=stop, glitch=glitch, cash=cash, crowd=crowd, car=car, jet=jet, bell=bell)
def make(kind, R, size=.5, key=36): x, lead = KINDS[kind](R, size, key); x = stereo(np.asarray(x, float)); return x / (np.abs(x).max() + 1e-9), lead

# ---------- places: a quiet bed under every scene ----------
def loop(x, d):
    n = int(d * SR)
    if len(x) >= n: return x[:n]
    f = min(len(x) // 3, SR); w = np.linspace(0, 1, f)[:, None]; o = x.copy()
    while len(o) < n: o = np.concatenate([o[:-f], o[-f:] * np.sqrt(1 - w) + x[:f] * np.sqrt(w), x[f:]])
    return o[:n]
def ambience(kind, d, seed=0):
    R = np.random.default_rng(seed); n = R.standard_normal((int(d * SR), 2)); t = T(d)[:len(n)]; slow = lambda f, a=.5: 1 + a * np.interp(t, np.arange(0, d + 2 / f, 1 / f), R.uniform(-1, 1, len(np.arange(0, d + 2 / f, 1 / f)))); r = REC.get('amb-' + {'desert': 'wind', 'river': 'ocean'}.get(kind, kind))
    if kind == 'storm' and 'amb-rain' in REC and 'amb-wind' in REC: x = loop(load(REC['amb-rain'][0]), d) + loop(load(REC['amb-wind'][0]), d) * 1.2
    elif r: x = loop(load(r[R.integers(len(r))]), d)
    elif kind in ('wind', 'storm', 'snow', 'desert'): x = filt(n, 120, 620, 1) * slow(.7, .6)[:, None] + filt(n, 900, 3200, 1) * .12 * slow(1.1, .8)[:, None]
    elif kind in ('ocean', 'river'): x = filt(n, 200, 4200, 1) * (.35 + .65 * np.abs(np.sin(np.pi * .13 * t))[:, None]) * .5 + filt(n, 40, 200, 1) * .7
    elif kind == 'rain': x = filt(n, 1400, 11000, 1) * .5 + filt(n, 200, 900, 1) * .3
    elif kind == 'cave': x = room(filt(n, 50, 260, 1) * .5, 3)[:len(n)] + sum(np.pad(room(boom(.05, 1900 + 500 * R.random(), 1400, 60, 60), 2.6) * .25, ((int(p * SR), 0), (0, 0)))[:len(n)] if int(p * SR) < len(n) and len(room(boom(.05, 1900, 1400, 60, 60), 2.6)) + int(p * SR) >= len(n) else np.zeros_like(n) for p in R.uniform(0, d, 3))
    elif kind == 'city': x = filt(n, 60, 420, 1) * slow(.4, .3)[:, None] + filt(n, 420, 2200, 1) * .08
    elif kind == 'fire': x = filt(n, 80, 500, 1) * .6 * slow(6, .5)[:, None]
    elif kind == 'underwater': x = filt(n, 40, 320, 2) * slow(.5, .4)[:, None] * 1.4
    elif kind == 'space': x = (np.sin(2 * np.pi * 46 * t) + .6 * np.sin(2 * np.pi * 69.3 * t + 1))[:, None] * .3 * slow(.3, .4)[:, None] + filt(n, 300, 1400, 1) * .06
    elif kind == 'lab': x = (np.sin(2 * np.pi * 100 * t) * .2 + np.sin(2 * np.pi * 200 * t) * .1)[:, None] + filt(n, 2000, 8000, 1) * .05
    elif kind in ('forest', 'night'): x = filt(n, 200, 1200, 1) * .25 * slow(.6)[:, None] + (np.sin(2 * np.pi * 4300 * t) * (np.sin(2 * np.pi * 17 * t) > .2) * (np.sin(2 * np.pi * .7 * t) > 0))[:, None] * .03
    else: x = filt(n, 70, 500, 1) * .5
    x = stereo(x)[:len(n)]; return x / (np.sqrt((x ** 2).mean()) + 1e-9) * .1
