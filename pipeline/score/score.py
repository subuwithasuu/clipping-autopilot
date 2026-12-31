"""Writes an original score to the picture. The plan says WHEN the story turns; the score puts a downbeat, a rest or a blast exactly there.
plan = {"genre","seed","mode","duration","sections":[{"at","role","energy","mode"?}],"hits":[seconds],"gap":0.3}
roles: hook problem build turn payoff outro.   score.py plan.json out.wav"""
import json, sys, zlib
import numpy as np
from lab import *

MODES = dict(minor=[0, 2, 3, 5, 7, 8, 10], phrygian=[0, 1, 3, 5, 7, 8, 10], harmonic=[0, 2, 3, 5, 7, 8, 11], dorian=[0, 2, 3, 5, 7, 9, 10], major=[0, 2, 4, 5, 7, 9, 11], lydian=[0, 2, 4, 6, 7, 9, 11])
BRIGHT = ('major', 'lydian')
# beats per minute (low, high); feel
GENRES = dict(epic=(126, 146), phonk=(128, 142), trap=(130, 150), suspense=(96, 118), wonder=(92, 112), pulse=(108, 126), chill=(72, 88))
ENERGY = dict(hook=.8, problem=.35, build=.6, turn=1.0, payoff=.95, outro=.45)
PROG = {0: dict(hook=[0, 5, 0, 6], problem=[0, 1, 0, 1], build=[3, 5, 3, 4], turn=[0, 5, 2, 6], payoff=[5, 6, 0, 0], outro=[0, 0]), 1: dict(hook=[0, 4, 5, 3], problem=[5, 3, 5, 4], build=[3, 4, 3, 4], turn=[0, 4, 5, 3], payoff=[3, 4, 0, 0], outro=[0, 0])}
CONTOURS = [[0, None, 0, 2, 4, None, 3, None], [4, None, 3, None, 0, None, 1, 2], [0, 0, None, 4, None, 3, 2, None], [2, None, 4, 5, 4, None, 0, None], [0, None, 3, None, 2, 1, None, 0], [7, None, 5, 4, None, 2, None, 4]]

def tempo(plan):                                      # one steady tempo, bent a few percent so that every story turn is a bar line
    lo, hi = GENRES[plan['genre']]; A = [s['at'] for s in plan['sections']] + [plan['duration']]; seg = [(a, b) for a, b in zip(A, A[1:]) if b - a > .2]
    def fit(bpm): return [max(1, round((b - a) * bpm / 60 / q) * q) for a, b in seg for q in [4 if (b - a) * bpm / 60 >= 14 else 2 if (b - a) * bpm / 60 >= 3 else 1]]
    best = min(np.arange(lo, hi + .5, .5), key=lambda bpm: sum(abs(np.log(n * 60 / bpm / (b - a))) * (b - a) for n, (a, b) in zip(fit(bpm), seg)))
    return best, [np.linspace(a, b, n + 1) for n, (a, b) in zip(fit(best), seg)]

