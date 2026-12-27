"""Helsinki x Berlin, everything around the drops: the city as an instrument, drums made of things, two languages, and bridges between tempos."""
from hxb_kits import *
SH = []      # (folder, name, kind, key, bpm, beats, function). kind: shot | loop | to (ends on the downbeat) | from (starts on it)
def S_(folder, name, kind='shot', key='', bpm=0, beats=0):
    def d(fn): SH.append((folder, name, kind, key, bpm, beats, fn)); return fn
    return d
def reg(folder, name, fn, kind='shot', key='', bpm=0, beats=0): SH.append((folder, name, kind, key, bpm, beats, fn))
KEYS = dict(E=28, F=29, G=31, A=33); MIN = (0, 2, 3, 5, 7, 8, 10)
def deg(i): return 12 * (i // 7) + MIN[i % 7]
def L_(beats, bpm): return 2 * int(round(beats * 60 / bpm * OUT))
def fit(x, n): x = st(x)[:n]; return np.concatenate([x, np.zeros((n - len(x), 2))])
def place(n, *ev, tail=0.):
    """Put (seconds, sound, gain) on an empty tape of n samples."""
    y = np.zeros((n + N(max(tail, 0.)), 2))
    for t, x, g in ev: a = N(t); x = st(x); b = max(0, -a); a = max(0, a); x = x[b:b + max(0, len(y) - a)]; y[a:a + len(x)] += x * g
    return y
def endfade(x, ms=4): return x * ar(len(x), .0002, ms / 1000)[:, None]
def climb(n): return np.arange(n) / n


def polish(x, kind, folder):
    """The last look at a sound: no dead air, sides below the middle, and peaks that do not cost loudness."""
    x = st(x)
    if 'Kick' not in folder: x = narrow(x, .7)
    x = hp(x, 22, 1) if kind != 'loop' else x - x.mean(0)
    x = tame(norm(x), 9 if kind in ('from', 'to') else 13 if 'Drums' in folder else 11)
    if kind in ('shot', 'from'):
        e = np.abs(x).max(1); q = np.where(e > 10 ** (-56 / 20) * e.max())[0]; a = 0 if kind == 'from' else max(0, q[0] - N(.0005)); x = x[a:q[-1] + 1]; k = min(len(x), N(.012)); x[-k:] *= np.linspace(1, 0, k)[:, None]
    if kind == 'to': x = endfade(x)
    return x


# ================================================================== City FX
FX = '2 City FX'
def motor(root, n, bpm, octs=2, up=True, m0=0, plan=None):
    """A metro train pulling away: its inverter climbs a minor scale, one step at a time, on the grid. The rails and the air get louder with it."""
    b = 60 / bpm; T_ = n / SR; steps = 7 * octs; t = np.arange(n) / SR; beats = T_ / b
    x = (t / T_) if plan is None else plan; d = np.minimum(steps, np.floor((x ** 1.25) * (steps + 1) + 1e-9)).astype(int); q = np.floor(t / (b / 4)).astype(int); d = d[np.minimum(N(1) * 0 + (q * N(b / 4)), n - 1)] if plan is None else d
    if not up: d = steps - d
    note = np.array([deg(i) for i in range(steps + 1)])[d] + root + m0; f = _slew(hz(note), np.exp(-1 / (.004 * SR))); w = 2 * np.pi * np.cumsum(f) / SR; sp = climb(n) if up else 1 - climb(n); lo = w / 8
    a = np.sign(np.sin(w) - .6 * np.sin(lo)) * .55 + np.sin(2 * w + (1 + 2.2 * sp) * np.sin(lo)) + .6 * np.sin(4 * w + 1.8 * np.sin(2 * lo)) * (.3 + .7 * sp); a2 = np.sin(w * 1.003 + 1.1 * np.sin(lo * 1.01)) + .5 * np.sin(3 * w)
    y = np.stack([a + .5 * a2, a - .5 * a2], 1); y = np.stack([ladder(norm(y[:, c]), 500 + 6500 * sp ** 1.4, .3, 1.8) for c in (0, 1)], 1)
    air = bp(ns(T_), 200, 1200, 1) * .25 + bp(ns(T_), 1500, 8000, 1) * .3 * sp[:, None] ** 2; sub = st(tube(sine(np.full(n, hz(root)) * (1 + sp * .0)), 2.)) * .35
    g = np.zeros(n); jt = 0.
    k = 0
    J = np.zeros((n + N(1), 2)); jx = joint() * .55; pos = 0.
    while pos < T_: a_ = N(pos); J[a_:a_ + len(jx)] += jx[:len(J) - a_] * (.35 + .65 * pos / T_); pos += b * (2 if pos < T_ / 2 else 1) if up else b * (1 if pos < T_ / 2 else 2)
    return norm(sat(norm(y) + norm(air) * .4 * (.2 + .8 * sp[:, None]) + sub * (.4 + .6 * sp[:, None]) + J[:n] * .5, 1.8))
from hxb_core import _slew
def mk_motor(k, beats, bpm, up): 
    def f():
        n = L_(beats, bpm); x = motor(KEYS[k] + 12, n, bpm, 3 if beats > 16 else 2, up); x = verb(x, 1.6, .22, .45, 1.6)[:n] if up else verb(x, 2.5, .25, .5, 2.)[:n + N(1.5)]
        if up: return endfade(x * (.25 + .75 * climb(n) ** 1.2)[:, None])
        q = st(squeal(KEYS[k] + 60, 1.4)) * .3; return x * line(len(x) / SR, (0, 1), (.7, .7), (1, 0))[:, None] + place(len(x), (n / SR - 1.6, q, 1.))
    return f
for k, bt, bpm in (('F', 32, 128), ('G', 32, 136), ('E', 16, 142), ('A', 16, 124), ('F', 8, 138), ('A', 32, 145)): reg(FX, f'Metro Pulls Away {bt // 4} Bars', mk_motor(k, bt, bpm, True), 'to', k + 'm', bpm, bt)
for k, bt, bpm in (('G', 8, 136), ('E', 16, 126), ('A', 8, 130), ('F', 4, 128)): reg(FX, f'Metro Pulls In {bt} Beats', mk_motor(k, bt, bpm, False), 'from', k + 'm', bpm, bt)
def mk_brake(k, ch):
    """The chord is sucked in backwards under the brake dust, the train stops, the doors let the air out, and the chord stands there."""
    def f():
        r = KEYS[k] + 36; d = 2 * 60 / 130; c = norm(sum(fit(aurora(r + s, 1.3, .9), N(1.65)) for s in ch)); dust = norm(bp(ns(d), 1800, 8500, 1) * (.35 + .65 * np.abs(wander(d, 41)))[:, None]) * (u_(d) ** .8)[:, None]; pull = swell(c[:N(.5)], d)
        return verb(lay(pull * .5 + dust * .4, np.concatenate([np.zeros((N(d), 2)), lay(c * .8, loyly(1.1) * .35, thud(70, .3) * .6, sat(metal(230, .5, .4, 24, 7., 3), 2.) * .18)])), 2.6, .3, .4, 1.8)
    return f
for k, ch, nm in (('A', (0, 3, 7, 14), 'Am9'), ('G', (0, 3, 7, 10), 'Gm7'), ('E', (0, 7, 10, 15), 'Em7'), ('F', (0, 3, 7, 14), 'Fm9')): reg(FX, 'Brakes Into Chord', mk_brake(k, ch), 'shot', nm)
def mk_doors(k, bpm, city):
    def f():
        b = 60 / bpm; n = L_(4, bpm); m = KEYS[k] + 60; bp_ = lambda s, g=1.: (st(sat(sine(np.full(N(.075), hz(m + s))) + .5 * sine(np.full(N(.075), hz(m + s) * 2.01)) + .25 * pulse(np.full(N(.075), hz(m + s)), .5), 2.2) * ar(N(.075), .002, .02)) * g)
        ev = [(i * b / 2, bp_((7, 3, 0)[i % 3] if city == 'hel' else (0, 0, 1)[i % 3]), .7 + .05 * i) for i in range(6)] + [(3 * b + i * b / 6, bp_(12 if city == 'hel' else 0), .8 + .05 * i) for i in range(4)] + [(3 * b + 4 * b / 6 - .05, norm(lay(thud(85, .25), can(.12) * .5, st(whoosh(.18, 900, 5000)) * .5 if False else hp(ns(.12), 1500) * dec(.12, .08)[:, None] * .5)), 1.)]
        y = place(n, *ev); y = lay(verb(y, .9, .3, .45, 1.4)[:n], fit(swell(clap(.3, 'ber'), 60 / bpm * 2), 1) * 0); return endfade(y)
    return f
for k, bpm, c in (('F', 128, 'hel'), ('G', 136, 'ber'), ('A', 124, 'hel'), ('E', 142, 'ber')): reg(FX, 'Doors Closing Fill ' + c.upper(), mk_doors(k, bpm, c), 'to', k, bpm, 4)
def mk_cross(k, bpm):
    """A pedestrian crossing: slow ticks while the light is red, fast ticks when it turns green, and everybody runs."""
    def f():
        b = 60 / bpm; n = L_(32, bpm); r = KEYS[k]; tick = lambda s, g: norm(lay(timber(hz(r + 48 + s), 9, ms=.4, d=.09, hard=1.) * .9, drip(hz(r + 60 + s), .05) * .3)) * g; ev = []; u = climb(n)
        for i in range(16): ev.append((i * b, tick(0, .7), .8)); ev.append((i * b + .09, tick(0, .2), .5))
        for i in range(16, 24): ev += [(i * b + j * b / 2, tick(0, .7), .85) for j in (0, 1)]
        for i in range(24, 31): ev += [(i * b + j * b / 4, tick((0, 0, 3, 3, 7, 7, 12)[i - 24], .8 + .2 * (j == 0)), .9) for j in range(4)]
        ev += [((28 + j / 8) * b, clap(.16, 'hel') if j % 2 else snare(.12, 57), .2 + .5 * j / 24) for j in range(24)]
        y = place(n, *ev); y = lay(y * .9, cverb(y, 1.2, .2)[:n] * .3); nb = np.stack([ladder(ns(n / SR)[:, c], 300 * 2 ** (5 * u ** 1.6), .45, 1.) for c in (0, 1)], 1); tone = st(pulse(np.full(n, hz(r + 24)), .3) + saw(np.full(n, hz(r + 36)))); tone = np.stack([ladder(tone[:, c], 200 * 2 ** (5 * u ** 2), .5, 2.) for c in (0, 1)], 1)
        y = y + norm(nb) * .35 * (u ** 2)[:, None] + norm(tone) * .4 * (u ** 1.7)[:, None] * (1 - .55 * (np.arange(n) / SR / b * 4 % 1))[:, None]; g = np.ones(n); g[N(31 * b):] = 0; y = y * smooth(g, 3)[:, None]
        go = place(n, (31 * b, sat(st(sum(sine(np.full(N(b * .45), hz(r + 60 + s))) for s in (0, 7, 12)) * ar(N(b * .45), .002, .04)), 1.6), .55)); return endfade(sat(norm(y) + verb(go, .8, .3)[:n] * .8, 1.3))
    return f
for k, bpm in (('F', 128), ('G', 136), ('A', 124), ('E', 142)): reg(FX, 'Green Light Buildup 8 Bars', mk_cross(k, bpm), 'to', k + 'm', bpm, 32)
def mk_horn(k):
    def f():
        d = 3.6; n = N(d); r = KEYS[k]; u = climb(n); y = 0
        for i, (s, a) in enumerate(((0, 1.), (7, .55), (12, .7), (.12, .6))): f_ = hz(r + s) * (1 + .002 * wander(d, 4)) * 2 ** (-.5 * np.exp(-T(d) / .12) / 12); y = y + pan(saw(f_) + .6 * pulse(f_, .3), (0, .4, -.4, 0)[i]) * a
        e = line(d, (0, 0), (.05, 1), (.55, .9), (.62, 0), (1, 0)); y = np.stack([ladder(norm(y)[:, c], 300 + 2400 * e ** 2, .15, 2.5) for c in (0, 1)], 1); y = norm(sat(y, 3.)) * e[:, None] + .1 * bp(ns(d), 300, 2500, 1) * e[:, None]
        t0 = .6 * d; m = N(d - t0); t = np.arange(m) / SR; dr = tube(sine(hz(r + 12) * 2 ** (-(12 + 7 * (1 - np.exp(-t / .9))) * (1 - np.exp(-t / .25)) / 12)), 2.6) * np.exp(-t / .7); z = verb(lp(y, 3500, 1), 4.5, .35, .6, 2.6); return lay(z, place(n, (t0, st(dr * ar(m, .001, .1)), .75), (t0, st(thud(55, .5)), .4)))
    return f
for k in 'EFGA': reg(FX, 'Ferry Horn Bass Drop', mk_horn(k), 'from', k)
def mk_tram(m, n_, city): return lambda: verb(place(N(1.6), *[(i * .125 + (.006 if i % 2 else 0), norm(sat(strike([hz(m) * r for r in (1, 2.02, 2.41, 3.0, 4.5, 5.3)], [.5, .4, .35, .25, .15, .1], [1, .6, .5, .4, .3, .2], .8, .3, 2500, 14000, .4), 1.4 if city == 'hel' else 3.)), 1. - .12 * i) for i in range(n_)]), 1.6, .25, .35, 1.4)
reg(FX, 'Tram Bell HEL', mk_tram(81, 2, 'hel'), 'shot', 'A'); reg(FX, 'Tram Bell BER', mk_tram(79, 4, 'ber'), 'shot', 'G')
def mk_ice(sz, sd):
    def f(): dsp.reseed(sd); d = 1.2 * sz; return verb(lay(place(N(d), (0, norm(splinter(.5, 90)) if False else stone(420 / sz, 1.6 * sz), 1.), (0, tom(29, .7 * sz), .9), (.004, disperse(hit(1., 300, 15000), 6. * sz, .5), .7), (.05, crackle(d * .8, 90, 1500, 14000) * dec(d * .8, d)[:, None] if False else norm(st(crackle(d * .8, 90, 1500, 14000))) * dec(d * .8, d)[:, None], .5), (.02, metal(2600, d * .7, d * .6, 30, 5., sd % 9), .25))), 2.6 * sz, .35, .3, 2.)
    return f
for nm, sz, sd in (('Ice Breaker Hit', 1.4, 3), ('Harbour Ice Cracks', 1., 11), ('Ice Sheet Drops', 2., 23)): reg(FX, nm, mk_ice(sz, sd), 'from')
def hum(n, f, bright): w = 2 * np.pi * np.cumsum(f) / SR; return st(sum(np.sin(w * h) * a for h, a in ((1, .7), (2, 1.), (3, .5), (4, .6), (6, .35), (8, .2), (12, .12)))) + bright * hp(st(np.sign(np.sin(w * 2)) * .3), 1800)
def f_cut(sz=1.):
    d = 2.4 * sz; n = N(d); u = climb(n); f = 49. * np.where(u < .12, 1., np.exp(-np.clip(u - .12, 0, 1) * 3.2)); y = norm(sat(hum(n, f, .5) + .6 * sum(aurora(55 + s, d - .4, .8)[:n] * 0 if False else 0 for s in (0,)), 2.)); ch = norm(sum(supersaw(hz(43 + s) * f / 49, 5, .15) for s in (0, 7, 12, 15))); y = y * .6 + ch * .5; y = np.stack([ladder(y[:, c], 40 + 7000 * np.exp(-np.clip(u - .1, 0, 1) * 7), .3, 1.5) for c in (0, 1)], 1); return verb(place(n, (0, y * line(d, (0, 1), (.6, .5), (1, 0))[:, None], 1.), (.12 * d, lay(can(.1), thud(60, .4), zap(55, .3) * .4), .9)), 2.2, .3, .55, 1.8)
def f_up(k, beats, bpm):
    def f():
        n = L_(beats, bpm); d = n / SR; u = climb(n); r = KEYS[k]; fl = np.zeros(n); t = 0.
        while t < d * .72: a = N(t); w = N(rn(.01, .07)); fl[a:a + w] = rn(.3, 1.); t += rn(.05, .3) * (1.2 - t / d)
        fl = np.maximum(smooth(fl, 1.5), (u > .72) * 1.); y = norm(hum(n, np.full(n, 49. if k == 'G' else hz(r)), .8)) * (.4 + .6 * u)[:, None] + norm(sum(supersaw(np.full(n, hz(r + 24 + s)), 7, .15) for s in (0, 7, 12, 15, 19))) * (u ** 1.5)[:, None]; y = np.stack([ladder(y[:, c], 200 + 9000 * u ** 2, .3, 1.5) for c in (0, 1)], 1); return endfade(verb(norm(y) * fl[:, None], 1.2, .25, .4, 1.5)[:n] * (.3 + .7 * u)[:, None])
    return f
reg(FX, 'Power Cut Short', lambda: f_cut(.7), 'from', 'G'); reg(FX, 'Power Cut Long', lambda: f_cut(1.8), 'from', 'G')
reg(FX, 'Power Back On 1 Bar', f_up('G', 4, 136), 'to', 'Gm', 136, 4); reg(FX, 'Power Back On 2 Bars', f_up('F', 8, 128), 'to', 'Fm', 128, 8); reg(FX, 'Power Back On 4 Bars', f_up('A', 16, 124), 'to', 'Am', 124, 16)
def mk_pass(d, sp, k):
    def f():
        n = N(d); u = climb(n) * 2 - 1; g = 1 / (1 + (u * sp) ** 2); p = np.tanh(u * 2.4) * .85; dop = 2 ** (-1.6 * np.tanh(u * 4) / 12); r = KEYS[k]; a = bp(noise(d), 90, 500, 1) * .7 + bp(noise(d), 900, 6000, 1) * .4 * g; mt = np.stack([a, a], 1); h = saw(hz(r + 24) * dop) + saw(hz(r + 31) * dop) + .6 * np.sin(2 * np.pi * np.cumsum(hz(r + 48) * dop) / SR); y = .7 * norm(a) + .6 * norm(bp(h, 150, 5000, 1)); y = pan(y, p) * (g ** 1.4)[:, None]; J = np.zeros((n + N(1), 2)); t = 0.
        while t < d - .3: jn = joint()[:, 0]; J[N(t):N(t) + len(jn)] += pan(jn, float(np.tanh((2 * t / d - 1) * 2.4) * .8)) * g[N(t)] ** 1.5; t += (.42, .95)[int(t * 10) % 2]
        return verb(sat(norm(y) * .7 + J[:n] * 1.3, 2.), 1.6, .2, .5, 1.6)
    return f
for nm, d, sp, k in (('Night Train Passes', 5., 3., 'F'), ('Ring Line Passes', 2.4, 2.6, 'G'), ('Through The Tunnel', 1.1, 2., 'A')): reg(FX, nm, mk_pass(d, sp, k), 'shot', k)
def shep(n, root, up=True, step=None, voices=8):
    """The staircase that never ends: while one octave fades out at the top, another fades in at the bottom."""
    T_ = n / SR; y = np.zeros((n, 2)); ph = 0.; q = np.arange(n) / n
    pos = q if step is None else np.array([deg(i) for i in range(8)])[np.floor(q * 7).astype(int)] / 12.
    if step is not None: sub_ = np.array([deg(i) for i in range(8)]); i = np.floor(q * step).astype(int); base = i * 7 // step; ar_ = np.array([0, 2, 4, 2])[i % 4]; pos = np.array([deg(int(a)) for a in range(16)])[base + ar_] / 12.; env_ = q
    else: base = None
    if not up: pos = 1 - pos
    for k in range(voices):
        o = k + pos; f = hz(root) * 2 ** o; lv = np.exp(-.5 * ((k + (q if up else 1 - q) - voices / 2 + .3) / 1.35) ** 2)
        if step is None: c = np.cumsum(f) / SR; w = ph + c; 
        else: w = np.cumsum(_slew(f, np.exp(-1 / (.002 * SR)))) / SR
        s = sum(np.sin(2 * np.pi * h * w + h) / h ** .8 for h in range(1, 7 if step is None else 4)); y += pan(s * lv, .55 * np.sin(k * 2.1) if step else 0.)
        if step is None: ph = (ph + c[-1]) if up else ph
    return y
def mk_shep(up, bpm, beats, k):
    def f():
        n = L_(beats, bpm); y = shep(n, KEYS[k] - 12, up); 
        if not up: y = shep(n, KEYS[k] - 12, True)[::-1].copy()
        nz = 0
        q = np.arange(n) / n; X = np.fft.rfft(ns(n / SR)[:n], axis=0); base = np.fft.irfft(X, n, axis=0)
        for j in range(5): p = (q + j) / 5 if up else 1 - (q + j) / 5; nz = nz + np.stack([circ(lambda z: z, np.roll(base[:, c], j * 7777)) for c in (0, 1)], 1) * 0 + np.stack([svf(np.roll(base[:, c], j * 7777), 200 * 2 ** (6 * p), 2.2, 'bp') for c in (0, 1)], 1) * (np.sin(np.pi * p) ** 2)[:, None]
        g = smooth(1 - .5 * (np.arange(n) / SR / (15 / bpm) % 1), 2.); return sat(norm(y) * g[:, None] + .35 * norm(nz), 2.2)
    return f
def mk_stairs(k, bpm):
    def f():
        n = L_(16, bpm); y = shep(n, KEYS[k] - 12, True, 56 if False else 64 // 1 * 1); t = np.arange(n) / SR; g = np.exp(-(t % (15 / bpm)) / .07) ; y = norm(y) * smooth((.25 + .75 * g) * (t % (15 / bpm) < 15 / bpm - .006), 1.)[:, None]; return cverb(cecho(sat(y, 2.), 45 / bpm, .45, 6, .3), 2., .25)
    return f
for nm, up, bpm, bt, k in (('Endless Up 4 Bars', True, 136, 16, 'G'), ('Endless Up 8 Bars', True, 128, 32, 'F')): reg(FX, nm, mk_shep(up, bpm, bt, k), 'loop', '', bpm, bt)
for k, bpm in (('E', 142), ('F', 138), ('G', 130), ('A', 124)): reg(FX, 'Endless Stairs 4 Bars', mk_stairs(k, bpm), 'loop', k + 'm', bpm, 16)
def mk_imp(k, city, sz):
    def f():
        r = KEYS[k]; d = 1.5 * sz; low = np.concatenate([kick(r, .5 * sz, 'deep' if city == 'hel' else 'hard', 1.4, 1.2), np.zeros(N(.3))]); s = st(tube(sine(hz(r) * (1 + .7 * np.exp(-T(d) / .09))), 2.) * np.exp(-T(d) / (.5 * sz)))
        if city == 'hel': top = lay(disperse(hit(1., 300, 15000), 5., .5) * .6, norm(sum(glass(r + 36 + q, .4, .8) for q in (0, 7, 12, 14))) * .55, norm(splash(1. * sz)) * .4 if sz > 1 else np.zeros((9, 2)))
        else: top = lay(sat(metal(180, d, d * .8, 40, 8., 5), 3.) * .5, norm(sat(verb(clap(.3, 'ber'), 1.2, .8, .6, 2.), 3.)) * .6, stone(300, 1.6) * .5)
        w = verb(lay(low, top), 3.2 * sz, .45, .3 if city == 'hel' else .6, 2.4); return lay(sat(norm(w), 1.8 if city == 'hel' else 3.), s * .55)
    return f
for k, c, sz, nm in (('F', 'hel', 1.3, 'Cathedral Steps'), ('A', 'hel', .8, 'Frozen Harbour'), ('E', 'hel', 1.8, 'First Snow'), ('G', 'ber', 1.3, 'Steel Door'), ('F', 'ber', .8, 'Bunker Slam'), ('A', 'ber', 1.8, 'Turbine Hall'), ('E', 'ber', 1., 'Concrete Falls')): reg(FX, f'Impact {nm}', mk_imp(k, c, sz), 'from', k)
def mk_rise(k, bpm, beats, city):
    def f():
        n = L_(beats, bpm); d = n / SR; u = climb(n); r = KEYS[k]; b = 60 / bpm
        if city == 'hel': y = sum(supersaw(hz(r + 24 + s) * 2 ** (-(o * (1 - u) ** 1.8) / 12), 7, .1 + .1) for s, o in ((0, 12), (7, 19), (12, 7), (15, 24))); y = np.stack([ladder(norm(y)[:, c], 250 * 2 ** (5.4 * u ** 1.3), .3, 1.2) for c in (0, 1)], 1); z = freeze(glass(r + 48, 1., 1.), d) if False else hp(ns(d), 3500) * (u ** 3)[:, None] * .5; y = norm(y) + z
        else: f_ = hz(r + 12) * 2 ** (2 * u ** 1.6); y = np.stack([fm(f_ * (1 + .004 * s), 1.414, 1 + 9 * u, None, .6) for s in (1, -1)], 1); y = sat(norm(y), 4.); y = np.stack([ladder(y[:, c], 200 * 2 ** (5.2 * u), .5, 2.5) for c in (0, 1)], 1); y = norm(y) + norm(bp(ns(d), 600, 9000, 1)) * .4 * (u ** 2)[:, None]
        rate = np.where(u < .5, 1, np.where(u < .75, 2, 4)); g = 1 - (.65 * u + .15) * (np.arange(n) / SR / b * rate % 1); return endfade(verb(sat(norm(y) * g[:, None] * (u ** 1.3)[:, None], 1.6), 1.5, .2, .35, 1.5)[:n])
    return f
for nm, k, bpm, bt, c in (('Aurora Opens 4 Bars', 'A', 124, 16, 'hel'), ('White Night 8 Bars', 'G', 130, 32, 'hel'), ('Midnight Sun 2 Bars', 'F', 128, 8, 'hel'), ('Turbine 4 Bars', 'G', 136, 16, 'ber'), ('Pressure 8 Bars', 'F', 138, 32, 'ber'), ('Smoke Machine 2 Bars', 'E', 142, 8, 'ber'), ('Alarm Wire 1 Bar', 'A', 145, 4, 'ber')): reg(FX, 'Riser ' + nm, mk_rise(k, bpm, bt, c), 'to', k + 'm', bpm, bt)
def mk_fall(k, d, city):
    def f():
        n = N(d); u = climb(n); r = KEYS[k]; f_ = hz(r + 36) * 2 ** (-3 * u ** .7); y = sum(supersaw(f_ * 2 ** (q / 12), 5, .3) for q in (0, 7, 15)) + 1.2 * ns(d) if city == 'hel' else st(sat(fm(f_, 1.414, 7 * (1 - u) + .3, None, .4), 3.)); y = np.stack([ladder(norm(y)[:, c], 9000 * 2 ** (-6 * u), .35, 1.5) for c in (0, 1)], 1); z = norm(steam(d, np.exp(-u * 4), 4200, .5)); return verb(norm(y) * ((1 - u) ** 1.2)[:, None] + z * .5, 2.4, .35, .45, 2.)
    return f
for nm, k, d, c in (('Snow Slides Off', 'A', 3.6, 'hel'), ('Lights Go Down', 'F', 1.8, 'hel'), ('Lift Shaft', 'G', 2.8, 'ber'), ('Pressure Drops', 'E', 1.4, 'ber')): reg(FX, 'Fall ' + nm, mk_fall(k, d, c), 'from', k)


# ================================================================== Tempo bridges
BR = '3 Tempo Bridges'; LINE = [('Kallio', 128, 'F'), ('Merikaapeli', 124, 'A'), ('Nachtlinie', 136, 'G'), ('Wedding', 142, 'E'), ('Betoni', 138, 'F'), ('Rauch', 145, 'A'), ('Loyly', 126, 'E'), ('Morgen', 130, 'G')]
def tmap(b0, b1, beats): return lambda b: (60 * np.asarray(b, float) / b0) if b0 == b1 else 60 * beats / (b1 - b0) * np.log((b0 + (b1 - b0) * np.asarray(b, float) / beats) / b0)
def bridge(b0, b1, k0, k1, city, beats=32, drums=True, seed=1):
    """Eight bars whose tempo slides in a straight line from one record to the next. The motor climbs from the old key to the new one; the last bar is counted down in the language of the city ahead."""
    dsp.reseed(seed); tm = tmap(b0, b1, beats); n = 2 * int(round(float(tm(beats)) * OUT)); t = np.arange(n) / SR; tab = np.linspace(0, beats, 4001); bt = np.interp(t, tm(tab), tab); u = bt / beats; r0, r1 = KEYS[k0], KEYS[k1]; at = lambda b: float(tm(b)); ev = []; hc = 'hel' if city == 'hel' else 'ber'
    K0 = kick(r0, .36, hc, 1.1, 1.3); K1 = kick(r1, .36, hc, 1.1, 1.3)
    if drums:
        ev += [(at(i), K0 if i < 16 else K1, 1.) for i in range(28)]; ev += [(at(i + .5), hat(.16, hc, True), .32) for i in range(8, 28)]; ev += [(at(i / 4), hat(.04, hc), .13 + .12 * (i % 4 == 2)) for i in range(32, 112)]; ev += [(at(i), clap(.25, hc), .55) for i in range(17, 28, 2)]
    kd = place(n, *ev); roll = [(at(24 + i / 4), snare(.13, 55 + i // 4, hc), .08 + .5 * (i / 28) ** 1.6) for i in range(28)] + [(at(31 + i / 8), snare(.08, 62, hc), .3 + .04 * i) for i in range(6)]
    steps = 14 + (r1 - r0) // 12 * 7; root = r0 + 12; ds = np.minimum(np.floor(np.floor(bt * 2) / 2 / beats * 15), 14).astype(int); mix_ = np.clip((bt - 14) / 4, 0, 1) > .5; note = np.where(mix_, r1, r0) + 12 + np.array([deg(i) for i in range(16)])[ds]; f = _slew(hz(note), np.exp(-1 / (.006 * SR))); w = 2 * np.pi * np.cumsum(f) / SR; lo = w / 8
    m = np.sin(2 * w + (1 + 2 * u) * np.sin(lo)) + .6 * np.sign(np.sin(w) - .6 * np.sin(lo)) + .4 * np.sin(4 * w + 1.5 * np.sin(lo)); m2 = np.sin(w * 1.004) + .5 * np.sin(3.01 * w); m = np.stack([m + .5 * m2, m - .5 * m2], 1); m = np.stack([ladder(norm(m)[:, c], 350 + 6000 * u ** 1.5, .35, 2.) for c in (0, 1)], 1); gate_ = 1 - .75 * ((bt * 4) % 1); duck_ = 1 - (.7 * np.clip(1 - (bt % 1) * 2, 0, 1) if drums else 0) * (bt < 28)
    m = norm(m) * (gate_ * duck_ * (.35 + .65 * u))[:, None]; bs = [(at(i + o), rubber((r0 if i < 16 else r1), .13, 1.), .6) for i in range(28) for o in (.5, .75)]; nz = np.stack([ladder(ns(n / SR)[:n][:, c], 300 * 2 ** (5 * u), .3, 1.) for c in (0, 1)], 1); y = place(n, *roll) * .8 + (place(n, *bs) * duck_[:, None] if drums else 0) + m * .42 + norm(nz) * .3 * (u ** 2.5)[:, None]
    g = np.ones(n); g[N(at(31.5)):] = .0; y = (cverb(y, 1., .12) + kd) * smooth(g, 3)[:, None]
    cn = [('ff_nelja', 'ff_kolme', 'ff_kaksi', 'ff_yksi'), ('de_vier', 'de_drei', 'de_zwei', 'de_eins')][city != 'hel']; c = np.zeros((n + N(3), 2))
    for i, nm in enumerate(cn): q, on = say(nm, d=.42 if i < 3 else .36, scale=.9 if city != 'hel' else .96, shift=-4, flat=.7, tilt=2.4); a = N(at(28 + i)) - N(on); q = st(sat(norm(line_eq(st(q))), 2.4)); c[a:a + len(q)] += q
    c = c[:n]; c = c + .25 * verb(c, .8, 1., .5, 1.5)[:n]; return endfade(limit(norm(balance(norm(sat(norm(y), 1.4) + c * .55), .4, 3.)), -9.5))
for i, (a, b0, k0) in enumerate(LINE):
    b, b1, k1 = LINE[(i + 1) % 8]; ct = 'hel' if b in ('Kallio', 'Merikaapeli', 'Loyly', 'Morgen') else 'ber'
    reg(BR, f'{a} To {b}', (lambda b0=b0, b1=b1, k0=k0, k1=k1, ct=ct, i=i: bridge(b0, b1, k0, k1, ct, seed=70 + i)), 'to', f'{k0}m-{k1}m', (b0, b1), 32)
    reg(BR, f'{a} To {b} No Drums', (lambda b0=b0, b1=b1, k0=k0, k1=k1, ct=ct, i=i: bridge(b0, b1, k0, k1, ct, drums=False, seed=70 + i)), 'to', f'{k0}m-{k1}m', (b0, b1), 32)


# ================================================================== Drums
DR = '4 Drums/'
for k in 'EFGA':
    r = KEYS[k]; reg(DR + 'Kicks', 'Kick HEL Round', lambda r=r: verb(st(kick(r, .4, 'hel', 1.1, 1.5)), .25, .05, .5, .6)[:N(.45)], 'shot', k); reg(DR + 'Kicks', 'Kick BER Clipped', lambda r=r: kick(r, .42, 'ber', 1.2, 1.5), 'shot', k)
    reg(DR + 'Kicks', 'Kick X Both', lambda r=r: lay(clip(lay(hp(kick(r, .4, 'hard', 1.2, .8), 120) * .55, kick(r, .5, 'deep', 1.1, 1.3)), 1.2), hp(vihta(.12), 1500) * .1), 'shot', k)
def mk_rum(k, bpm, pat_, style): 
    def f():
        q = Kit('', 'rumble' + k, 'BER', '', bpm, k, KEYS[k], 0., 2); kd = q.drums((lambda v: kick(KEYS[k], .4, style, 1.1, 1.3), pat_, 1., 0), human=0); hits = [i for i, c in enumerate((pat_ * 8)[:32]) if c == 'x']; return limit(kd + rumble(kd, KEYS[k], bpm, q.n, 3.2, 130, 1.3, .95, .55, hits) * .42, -10)
    return f
for k, bpm, p, s_, nm in (('E', 142, 'x...', 'ber', 'Under The Tracks'), ('F', 138, 'x...', 'deep', 'Cellar Wall'), ('G', 136, 'x...', 'ber', 'Turbine Floor'), ('A', 145, 'x...', 'hard', 'Kesselhaus'), ('F', 134, 'x.....x...x...x.', 'ber', 'Broken Kasarmi'), ('G', 140, 'x...x...x..x..x.', 'hard', 'Broken Beton')): reg(DR + 'Kick And Rumble Loops', nm, mk_rum(k, bpm, p, s_), 'loop', k, bpm, 8)
for i, (nm, f) in enumerate((('HEL Snow', lambda: verb(clap(.26, 'hel'), .5, .12, .3, 1.)), ('HEL Birch', lambda: verb(lay(vihta(.22), clap(.2, 'hel') * .6), .6, .15, .4, 1.)), ('HEL Ice Hall', lambda: verb(clap(.3, 'hel'), 1.8, .3, .25, 2.)), ('BER Cellar', lambda: verb(clap(.3, 'ber'), .7, .25, .6, 1.4)), ('BER Clipped', lambda: clip(clap(.26, 'ber', 1.2), 2.2)), ('BER Tunnel', lambda: verb(clap(.3, 'ber'), 2.2, .35, .65, 2.4)), ('X Wide', lambda: lay(clap(.26, 'hel', 1.3), clap(.3, 'ber', .8) * .7, hp(stone(1800, .8, d=.1), 900) * .3)), ('X Crowd', lambda: norm(verb(sum(fit(place(N(.4), (abs(dsp.rng.normal(0, .009)), pan(clap(.12, 'hel', rn(.2, .6))[:, 0], rn(-.9, .9)), rn(.4, 1.))), N(.4)) for _ in range(14)), .8, .2, .4, 1.4))))): reg(DR + 'Claps And Snares', 'Clap ' + nm, f)
for nm, m, c, f in (('BER Plate', 55, 'ber', lambda: lay(snare(.24, 55), sat(metal(900, .2, .15, 30, 5., 3), 2.) * .25)), ('HEL Tight', 59, 'hel', lambda: snare(.16, 59, 'hel')), ('BER Rave', 57, 'ber', lambda: verb(clip(snare(.28, 57), 1.8), .5, .2, .5)), ('Rim Tram Stop', 81, 'hel', lambda: verb(st(rim(81)), .4, .15, .4, .8)), ('Rim Stairwell', 76, 'ber', lambda: verb(st(rim(76)), 1.3, .3, .5, 1.6))): reg(DR + 'Claps And Snares', ('' if nm.startswith('Rim') else 'Snare ') + nm, f)
for nm, f in (('Closed HEL Frost', lambda: hat(.05, 'hel')), ('Closed HEL Salt', lambda: lay(hat(.035, 'hel', False, 1.15), spray(.04) * .3)), ('Closed BER Wire', lambda: hat(.045, 'ber')), ('Closed BER Rust', lambda: sat(hat(.06, 'ber', False, .85), 3.)), ('Closed X', lambda: lay(hat(.045, 'hel'), hat(.03, 'ber') * .6)), ('Open HEL Breath', lambda: lay(hat(.28, 'hel', True), loyly(.28) * .3)), ('Open HEL Short', lambda: hat(.16, 'hel', True)), ('Open BER Machine', lambda: hat(.3, 'ber', True)), ('Open BER Clipped', lambda: clip(hat(.2, 'ber', True, .92), 2.)), ('Open X', lambda: lay(hat(.24, 'hel', True), hat(.22, 'ber', True) * .7)), ('Ride HEL Tin Roof', lambda: ride(1.4, 0, 3)), ('Ride BER Pressure', lambda: sat(ride(1.1, -3, 7), 3.)), ('Ride BER Long', lambda: ride(3., 2, 9)), ('Shaker HEL Gravel', lambda: shaker(.09)), ('Shaker BER Spray Can', lambda: norm(lay(shaker(.08, .8), can(.05) * .35))), ('Crash Opening Door', lambda: verb(lay(cymbal(1.8, 2.2, 11, 1.), clap(.2, 'ber') * .3), 1.6, .25, .4, 1.6))): reg(DR + 'Hats And Cymbals', nm, f)
OBJ = dict(Sauna=(('Kick Bench', lambda: lay(kick(31, .35, 'hel', .8), st(timber(150, 14, ms=2.)) * .5)), ('Clap Birch Whisk', lambda: vihta(.22)), ('Snare Ladle', lambda: lay(norm(strike([740, 1190, 2140, 3380], [.18, .14, .1, .06], [1, .7, .5, .3], .25, .6, 1500, 12000, .4)), vihta(.12) * .5)), ('Tom Bucket', lambda: lay(tom(43, .35), st(timber(196, 20, ms=1.5)) * .5)), ('Hat Steam', lambda: loyly(.09) * dec(.09, .09)[:, None]), ('Open Hat Water On Stones', lambda: loyly(.5)), ('Perc Log', lambda: st(timber(hz(62), 22, ms=.8))), ('Perc Drip', lambda: verb(st(drip(hz(86), .08)), .8, .2, .3, 1.2))),
    Spatkauf=(('Kick Fridge Door', lambda: lay(kick(29, .34, 'ber', .8), thud(120, .2) * .6)), ('Clap Coins', lambda: lay(clap(.2, 'hel') * .7, place(N(.3), *[(abs(dsp.rng.normal(0, .02)), norm(strike([hz(103) * rn(.96, 1.05) * q for q in (1, 1.52, 2.4)], [.09, .06, .04], [1, .7, .4], .14, .3)), .3) for _ in range(6)]))), ('Snare Shutter', lambda: norm(place(N(.35), *[(i * .013, sat(metal(700 + 60 * i, .12, .08, 24, 6., i % 9), 3.), .9 - .11 * i) for i in range(7)], (0, snare(.15, 52), .8)))), ('Tom Crate', lambda: lay(tom(46, .28), st(timber(240, 9, ms=1.)) * .5)), ('Hat Bottle Cap', lambda: lay(hat(.04, 'hel') * .6, norm(metal(3600, .06, .03, 20, 5., 2)) * .6)), ('Open Hat Fizz', lambda: norm(hp(ns(.4), 5000) * dec(.4, .35)[:, None] + st(crackle(.4, 220, 4000, 15000)) * dec(.4, .4)[:, None] * .5)), ('Perc Bottle', lambda: bottle(86, .3)), ('Perc Can Opens', lambda: lay(can(.09), np.concatenate([np.zeros((N(.05), 2)), norm(hp(ns(.25), 3500)) * dec(.25, .15)[:, None] * .5])))),
    Metro=(('Kick Rail Joint', lambda: lay(kick(33, .36, 'ber', 1.), thud(98, .16) * .5)), ('Clap Ticket Stamp', lambda: lay(clap(.16, 'ber') * .8, can(.05) * .6, st(timber(420, 10, ms=.5)) * .4)), ('Snare Coupling', lambda: lay(snare(.18, 50), joint(.3) * .6)), ('Tom Buffer', lambda: tom(40, .45)), ('Hat Pantograph', lambda: norm(lay(st(crackle(.07, 900, 4000, 15000)) * dec(.07, .05)[:, None] * 1.2, hat(.04, 'ber') * .8))), ('Open Hat Air Brake', lambda: norm(hp(steam(.45, np.exp(-u_(.45) * 5), 6000, .4), 2500))), ('Perc Turnstile', lambda: lay(can(.06) * .7, thud(150, .1) * .5, place(N(.2), (.07, can(.05), .6), (.11, st(timber(310, 12, ms=.7)), .6)))), ('Perc Zap', lambda: zap(76, .25))),
    Concrete=(('Kick Pillar', lambda: lay(kick(28, .44, 'hard', 1.), stone(180, 1.4) * .3)), ('Clap Wall Slap', lambda: verb(lay(clap(.16, 'ber'), stone(900, 1., d=.1) * .5), .9, .3, .6, 1.8)), ('Snare Slab', lambda: lay(snare(.2, 49), stone(520, 1.4) * .6)), ('Tom Pipe', lambda: norm(sat(lay(tom(45, .4), metal(140, .4, .35, 12, 5., 6) * .4), 2.))), ('Hat Spray', lambda: spray(.07)), ('Open Hat Grinder', lambda: norm(sat(hp(ns(.25), 4500) * (.5 + .5 * np.sign(np.sin(2 * np.pi * 73 * T(.25))))[:, None], 3.) * dec(.25, .22)[:, None])), ('Perc Chain', lambda: norm(place(N(.35), *[(i * .021 + rn(0, .006), norm(metal(rn(1700, 2600), .1, .06, 14, 5., i % 9)), rn(.4, 1.)) for i in range(9)]))), ('Perc Scaffold', lambda: verb(sat(metal(410, .5, .4, 18, 6., 8), 2.), .9, .2, .5, 1.5))))
for kn, l in OBJ.items():
    for nm, f in l: reg(DR + 'Object Kit ' + kn, nm, f)
def mk_obj(kn, bpm, sw, rows):
    def f(): q = Kit('', kn, '', '', bpm, '', 29, sw, 2); F = dict(OBJ[kn]); y = q.drums(*[((lambda v, h=F[n]: h()), p, g, pn) for n, p, g, pn in rows]); return limit(norm(gluebus(norm(cverb(y, .6, .1, .4)))), -11.5)
    return f
for kn, bpm, sw, rows in (('Sauna', 126, .12, (('Kick Bench', 'x...x...x...x...', 1., 0), ('Clap Birch Whisk', '....x.......x..-', .7, 0), ('Hat Steam', 'o-x-o-x-o-x-o-xo', .4, .2), ('Tom Bucket', '......x..x....x.......x..x..x.x.', .6, -.2), ('Perc Log', '...x..x....x......-x..x....x...x', .55, .35), ('Perc Drip', '.........x................x.....', .3, -.5), ('Open Hat Water On Stones', '..............................x.', .35, 0))),
    ('Spatkauf', 128, .18, (('Kick Fridge Door', 'x...x...x...x...', 1., 0), ('Clap Coins', '....x.......x...', .8, 0), ('Hat Bottle Cap', '-o.-xo-.-o.-xo-o', .4, .2), ('Open Hat Fizz', '..x...x...x...x.', .4, 0), ('Perc Bottle', '...x..x...x..x.....x..x....x..x.', .4, -.35), ('Tom Crate', '......x.......x.......x....x..x.', .6, .2), ('Snare Shutter', '..............................x.', .4, 0))),
    ('Metro', 136, 0., (('Kick Rail Joint', 'x...x...x...x...', 1., 0), ('Clap Ticket Stamp', '....x.......x...', .75, 0), ('Hat Pantograph', 'o-o-o-o-o-o-o-oo', .35, .15), ('Open Hat Air Brake', '..x...x...x...x.', .5, 0), ('Tom Buffer', '...o..x....o..x....o..x....o..xx', .6, -.2), ('Perc Turnstile', '........x...............x.......', .4, .5), ('Perc Zap', '.............x..............x...', .35, -.4))),
    ('Concrete', 142, .06, (('Kick Pillar', 'x...x...x...x...', 1., 0), ('Clap Wall Slap', '....x.......x...', .7, 0), ('Hat Spray', 'x-ox-oxox-ox-oxo', .4, -.15), ('Open Hat Grinder', '..x...x...x...x.', .45, 0), ('Tom Pipe', '..x..x....x..x....x..x....x.xx..', .6, .25), ('Perc Chain', '.......x...............x.....x..', .4, .5), ('Perc Scaffold', '..........x...............x.....', .3, -.5)))): reg(DR + 'Object Kit ' + kn, f'{kn} Groove Loop', mk_obj(kn, bpm, sw, rows), 'loop', '', bpm, 8)
def mk_top(bpm, sw, city, rows, seed, dub=.0):
    def f(): q = Kit('', f'top{seed}', '', '', bpm, '', 29, sw, 2); y = q.drums(*rows); y = cecho(y, 45 / bpm, .4, 4, dub) if dub else y; y = cverb(y, .5, .1, .4); y = hp_c(y, 110); return limit(norm(gluebus(norm(y))), -15.)
    return f
h_, H_, sh, cg, cl, rm, rd = (lambda c: lambda v: hat(.045, c)), (lambda c: lambda v: hat(.18, c, True)), (lambda b=1.: lambda v: shaker(.085, b)), (lambda m, s=0.: lambda v: conga(m, .22 if s < .5 else .09, s)), (lambda c: lambda v: clap(.24, c)), (lambda m: lambda v: rim(m)), (lambda m=0: lambda v: ride(.4, m))
TOPS = (('Hakaniemi Shuffle', 126, .2, 'hel', ((h_('hel'), '-.o--.oo-.o--.o-', .5, .2), (H_('hel'), '..x...x...x...x.', .8, 0), (sh(), 'o-x-o-x-o-x-o-x-', .5, -.3), (cg(62), '...x..x....x.....x.x..x....x.x..', .8, .3), (cg(57), '......o..x....o.......o..x....x.', .8, -.3), (rm(81), '.x.....x....x....x.....x...x....', .4, .5))), ('Kontula Bongos', 128, .14, 'hel', ((cg(69), 'x..x..x.x..x.x..x..x..x.x.xx.x.x', .8, .3), (cg(74, 1.), '..-..x-..-x..-.x..-..x-..-x.-..-', .7, -.3), (sh(1.1), 'x-oxx-oxx-oxx-ox', .45, 0), (H_('hel'), '..x...x...x...x.', .7, 0))), ('Suomenlinna Rides', 130, .0, 'hel', ((rd(), 'x.o.x.o.x.o.x.oo', .7, .1), (h_('hel'), '-o-o-o-o-o-o-o-o', .35, -.2), (rm(76), '...x..x...x..x.....x..x...x..x.x', .5, .4))), ('Kreuzung Hats', 136, 0., 'ber', ((h_('ber'), 'oooxoooxoooxooox', .5, .1), (H_('ber'), '..x...x...x...x.', 1., 0), (rm(88), 'x.....x.....x...x.....x....x....', .4, -.5))), ('Neukolln Hard Groove', 142, .1, 'ber', ((cg(64), 'x..x..x...x.x...x..x..x...x.xx..', .9, .3), (cg(59), '..x....x.x.....x..x....x.x..x..x', .9, -.3), (sh(1.1), 'x-oox-oox-oox-oo', .5, 0), (H_('ber'), '..x...x...x...x.', .9, 0), (lambda v: strike([hz(83), hz(83) * 1.51], [.12, .1], [1, .8], .15, .4), 'x.x..x.x.x..x.x.x.x..x.x.xx..x.x', .35, -.55))), ('Wedding Ride Out', 140, .05, 'ber', ((rd(-2), 'x.x.x.x.x.x.x.xx', .7, 0), (h_('ber'), '-o-o-o-o-o-o-o-o', .4, .3), (cl('ber'), '....x.......x..-', .6, 0), (lambda v: tom(45, .2), '..x..x....x..x....x..x..x.x..x.x', .6, .2))), ('Warschauer Breaks', 134, .08, 'ber', ((lambda v: snare(.18, 55), '....x..-.-..x..-....x..-.-..x.oo', .9, 0), (h_('ber'), 'o-o-oo-oo-o-o-oo', .5, .2), (H_('ber'), '..x.......x.......x.......x...x.', .8, 0), (rm(83), '...x......x........x......x..x..', .4, -.4))), ('Triplet Turnstile', 138, 0., 'ber', ((lambda v: can(.06), 'x..x..x..x..x..x..x..x..x..x..x.', .5, -.3), (h_('ber'), '-o-o-o-o-o-o-o-o', .45, .2), (H_('ber'), '..o...x...o...x.', .7, 0), (lambda v: tom(41, .28), '...x....x....x....x....x....x...', .7, 0))))
for i, (nm, bpm, sw, c, rows) in enumerate(TOPS): reg(DR + 'Top Loops', nm, mk_top(bpm, sw, c, rows, i, .12 if i in (3, 7) else 0), 'loop', '', bpm, 8)


# ================================================================== Vocals
VX = '5 Vocals/'
PAIR = (('Ala Pysahdy', ('ff_ala', 'ff_pysahdy'), 'Nicht Aufhoeren', ('de_nicht', 'de_aufhoeren')), ('Syvemmalle', ('ff_syvemmalle',), 'Tiefer', ('de_tiefer',)), ('Kovempaa', ('ff_kovempaa',), 'Lauter', ('de_lauter',)), ('Viela Yksi', ('ff_viela', 'ff_yksi'), 'Noch Eine', ('de_noch', 'de_eine')), ('Ei Kotiin', ('ff_eikotiin',), 'Nie Nach Hause', ('de_nie', 'de_nachhause')), ('Sahko', ('ff_sahko',), 'Strom', ('de_strom',)), ('Kylma Kuuma', ('ff_kylma', 'ff_kuuma'), 'Kalt Heiss', ('de_kalt', 'de_heiss')), ('Tanssi Yo', ('ff_tanssi', 'ff_yo'), 'Tanz Nacht', ('de_tanz', 'de_nacht')))
def phrase(names, gap=.0, **k):
    o = np.zeros((N(12), 2)); t = .02; e = 0
    for nm in names: y, _ = say(nm, **k); y = st(y); a = N(t); o[a:a + len(y)] += y; e = a + len(y); t = e / SR + gap - .03
    return o[:e]
def big(y, dr=2.4): return norm(sat(norm(line_eq(st(y))), dr))
HD = dict(scale=.95, shift=-3, flat=.7); T_BPM = (128, 142, 145, 126, 136, 138, 126, 130); T_KEY = ('F', 'E', 'A', 'G', 'G', 'F', 'E', 'G')
for i, (a, fa, b, db_) in enumerate(PAIR):
    reg(VX + 'Hooks Dry', a, lambda fa=fa: verb(big(phrase(fa, **HD)), .3, .06, .4, .7)); reg(VX + 'Hooks Dry', b, lambda db_=db_: verb(big(phrase(db_, **D)), .3, .06, .4, .7))
    reg(VX + 'Hooks Deep', a, lambda fa=fa: verb(big(lay(phrase(fa, scale=.76, shift=-10, flat=.85, tilt=2.4), phrase(fa, whisper=True) * .3), 3.4), .5, .1, .5, 1.)); reg(VX + 'Hooks Deep', b, lambda db_=db_: verb(big(lay(phrase(db_, scale=.76, shift=-10, flat=.85, tilt=2.4), phrase(db_, whisper=True) * .3), 3.4), .5, .1, .5, 1.))
    def cr(fa=fa, db_=db_, i=i):
        bpm = T_BPM[i]; n = L_(16, bpm); b_ = 60 / bpm; o = np.zeros((n + N(6), 2)); f = lambda x: x
        ph = lambda nm, q: big(phrase(nm, **q)); X, Y = ph(fa, HD), ph(db_, D); X, Y = X[:N(3.7 * b_)], Y[:N(3.7 * b_)]
        for t, x, p, g in ((0, X, -.25, 1.), (4, Y, .25, 1.), (8, X, -.25, 1.), (12, Y, .25, 1.)): x = x * ar(len(x), .001, .03)[:, None]; a_ = N(t * b_); o[a_:a_ + len(x)] += x * np.array([1 - max(0, p), 1 + min(0, p)]) * g
        for j, t in enumerate((14.5, 14.75, 15., 15.25, 15.5, 15.75)): x = (X if j % 2 else Y)[:N(b_ / 4)]; x = x * ar(len(x), .001, .008)[:, None]; a_ = N(t * b_); o[a_:a_ + len(x)] += x * (.4 + .1 * j)
        return cverb(cecho(fold(o, n), .75 * b_, .42, 5, .22), .9, .16, .4, 1.4)
    reg(VX + 'Call And Response', f'{a} x {b}', cr, 'loop', '', T_BPM[i], 16)
SONG = (('Valo Licht', 'A', 124, [(0, 'ff_valo', dict(note=69, len=6)), (8, 'ff_valo', dict(note=72, len=6)), (16, 'ff_valo', dict(note=76, len=10)), (32, 'de_licht', dict(note=60, len=5)), (40, 'de_licht', dict(note=64, len=5)), (48, 'de_licht', dict(note=62, len=8))]), ('Helsinki Berlin', 'G', 130, [(0, 'ff_helsinki', dict(note=67, len=6)), (8, 'ff_helsinki', dict(note=70, len=6)), (16, 'ff_helsinki', dict(note=74, len=10)), (32, 'de_berlin', dict(note=58, len=5)), (40, 'de_berlin', dict(note=62, len=5)), (48, 'de_berlin', dict(note=65, len=10))]), ('Yo Nacht', 'F', 128, [(2, 'ff_yo', dict(note=72, len=4)), (8, 'ff_yo', dict(note=68, len=4)), (14, 'ff_yo', dict(note=65, len=8)), (34, 'de_nacht', dict(note=60, len=4)), (40, 'de_nacht', dict(note=56, len=4)), (46, 'de_nacht', dict(note=53, len=8))]), ('Sahko Strom', 'E', 142, [(0, 'ff_sahko', dict(note=64, len=3)), (6, 'ff_sahko', dict(note=64, len=3)), (12, 'ff_sahko', dict(note=67, len=4)), (32, 'de_strom', dict(note=52, len=3)), (38, 'de_strom', dict(note=52, len=3)), (44, 'de_strom', dict(note=55, len=4))]), ('Two Cities One Night', 'A', 130, [(0, 'en_twocities', dict(note=69, len=12)), (16, 'en_onenight', dict(note=72, len=12)), (32, 'en_twocities', dict(note=67, len=12)), (48, 'en_onenight', dict(note=64, len=12))]), ('Let It Go', 'G', 126, [(0, 'en_letitgo', dict(note=70, len=9)), (16, 'en_letitgo', dict(note=74, len=9)), (32, 'en_letitgo', dict(note=72, len=9)), (48, 'en_letitgo', dict(note=67, len=11))]))
for nm, k, bpm, l in SONG: reg(VX + 'Sung Hooks', nm, lambda l=l, bpm=bpm, nm=nm: (lambda n: cverb(cecho(words(l, bpm, n, fx=lambda y: st(line_eq(st(y))), breath=.25) + .35 * words([(s, w, dict(o, note=o['note'] + 12, g=.6)) for s, w, o in l], bpm, n, breath=.6), 45 / bpm, .45, 6, .25), 2.2, .32, .3, 1.8))(L_(16, bpm)), 'loop', k + 'm', bpm, 16)
def mk_voc(names, ch, bpm, beats, city):
    def f():
        n = L_(beats, bpm); y = phrase(names, d=None)[:, 0]; k = max(1, round(len(y) / SR / (60 / bpm) / 2) * 2) or 2; y = phrase(names)[:, 0]; m = np.zeros(n); y = y[:n]; m[:len(y)] = y; h = n // 2
        if len(y) < h * .9: m[h:h + len(y)] = y[:n - h]
        car = sum(st(supersaw(np.full(n, hz(c)), 5, .1)) for c in ch) if city == 'hel' else sum(st(sat(pulse(np.full(n, hz(c)), .3) + saw(np.full(n, hz(c) * 1.004)), 2.)) for c in ch); return cverb(cecho(norm(vocode(m, norm(car + .06 * ns(n / SR)[:n]))), 45 / bpm, .4, 5, .2), 1.4, .25, .4, 1.5)
    return f
for nm, w, ch, k, bpm, bt, c in (('Seuraava Pysakki Tanssilattia', ('ff_seuraava', 'ff_tanssilattia'), (45, 57, 60, 64, 71), 'Am9', 124, 8, 'hel'), ('Naechste Station Tanzflaeche', ('de_naechste', 'de_tanzflaeche'), (43, 55, 58, 62), 'Gm', 136, 8, 'ber'), ('Next Stop The Floor', ('en_nextstop', 'en_thefloor'), (41, 53, 56, 60, 63), 'Fm7', 128, 8, 'hel'), ('Kone', ('ff_kone',), (40, 52, 59, 64), 'E5', 142, 4, 'ber'), ('Maschine', ('de_maschine',), (41, 53, 60, 61), 'Fm', 138, 4, 'ber'), ('Good Morning', ('en_goodmorning',), (43, 55, 58, 62, 69), 'Gm9', 130, 4, 'hel')): reg(VX + 'Vocoder', nm, mk_voc(w, ch, bpm, bt, c), 'loop', k, bpm, bt)
chime = lambda ns_: place(N(.9), *[(i * .22, glass(m, .3, .7), .5) for i, m in enumerate(ns_)])
for nm, w, c in (('Seuraava Pysakki', ('ff_seuraava', 'ff_tanssilattia'), (76, 72)), ('Ovet Sulkeutuvat', ('ff_ovet',), (79, 75, 72)), ('Juna Berliiniin', ('ff_juna',), (76, 72)), ('Naechste Station', ('de_naechste', 'de_tanzflaeche'), (79, 74)), ('Tueren Schliessen', ('de_tueren',), (74, 74, 74)), ('Gleis Neun', ('de_gleis',), (79, 74)), ('Einsteigen Bitte', ('de_einsteigen',), (74, 77)), ('Next Stop', ('en_nextstop', 'en_thefloor'), (76, 72))): reg(VX + 'Announcements', nm, lambda w=w, c=c: verb(norm(lay(pa(chime(c)) * .5, np.concatenate([np.zeros((N(.75), 2)), pa(phrase(w, .1, **PA))]))), 2.6, .3, .5, 2.6))
for nm, w, op in (('Keine Uhren Whisper', ('de_keinelichter',), dict(whisper=True, tilt=1.)), ('Ei Kelloja Whisper', ('fm_eikelloja',), dict(whisper=True, tilt=1.)), ('Hoer Zu Whisper', ('de_hoerzu',), dict(whisper=True)), ('Kuuntele Whisper', ('ff_kuuntele',), dict(whisper=True)), ('Keine Uhren Low', ('de_keinelichter',), dict(shift=-9, scale=.78, flat=.8)), ('Ei Kelloja Low', ('fm_eikelloja',), dict(shift=-4, scale=.86, flat=.8)), ('Two Cities One Night', ('en_twocities', 'en_onenight'), dict(scale=.92, shift=-3, flat=.5)), ('Deeper', ('en_deeper',), dict(scale=.8, shift=-8, flat=.8)), ('Dont Stop', ('en_dont', 'en_stop'), dict(scale=.95, shift=-2, flat=.7)), ('Move', ('en_move',), dict(scale=.9, shift=-5, flat=.7)), ('All Night', ('en_allnight',), dict(scale=.92, shift=-3, flat=.6)), ('Feel That', ('en_feelthat',), dict(scale=.9, shift=-4, flat=.6))): reg(VX + ('Whispers And Low' if 'Whisper' in nm or 'Low' in nm else 'Hooks English'), nm, lambda w=w, op=op: verb(big(phrase(w, **op), 1.8), .7, .12, .4, 1.2))
def mk_count(w, bpm, mode):
    def f():
        n = L_(4, bpm); b = 60 / bpm; o = np.zeros((n + N(2), 2)); u = climb(n)
        for i, nm in enumerate(w): p = i * (4 / len(w)); y, on = say(nm, d=min(.5, b * 4 / len(w) * .95), scale=.92, shift=-3 + (i if mode else 0), flat=.75, tilt=2.4); y = big(y, 3.); a = N(p * b) - N(on) * (i > 0); y = y[N(on) * 0:]; o[a:a + len(y)] += y * (.8 + .05 * i)
        o = o[:n]; return endfade(verb(o, .8, .18, .5, 1.6)[:n] + .22 * norm(np.stack([ladder(ns(n / SR)[:n][:, c], 300 * 2 ** (5 * u), .3, 1.) for c in (0, 1)], 1)) * (u ** 2)[:, None])
    return f
FI = ('ff_nelja', 'ff_kolme', 'ff_kaksi', 'ff_yksi'); DE = ('de_vier', 'de_drei', 'de_zwei', 'de_eins')
for nm, w, bpm, m in (('Nelja Kolme Kaksi Yksi', FI, 128, 0), ('Vier Drei Zwei Eins', DE, 138, 0), ('Both Languages', (FI[0], DE[1], FI[2], DE[3]), 130, 1), ('Fast Relay', (FI[0], DE[0], FI[1], DE[1], FI[2], DE[2], FI[3], DE[3]), 124, 1)): reg(VX + 'Countdowns', nm, mk_count(w, bpm, m), 'to', '', bpm, 4)
def mk_stut(a, tail_, bpm, k, q):
    def f():
        n = L_(8, bpm); b = 60 / bpm; ev = []; t = 0.; i = 0; u = climb(n); y, on = say(a, **q); y = big(y)[max(0, N(on) - N(.03)):]
        while t < 6.: s = 1. if t < 2 else .5 if t < 4 else .25; c = y[:N(s * b * .92)]; c = c * ar(len(c), .001, .01)[:, None]; sh = 2 ** (t / 6 * 7 / 12); c = resamp(c, sh); ev.append((t * b, c, .55 + .075 * t)); t += s; i += 1
        z, on2 = say(tail_, **q); ev.append((6 * b, big(z)[:N(1.9 * b)], 1.)); o = place(n, *ev); w = np.stack([ladder(o[:, c], 500 + 14000 * u ** 1.5, .2, .6) for c in (0, 1)], 1); return endfade(verb(w, .9, .2, .4, 1.5)[:n])
    return f
def resamp(x, r): m = int(len(x) / r); i = np.arange(m) * r; return np.stack([np.interp(i, np.arange(len(x)), x[:, c]) for c in (0, 1)], 1)
for nm, a, b, bpm, k, q in (('Ala Ala Pysahdy', 'ff_ala', 'ff_pysahdy', 128, '', HD), ('Nicht Nicht Aufhoeren', 'de_nicht', 'de_aufhoeren', 136, '', D), ('Viela Viela Yksi', 'ff_viela', 'ff_yksi', 130, '', HD), ('Noch Noch Eine', 'de_noch', 'de_eine', 142, '', D)): reg(VX + 'Countdowns', 'Stutter ' + nm, mk_stut(a, b, bpm, k, q), 'to', '', bpm, 8)


# ================================================================== Ear candy and stabs
CD = '6 Ear Candy'
def dl(x, t=.176, fb=.5, n=6, m=.45, rv=1.4, w=.25): return verb(echo(x, t, fb, n, m), rv, w, .4, 1.5)
def gl(k, *s): return norm(place(N(2.2), *[(i * .06, glass(KEYS[k] + 48 + q, .2, 1. - .1 * i), 1. - .1 * i) for i, q in enumerate(s)]))
CANDY = (('Neon Tube Wakes', 'G', lambda: verb(norm(hum(N(1.1), np.full(N(1.1), 98.), 1.2)) * np.maximum(smooth((ns(1.1)[:, 0] * 0 + (np.sin(2 * np.pi * 13 * T(1.1) ** 1.6) > .55)), 1.), (T(1.1) > .7) * .8)[:, None] * line(1.1, (0, 1), (.9, 1), (1, 0))[:, None], .7, .2, .4)), ('Third Rail Spark', '', lambda: dl(lay(zap(86, .3), st(crackle(.4, 400, 2500, 15000)) * dec(.4, .2)[:, None]))), ('Ice In The Glass', 'A', lambda: verb(place(N(.9), *[(t, bottle(m, .3), g) for t, m, g in ((0, 93, 1.), (.09, 96, .7), (.15, 88, .8), (.29, 100, .4), (.34, 93, .3))]), 1.2, .25)), ('Coat Check Coin', 'E', lambda: verb(place(N(1.4), *[(1.1 * (1 - .82 ** i), norm(strike([hz(100) * q for q in (1, 1.51, 2.37, 3.2)], [.25, .2, .1, .05], [1, .7, .4, .3], .3, .3)), .86 ** i) for i in range(16)]), .7, .18)), ('Lighter Flick', '', lambda: verb(place(N(.6), (0, can(.05), .8), (.05, spray(.12), .6), (.09, norm(whoosh_(.4)), .5)), .5, .15)), ('Hydraulic Doors', '', lambda: verb(lay(loyly(.8), loyly(.3) * .7, np.concatenate([np.zeros((N(.55), 2)), lay(thud(110, .2) * .3, can(.08) * .3)])), 1.2, .25, .5)), ('Shutter Rattles Up', '', lambda: verb(place(N(1.2), *[(1. * (i / 26) ** .7, norm(metal(600 + 14 * i, .1, .06, 20, 6., i % 9)), .4 + .02 * i) for i in range(26)]), .9, .2, .5)), ('Needle Drop', '', lambda: place(N(1.1), (0, thud(60, .15), .7), (.01, can(.04), .4), (.05, norm(st(crackle(1., 60, 1200, 12000))) * dec(1., 1.5)[:, None], .5))), ('Glass Triplet', 'A', lambda: dl(gl('A', 0, 7, 14), .161)), ('Glass Falls Up', 'F', lambda: swell(gl('F', 12, 7, 3, 0), 1.1)), ('Glass Cluster', 'G', lambda: verb(gl('G', 0, 3, 7, 10, 14), 3., .4, .25, 2.)), ('Steel Answer', 'F', lambda: dl(place(N(.6), (0, steel(53, .1, 1.), 1.), (.16, steel(54, .08, .8), .8), (.24, steel(53, .1, .9), .9)), .163)), ('Steel Laugh', 'G', lambda: dl(place(N(.8), *[(i * .055, steel(67 - i * 2, .04, .9), 1. - .09 * i) for i in range(7)]), .11, .4, 4, .3)), ('Hoover Hiccup', 'A', lambda: verb(place(N(.6), (0, hoover(57, .09, 1.), 1.), (.13, hoover(60, .07, .9), .8), (.2, hoover(69, .12, 1.), .9)), .9, .2, .5)), ('Motor Chirp', 'E', lambda: dl(st(inverter(64, .05, 1.)) if False else place(N(.5), *[(i * .045, st(inverter(64 + deg(i), .04, 1.)), .9) for i in range(8)]), .17)), ('Bicycle Bell HEL', 'G', lambda: verb(place(N(.9), *[(i * .034, norm(strike([hz(103) * q for q in (1, 1.004, 2.51, 4.1)], [.5, .5, .2, .1], [1, .8, .5, .2], .5, .3, 3000)), .5 + .06 * i) for i in range(8)]), .8, .2)), ('Tag On The Wall', '', lambda: verb(place(N(1.1), (0, can(.07), .7), (.1, can(.06), .5), (.24, spray(.5), .8), (.76, spray(.12), .6), (.9, spray(.08), .5)), .8, .2, .5)), ('Tape Stops', 'F', lambda: verb(resamp_curve(norm(juno(53, 1.2, 1.) + juno(56, 1.2, 1.) + juno(60, 1.2, 1.)), .9), .8, .15)), ('Tape Starts', 'F', lambda: resamp_curve(norm(juno(53, 1.2, 1.) + juno(56, 1.2, 1.) + juno(60, 1.2, 1.)), .9)[::-1].copy()), ('Broken Intercom', '', lambda: pa(phrase(('de_hoerzu',), flat=.2)) * smooth((np.sin(2 * np.pi * np.cumsum(9 + 7 * wander(len(phrase(('de_hoerzu',), flat=.2)) / SR, 3)) / SR) > -.2) * 1., 1.)[:len(pa(phrase(('de_hoerzu',), flat=.2)))][:, None]), ('Echo Clap Down The Stairs', '', lambda: verb(echo(clap(.2, 'ber'), .117, .72, 11, .8, 250, 3000), 1.6, .3, .6, 2.)), ('Snare Rolls Away', '', lambda: verb(place(N(1.4), *[(1.2 * (1 - .8 ** i), snare(.1, 57 - i // 3), .88 ** i) for i in range(18)]), .8, .2)), ('Hot Stone Hiss', '', lambda: verb(place(N(1.6), (0, st(drip(hz(80), .06)), .5), (.04, loyly(1.4), 1.)), 1., .2)), ('Ladle Rings', 'E', lambda: verb(norm(strike([hz(76) * q for q in (1, 2.76, 5.4, 1.003)], [1.4, .7, .3, 1.4], [1, .5, .25, .7], 1.6, .5, 1500, 9000)), 1.8, .25)), ('Reverse Doors', '', lambda: swell(lay(clap(.3, 'ber'), metal(300, .5, .4, 30, 7., 3) * .5), 1.)), ('Sub Drips', 'G', lambda: place(N(1.2), *[(t, st(tube(sine(hz(43) * 2 ** (1.6 * np.exp(-T(.22) / .02))) * np.exp(-T(.22) / .07), 2.)), g) for t, g in ((0, 1.), (.31, .7), (.44, .8), (.75, .6))])), ('Aurora Flicker', 'A', lambda: dl(place(N(.9), *[(i * .07, aurora(69 + deg((0, 2, 4, 7, 4, 2, 8, 9)[i]), .04, .9), .8) for i in range(8)]), .185, .5, 6, .4, 2.6, .35)), ('Acid Burp' if False else 'Acid Lick', 'A', lambda: dl(st(acid('0! 12~ 3 0! 10~ 12~ 7 0!', 45, 145, N(8 * 15 / 145), 400, 4000, .97, 5.)), .155, .4, 4, .25)), ('Acid Lick Long', 'G', lambda: dl(st(acid("0! . 3~ 0 12! 10~ . 7 0! 0 15~ 12 . 3~ 1 0!", 43, 138, N(16 * 15 / 138), 300, 4200, .97, 5.)), .163, .4, 4, .25)), ('Two Trams Meet', 'A', lambda: verb(place(N(1.8), (0, pan(mk_tram(81, 2, 'hel')()[:, 0], -.7), .8), (.25, pan(mk_tram(76, 3, 'ber')()[:, 0], .7), .7)), 1.5, .2)))
def whoosh_(d): return bp(ns(d), 250, 2200, 1) * (np.sin(np.pi * u_(d)) ** 1.5)[:, None]
def resamp_curve(x, d): n = N(d); i = np.cumsum((1 - climb(n)) ** .8); i = i / i[-1] * min(len(x) - 2, i[-1]); return np.stack([np.interp(i, np.arange(len(x)), x[:, c]) for c in (0, 1)], 1) * ar(n, .001, .05)[:, None]
for nm, k, f in CANDY: reg(CD, nm, f, 'shot', k)
IN = '7 Play It Yourself'
CH = lambda inst, r, ch, d=.5: norm(sum(fit(inst(r + s, d, 1.), N(d + 1.35)) for s in ch))
for nm, k, f in (('Kallio Hook HEL', 'F3', lambda: lay(organ(53, .3, 1) * .8, organ(60, .3, 1) * .35, glass(65, .3, 1) * .3)), ('Kallio Hook BER', 'F2', lambda: lay(.8 * stabb(41, .3, 1), .5 * stabb(53, .2, 1))), ('Kallio Bass', 'F1', lambda: rubber(29, .45, 1.)), ('Kallio Chord', 'Fm9', lambda: verb(CH(juno, 53, (0, 3, 7, 10, 14)), 1.4, .2)), ('Merikaapeli Lead HEL', 'A4', lambda: verb(lay(aurora(69, 1.2, 1) * .75, glass(69, 1.2, 1) * .5), 1.8, .2)), ('Merikaapeli Lead BER', 'A3', lambda: lay(hoover(57, 1.1, .8) * .6, steel(69, .3, 1) * .4)), ('Merikaapeli Bass', 'A1', lambda: italo(33, .5, 1.)), ('Merikaapeli Pluck', 'A3', lambda: verb(juno(57, .1, 1.)[:N(.5)] * ar(N(.5), .0005, .3)[:, None], 1.2, .2)), ('Nachtlinie Motor BER', 'G3', lambda: lay(inverter(55, .4, 1) * .8, inverter(43, .4, 1) * .5)), ('Nachtlinie Glass HEL', 'G5', lambda: verb(lay(glass(79, .4, 1), aurora(67, .4, .8) * .5), 1.8, .25)), ('Nachtlinie Bass', 'G1', lambda: roller(31, .3, 1.)), ('Wedding Stab BER', 'Em', lambda: verb(CH(lambda m, d, v: stabb(m, d, v), 52, (0, 3, 7), .22), .5, .12, .5)), ('Wedding Stab HEL', 'Em', lambda: verb(CH(lambda m, d, v: lay(juno(m, d, v), glass(m, .1, v) * .35), 64, (0, 3, 7), .2), 1.2, .2)), ('Wedding Donk', 'E1', lambda: donk(28, .3, 1.)), ('Betoni Steel BER', 'F2', lambda: lay(steel(41, .2, 1), .4 * steel(53, .1, 1))), ('Betoni Drop HEL', 'F4', lambda: verb(lay(glass(65, .2, .9), st(drip(hz(77), .09)) * .4), 2., .3)), ('Rauch Hoover BER', 'A3', lambda: hoover(57, 1., 1.)), ('Rauch Lead HEL', 'A4', lambda: verb(lay(aurora(69, 1., 1), aurora(81, 1., 1) * .35), 1.4, .2)), ('Loyly Chord HEL', 'Em9', lambda: dl(CH(juno, 52, (0, 3, 7, 10, 14), .16), .357, .62, 9, .5, 3., .35)), ('Loyly Chord BER', 'Em9', lambda: dl(CH(stabb, 52, (0, 3, 7, 10, 14), .12), .357, .62, 9, .5, 3., .35)), ('Morgen Lead HEL', 'G4', lambda: verb(lay(aurora(67, 1.2, 1), .45 * aurora(79, 1.2, 1), .3 * aurora(55, 1.2, 1)), 1.8, .22)), ('Morgen Lead BER', 'G3', lambda: lay(hoover(55, 1., 1) * .8, inverter(67, 1., 1) * .5)), ('Morgen Bass', 'G1', lambda: italo(31, .3, 1.))): reg(IN, nm, f, 'shot', k)


# ================================================================== Atmospheres
AT = '8 Atmospheres'
def loop_bed(f, d, x=1.5): y = st(f(d + x)); n = N(d); k = N(x); y = y[:n + k]; h = y[:n].copy(); w = np.linspace(0, 1, k)[:, None]; h[:k] = h[:k] * np.sqrt(w) + y[n:n + k] * np.sqrt(1 - w); return h
def a_platform(d): n = N(d); y = norm(bp(ns(d), 250, 1500, 1)) * .1 + norm(hum(n, np.full(n, 98.), .1)) * .1 + norm(crowd(d, 9)[:n]) * .45; tr = mk_pass(6., 3., 'F')(); an = verb(pa(phrase(('de_gleis',), **PA)), 3., .6, .6, 2.6); return verb(hp(y, 120) + place(n, (d * .3, hp(tr, 250), .1), (d * .3 + 4.2, squeal(83, 1.6), .12), (d * .62, an, .3)), 2.4, .3, .5, 2.4)[:n]
def a_yard(d): n = N(d); r_ = norm(st(crackle(d, 260, 1800, 12000))) * .5 + norm(bp(ns(d), 1200, 9000, 1)) * .22; g = place(n, *[(rn(0, d - .4), pan(drip(hz(rn(74, 92)), .06), rn(-.8, .8)), rn(.1, .35)) for _ in range(int(d * 5))]); w = lp(place(n, *[(i * 60 / 128, kick(29, .4, 'deep'), .5) for i in range(int(d * 128 / 60) + 1)]), 110); return verb(r_ + g, 1.6, .25, .4, 2.)[:n] + verb(w, 1., .4, .9, 2.)[:n] * .5
def a_harbour(d): n = N(d); y = norm(st(wind(d))) * .5 + norm(place(n, *[(rn(0, d - 1.5), pan(norm(st(stone(rn(300, 900), 1.2)))[:, 0], rn(-.8, .8)), rn(.05, .3)) for _ in range(int(d * 2.2))])) * .3 + norm(st(crackle(d, 40, 900, 9000))) * .12; return verb(y + place(n, (d * .45, lp(mk_horn('A')(), 500), .16)), 3.4, .35, .4, 2.6)[:n]
def a_toilet(d): n = N(d); m = resample_loop('Kallio', d); y = verb(lp(m, 260), .8, .3, .7, 1.)[:n]; v = crowd(d, 11, lo=.9)[:n]; return norm(y) * .6 + verb(hp(norm(v), 200), 1., .5, .2, .8)[:n] * .4 + norm(place(n, *[(rn(0, d - .3), pan(drip(hz(rn(80, 94)), .05), rn(-.7, .7)), rn(.1, .3)) for _ in range(int(d * 1.5))])) * .1
def a_cafe(d): n = N(d); return verb(norm(crowd(d, 18)[:n]) * .5 + place(n, *[(rn(0, d - .4), bottle(rn(84, 97), .3), rn(.03, .2)) for _ in range(int(d * 1.2))]) + place(n, (d * .4, loyly(1.4), .18), (d * .8, loyly(.9), .14)), .9, .2, .45, 1.2)[:n]
def a_turbine(d): n = N(d); y = sing(ns(d), (31, 38, 43, 50, 55), .99) * .5; return verb(norm(y) * (.7 + .3 * wander(d, .5))[:, None] + norm(hum(n, np.full(n, 49.), .05)) * .25 + norm(place(n, *[(rn(0, d - 1.), pan(metal(rn(200, 700), .8, .6, 20, 7., int(rn(0, 9)))[:, 0], rn(-.8, .8)), rn(.05, .2)) for _ in range(int(d * .6))])) * .2, 4.5, .5, .55, 3.)[:n]
def a_dawn(d): n = N(d); y = sing(ns(d), (55, 62, 67, 70, 74, 81), .992); return verb(norm(hp(y, 160)) * .5 + norm(leaves(d)) * .12 + norm(place(n, *[(rn(0, d - 2.), glass(float(dsp.rng.choice([79, 82, 86, 91])), .3, .5), rn(.05, .2)) for _ in range(int(d * .8))])) * .3, 4., .45, .3, 2.6)[:n]
def resample_loop(kit, d): k = [q for q in KITS if q.name == kit][0]; y = sum(v for _, v in ((0, seq(k)['kick']), (1, seq(k)['bass'] * .6), (2, seq(k)['chords'] * .4))); m = int(np.ceil(N(d) / len(y))); return np.concatenate([y] * m)[:N(d)]
for nm, f, d, k in (('Platform 0145', a_platform, 24., ''), ('Courtyard Rain Party Upstairs', a_yard, 18., ''), ('Icy Harbour', a_harbour, 26., ''), ('Club Toilet Murmur', a_toilet, 15 * 8 / 8 * 2, ''), ('Corner Shop At Four', a_cafe, 20., ''), ('Turbine Hall Empty', a_turbine, 24., 'Gm'), ('Dawn Over Two Cities', a_dawn, 24., 'Gm')): reg(AT, nm, lambda f=f, d=d: loop_bed(f, d), 'loop', k)