def compose(plan):
    R = np.random.default_rng(zlib.crc32(str(plan.get('seed', 'x')).encode())); D = plan['duration']; S = [dict(s) for s in plan['sections']]; G = plan['genre']
    S = [s for s, n in zip(S, [x['at'] for x in S[1:]] + [D]) if n - s['at'] > .2]; bpm, grid = tempo({**plan, 'sections': S}); key = int(R.choice([33, 34, 36, 38, 40, 41])); con = CONTOURS[R.integers(len(CONTOURS))]
    B = {k: Bus(D + 4) for k in ('drums', 'low', 'str', 'brass', 'keys', 'pad', 'fx')}; kicks = []; hum = lambda: R.uniform(-.004, .004); rr = [0]
    def nxt(): rr[0] += 1; return rr[0]
    gap = plan.get('gap', .3); mute = []; ends = [g[-1] for g in grid]; peak = False
    for si, (s, g) in enumerate(zip(S, grid)):
        role = s.get('role', 'build'); E = float(s.get('energy', ENERGY.get(role, .6))); mode = s.get('mode', plan.get('mode', 'minor')); sc = MODES[mode]; pr = PROG[int(mode in BRIGHT)].get(role, [0, 5, 3, 4]); n = len(g) - 1; nx = S[si + 1] if si + 1 < len(S) else None; nE = float(nx.get('energy', ENERGY.get(nx['role'], .6))) if nx else 0
        deg = lambda d, o=0: key + 12 * (o + d // 7) + sc[d % 7]; drop = E >= .85 and si > 0; lift = nx is not None and nE >= .85
        if drop: mute.append((g[0] - gap, g[0])); peak = True
        # the arrival
        if E >= .7 or si == 0: B['drums'].put(hit('bd_1'), g[0], .9); B['drums'].put(hit('crash_1'), g[0], .34 * E); B['low'].put(boom(1.5, 130, hz(key), 7, 2.2), g[0], .55 * E)
        if drop or (si == 0 and G in ('epic', 'trap', 'phonk')): B['brass'].put(braam(key if key >= 34 else key + 12, 1.9 if G == 'epic' else 1.2), g[0], (.62 if G == 'epic' else .34) * (1 if drop else .75))
        if lift:                                       # tension before the next section: riser, roll, swell, all ending on it
            L = min(2.4, (g[-1] - g[0]) * .8); L0 = L - gap; B['fx'].put(riser(L0, si + 3, key + 24)[:int(L0 * SR)], g[-1] - L, .32); c = load('cymcresc_1'); pk = int(np.abs(c).max(1).argmax()); B['fx'].put(c[:pk], g[-1] - gap - pk / SR, .42)
            k, q = 0, L0
            while q > .05: B['drums'].put(hit('snare_1' if k % 2 else 'snare_2', r=1.0 + .12 * (1 - q / L0)), g[-1] - gap - q, .05 + .20 * (1 - q / L0) ** 1.5, .1); q -= .17 * q ** .45 + .035; k += 1
        for b in range(n):
            t, dt = g[b], g[b + 1] - g[b]; q = dt / 4; bar, bb = b // 4, b % 4; c = pr[bar % len(pr)]; root = deg(c, 0); last = b >= n - 1; quiet = lift and g[b] > g[-1] - gap - .02
            if quiet: continue
            tri = [deg(c, 1), deg(c + 2, 1), deg(c + 4, 1)]; mot = [con[(bb * 2 + j) % 8] for j in (0, 1)]; half = 'turn' in role or 'payoff' in role
            if G == 'epic':
                for k in range(4):
                    on = (1, 0, 1, 1)[k] if E < .9 else 1; o = [0, 0, 7, 0][k] if (b + k) % 3 else 12
                    if on and E > .3: B['str'].put(play('celspic', root + 12 + (o if E > .5 else 0), rr=nxt()), t + k * q + hum(), (.42 if k == 0 else .28) * (.5 + .6 * E), -.35)
                    if on and E > .75: B['str'].put(play('vlnspic', deg(c + [0, 2, 4, 2][k], 2), rr=nxt()), t + k * q + hum(), .26 * E, .4)
                if bb % 2 == 0 and E > .4: B['low'].put(play('bspic', root if root < 41 else root - 12), t, .5 * E)
                if E > .3 and (bb == 0 or (E > .7 and bb == 2)): B['drums'].put(hit('bd_2' if bb else 'bd_1'), t + hum(), .75 * E); kicks.append(t)
                if E > .7:
                    for k, v in ((0, .5), (3, .32), (6, .42)) if bb % 2 == 0 else ((2, .36), (3, .3), (5, .4)): B['drums'].put(hit('tom_1' if k % 2 else 'tom_2', r=.62 if k % 4 else .52), t + k * q / 1.0 * (1 if k < 4 else 1) , v * E, R.uniform(-.4, .4))
                    if bb in (1, 3): B['drums'].put(hit('clap_1', r=.8), t, .16 * E); B['drums'].put(hit('snare_1', r=.8), t, .26 * E)
                if bb == 0:
                    L = min(4 * dt, g[-1] - t)
                    if E > .25: [B['pad'].put(play('celsus', m - (12 if i == 0 else 0), L, .35, .5), t, .22 + .1 * E, (-.4, .1, .4)[i]) for i, m in enumerate(tri[:2] if E < .5 else tri)]
                    if E > .8: [B['pad'].put(choir(m + 12, L), t, .20, (-.5, 0, .5)[i]) for i, m in enumerate(tri)]; [B['brass'].put(play('horn', m, L, .06, .4), t, .30 * E, (.3, -.2, .1)[i]) for i, m in enumerate(tri)]
                for j, d in enumerate(mot):
                    if d is not None and (E > .8 or role == 'hook'): L = dt * .9; B['brass' if E > .8 else 'str'].put(play('horn' if E > .8 else 'vlnsus', deg(d, 2 if E <= .8 else 1) + (12 if E > .8 and key < 36 else 0), L, .03, .25), t + j * dt / 2, .42 if E > .8 else .22, .15); E > .8 and B['str'].put(play('vlnsus', deg(d, 2), L, .03, .25), t + j * dt / 2, .3, -.2)
            elif G == 'phonk':
                if bb in (0, 2) or (bb == 3 and R.random() < .5): B['drums'].put(kick(), t, .95); kicks.append(t)
                if E > .5 and bb == 1: B['drums'].put(kick(.8), t + 2 * q, .8); kicks.append(t + 2 * q)
                if bb in (1, 3) and E > .3: B['drums'].put(hit('clap_2'), t, .42); B['drums'].put(hit('snare_1', r=1.1), t, .3)
                for k in range(4): B['drums'].put(hit('hat_1' if k % 2 else 'hat_2', r=1.15, d=.09), t + k * q, (.20 if k == 2 else .11) * (.4 + .6 * E), .25)
                if bb in (0, 2) and E > .4: B['low'].put(e808(root if root < 40 else root - 12, dt * 1.8, deg(pr[(bar + 1) % len(pr)]) if bb == 2 else None, 4.2), t, .62 * E)
                for j, d in enumerate(mot):
                    if d is not None and (E > .3 or bb < 2): B['keys'].put(cowbell(deg(d, 3)), t + j * dt / 2, .34 * (.5 + .5 * E), -.12); E > .8 and B['keys'].put(cowbell(deg(d, 4)), t + j * dt / 2, .13, .3)
                if bb == 0: L = min(4 * dt, g[-1] - t); [B['pad'].put(choir(m, L, .2, .4, 1), t, .16 + .08 * E, (-.5, 0, .5)[i]) for i, m in enumerate(tri)]
            elif G == 'trap':
                if bb == 0 or (E > .6 and bb == 2 and R.random() < .4): B['drums'].put(kick(), t, .9); kicks.append(t); B['low'].put(e808(root if root < 40 else root - 12, dt * 2.6, None, 2.8), t, .7 * (.4 + .6 * E))
                if E > .5 and bb == 1: B['drums'].put(kick(.8), t + 3 * q, .75); kicks.append(t + 3 * q); B['low'].put(e808((root if root < 40 else root - 12), dt * .9, root - 5, 2.8), t + 3 * q, .5 * E)
                if bb == 2 and E > .3: B['drums'].put(hit('clap_1'), t, .5); B['drums'].put(hit('snare_2', r=1.2), t, .32)
                m = 2 if E < .5 else 4; roll = E > .6 and bb == 3 and bar % 2; m = 8 if roll else m
                for k in range(m): B['drums'].put(hit('hat_1', r=1.25 + (.03 * k if roll else 0), d=.07), t + k * dt / m, .17 * (1 if k % 2 == 0 else .6) * (.4 + .6 * E), .2)
                for j, d in enumerate(mot):
                    if d is not None: B['keys'].put(play('pno', deg(d, 2), dt * 1.5, 0, .5), t + j * dt / 2, .42, -.1); E > .7 and B['keys'].put(play('glock', deg(d, 4)), t + j * dt / 2, .10, .4)
                if bb == 0: L = min(4 * dt, g[-1] - t); [B['pad'].put(play('vlntrem' if E < .6 else 'vlnsus', m + 12, L, .3, .5), t, .13 + .08 * E, (-.5, .2, .5)[i]) for i, m in enumerate(tri)]
            elif G == 'suspense':
                for k in (0, 2): B['drums'].put(hit('hat_2', r=1.5, d=.04), t + k * q, .20 if k == 0 else .11, -.3 if k else .3)
                if bb in (0, 1) and bb < (2 if E < .6 else 1) or (E > .6 and bb % 2 == 0): B['drums'].put(hit('bd_2', r=.9), t + (0 if bb == 0 else -q * .4), .5 if bb == 0 else .32); kicks.append(t)
                if E > .35 or bb % 2 == 0: B['low'].put(play('bspic', root if root < 41 else root - 12), t, .5); E > .55 and B['str'].put(play('celspic', root + 12 + (7 if bb % 2 else 0), rr=nxt()), t + 2 * q, .36, -.3)
                if E > .7:
                    for k in range(4): B['str'].put(play('celspic', root + 12 + [0, 12, 7, 12][k], rr=nxt()), t + k * q + hum(), .3 * E, .3)
                    if bb in (1, 3): B['drums'].put(hit('clap_3', r=.9), t, .2 * E)
                for j, d in enumerate(mot):
                    if d is not None and (bar % 2 == 0 or E > .7): B['keys'].put(play('pno', deg(d, 2), dt * 2, 0, .8), t + j * dt / 2, .5, .1)
                if bb == 0: L = min(4 * dt, g[-1] - t); [B['pad'].put(play('vlntrem', m + 12, L, .5, .6), t, .10 + .10 * E, (-.5, .5)[i % 2]) for i, m in enumerate(tri[:2])]; B['pad'].put(play('celsus', root + 12, L, .4, .6), t, .3)
            elif G == 'wonder':
                arp = [0, 4, 7, 9, 11, 9, 7, 4]
                for k in range(2 if E < .6 else 4): d = c + [0, 2, 4, 7][(bb * (1 if E >= .6 else 2) + k) % 4]; B['keys'].put(play('pno', deg(d, 2), dt * 2, 0, .8), t + k * dt / (2 if E < .6 else 4) + hum(), .34 * (.7 + .4 * E), .15 * (-1) ** k)
                if bb == 0: L = min(4 * dt, g[-1] - t); [B['pad'].put(play('celsus' if i == 0 else 'vlnsus', m if i == 0 else m + 12, L, .6, .8), t, .16 + .22 * E, (-.4, .1, .5)[i]) for i, m in enumerate(tri)]; B['keys'].put(play('pno', root if root > 35 else root + 12, L, 0, .8), t, .45); E > .8 and [B['brass'].put(play('horn', m, L, .2, .6), t, .22, -.2) for m in tri[:2]]
                if E > .55: bb % 2 == 0 and (B['drums'].put(hit('bd_2'), t, .5 * E), kicks.append(t)); [B['drums'].put(hit('shk_1' if k % 2 else 'shk_2'), t + k * q, .16 * E, .4) for k in range(4)]; bb % 2 and B['drums'].put(hit('clap_3', r=.8), t, .16 * E)
                for j, d in enumerate(mot):
                    if d is not None and E > .5: B['str'].put(play('vlnsus', deg(d, 3), dt * .95, .05, .3), t + j * dt / 2, .3 * E, -.15); E > .8 and B['keys'].put(play('glock', deg(d, 4)), t + j * dt / 2, .12, .4)
                if bb == 0 and bar % 2 == 0: B['keys'].put(play('harp', deg(c, 2)), t, .3, -.4)
            elif G == 'pulse':
                if E > .3: B['drums'].put(kick(), t, .8); kicks.append(t)
                if bb in (1, 3) and E > .5: B['drums'].put(hit('snare_1', r=.85), t, .36); B['drums'].put(hit('clap_1'), t, .3)
                E > .4 and B['drums'].put(hit('hato_1', r=1.2, d=.16), t + 2 * q, .15 * E, .2)
                for k in range(4): u = (b * 4 + k) / max(1, n * 4); B['low'].put(filt(saw(hz(root if root > 32 else root + 12), q * .95, 260 + 1500 * E * (u if not half else 1), det=.004, seed=k), hi=5000) [:int(q * .9 * SR)] * env(int(q * .9 * SR), .003, .03), t + k * q, .30)
                for k in range(4 if E > .5 else 2): d = c + [0, 4, 2, 7][(k + bb) % 4]; x = saw(hz(deg(d, 3)), .22, 700 + 3800 * E, det=.005, seed=k); B['keys'].put(x * np.exp(-11 * T(.22))[:len(x)], t + k * dt / (4 if E > .5 else 2), .12, .5 * (-1) ** k)
                if bb == 0: L = min(4 * dt, g[-1] - t); [B['pad'].put(saw(hz(m), L + .3, 500 + 1500 * E, det=.007, seed=i)[:int((L + .29) * SR)] * env(int((L + .29) * SR), .15, .3), t, .075, (-.6, 0, .6)[i]) for i, m in enumerate(tri)]
            else:                                      # chill: a bed for long videos, never asks for attention
                if bb == 0: L = min(4 * dt, g[-1] - t); [B['keys'].put(filt(play('pno', m + 12, L, 0, .6), hi=2600), t + .02 * i, .32, (-.3, 0, .3)[i]) for i, m in enumerate(tri)]; B['pad'].put(play('celsus', root + 12, L, .6, .8), t, .22); B['low'].put(boom(min(1.2, L), 90, hz(root if root > 32 else root + 12), 12, 2.0, 1.3), t, .5)
                if E > .3: bb in (0, 2) and (B['drums'].put(filt(kick(.7), hi=1800), t + (q if bb == 2 else 0), .5), kicks.append(t)); bb in (1, 3) and B['drums'].put(filt(stereo(hit('snare_1', r=.8)), hi=3500), t, .22); [B['drums'].put(hit('hat_1', d=.05), t + k * dt / 2 + (.02 if k else 0), .07, .3) for k in (0, 1)]
                for j, d in enumerate(mot):
                    if d is not None and bar % 2: B['keys'].put(filt(play('pno', deg(d, 3), dt * 2, 0, .8), hi=3000), t + j * dt / 2 + .015, .22, .2)
            if last and nx is None: B['keys' if G in ('wonder', 'chill') else 'drums'].put(hit('timp_2', r=2 ** ((key % 12 - 5) / 12)), t, .4)
    # ---------- mix ----------
    N = len(B['drums'].x); side = np.ones(N); t = np.arange(N) / SR
    for k in kicks: i = int(k * SR); m = min(N - i, int(.3 * SR)); side[i:i + m] = np.minimum(side[i:i + m], 1 - .55 * np.exp(-13 * np.arange(m) / SR) * np.minimum(1, np.arange(m) / 90))
    amt = dict(phonk=1, trap=.7, pulse=1, chill=.5).get(G, .35); sc_ = (1 - amt * (1 - side))[:, None]; dry = np.zeros((N, 2)); wet = np.zeros((N, 2)); send = dict(drums=.14, low=0, str=.30, brass=.34, keys=.26, pad=.3, fx=.22)
    for k, b in B.items():
        x = b.x
        if k == 'low': x = np.repeat(filt(sat(x.mean(1) * .9, 1.5), 28)[:, None], 2, 1) * sc_
        elif k == 'drums': x = sat(filt(x, 28) * 1.15, 1.25)
        else: x = filt(x, 170 if k in ('keys', 'str', 'fx') else 95) * (sc_ if k in ('pad', 'keys') else 1)
        dry += x; wet += x * send[k]
    x = dry + filt(room(wet, dict(epic=2.4, suspense=2.6, wonder=2.4).get(G, 1.3))[:N], 200) * .9
    if any(s.get('role') == 'problem' for s in S):       # the problem sounds muffled, as if behind a door; the turn opens it
        lo = filt(x, hi=1100, order=2); w = np.zeros(N)
        for s, g in zip(S, grid):
            if s.get('role') == 'problem' and float(s.get('energy', .35)) < .6: a, b = int(g[0] * SR), int(g[-1] * SR); w[a:b] = np.linspace(.75, .35, b - a)
        w = np.convolve(w[::64], np.ones(40) / 40, 'same').repeat(64)[:N]; w = np.pad(w, (0, N - len(w)))[:, None]; x = x * (1 - w) + lo * w * 1.25
    # tone balance: pulled towards the balance of released music, measured on real reels
    want = dict(phonk=(.58, .23, .13, .045, .015), trap=(.56, .25, .13, .045, .015), pulse=(.48, .28, .16, .06, .02), epic=(.42, .30, .20, .06, .02), wonder=(.28, .38, .25, .07, .02), suspense=(.36, .36, .21, .055, .015)).get(G, (.34, .42, .19, .04, .01)); F = np.fft.rfft(x, axis=0); fq = np.fft.rfftfreq(N, 1 / SR); pw = (np.abs(F) ** 2).sum(1); ed = (24, 120, 500, 2000, 6000, 16000); sh = np.array([pw[(fq >= a) & (fq < b)].sum() for a, b in zip(ed, ed[1:])]); gn = np.clip(np.sqrt(np.array(want) / (sh / sh.sum())), .35, 3.2); F *= np.interp(np.log(np.maximum(fq, 20)), np.log([60, 250, 1000, 3500, 9500]), gn)[:, None]; x = np.fft.irfft(F, N, axis=0)
    m = np.ones(N)
    for a, b in mute: i, j = max(0, int(a * SR)), int(b * SR); f = int(.045 * SR); m[i:j] = 0; m[max(0, i - f):i] *= np.linspace(1, 0, i - max(0, i - f)); m[j - 40:j] = np.linspace(0, 1, 40)
    x = x * m[:, None]; x = x[:int(D * SR)]; x = x * (db(-16) / db(lufs(x))); x = limit(sat(x, 1.1), .8); k = int(.5 * SR); x[-k:] *= (np.cos(np.linspace(0, np.pi / 2, k)) ** .8)[:, None]
    return x, dict(bpm=round(float(bpm), 1), key=key, beats=[round(float(v), 3) for g in grid for v in g[:-1]], bars=[round(float(v), 3) for g in grid for v in g[:-1:4]], silences=[[round(a, 3), round(b, 3)] for a, b in mute])

if __name__ == '__main__':
    p = json.load(open(sys.argv[1])); x, info = compose(p); sf.write(sys.argv[2], x, SR, subtype='PCM_16'); print(json.dumps({k: info[k] for k in ('bpm', 'key', 'silences')}))
