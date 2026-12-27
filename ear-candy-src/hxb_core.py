"""Helsinki x Berlin, the instruments: analogue-style synths, drums, two languages of voices, and a mixing desk that works by measured loudness.
Notes are real MIDI numbers here (dsp.KEY stays 0 unless a sound is built in another key)."""
import os, wave, struct
import numpy as np
import pyworld as pw
from numba import njit
from scipy.signal import resample_poly, sosfilt, butter, fftconvolve
from scipy.ndimage import gaussian_filter1d
from scipy.fft import rfft, irfft
import dsp
from dsp import *
from elements import rn, lrn, ns, E, times, crackle, timber, PLANK, LOG, stone, gravel, splinter, bubbles, stream, splash, wind, leaves, thud, creak, bursts, drip
from nature import wander, hit, strike, cloud, disperse, stretch, freeze, bed, steam, kantele, bell, drum, metal, spring, vocode, cymbal
from eramaa import pump, pat, sing, noisebed, add, fence
from recipes import cut, tilt
from recipes2 import u_, comb, whoosh, boom
from human import _render, _tract, FS, FP

HERE = os.path.dirname(os.path.abspath(__file__))


# ------------------------------------------------------------------ loops know that they are loops
LOOP = set()      # lengths of the loops being built: a filter that meets one of them runs round the loop point instead of starting cold
def ring_(f):
    def g(x, *a, **k):
        n = len(x)
        if n not in LOOP: return f(x, *a, **k)
        m = min(n, N(1.2)); e = lambda v: np.concatenate([v[-m:], v]) if isinstance(v, np.ndarray) and v.ndim and len(v) == n else v; return f(e(x), *map(e, a), **{q: e(v) for q, v in k.items()})[m:]
    return g
hp, lp, bp, svf = map(ring_, (hp, lp, bp, svf))
def wrap(f, n, x=.4):
    """A sound that never repeats, made to close on itself: f(seconds) -> sound."""
    m = N(x); y = st(f((n + m) / SR + .001)); h = y[:n].copy(); w = np.linspace(0, 1, m)[:, None]; h[:m] = h[:m] * np.sqrt(w) + y[n:n + m] * np.sqrt(1 - w); return h


# ------------------------------------------------------------------ filters and drive
def pulse(f, w=.5):
    """Square wave whose width may move."""
    f = np.asarray(f, float); p = dsp.rng.random()
    if np.ndim(w) == 0: return dsp._saw(f, p, SR) - dsp._saw(f, (p + w) % 1, SR)
    return dsp._saw(f, p, SR) - dsp._saw(f + np.gradient(w) * SR, (p + w[0]) % 1, SR)
@njit(cache=True)
def _ladder(x, g, res, drive):
    """Four transistor stages with their own saturation and a delay-compensated feedback path."""
    a = b = c = d = 0.; ta = tb = tc = td = 0.; last = 0.; y = np.empty(len(x))
    for i in range(len(x)):
        fb = .5 * (d + last); last = d; k = 4. * res[i]
        t = np.tanh(drive * (x[i] * (1 + .35 * k) - k * fb)) / drive if drive > 0 else x[i] * (1 + .35 * k) - k * fb
        gi = g[i]; t = np.tanh(t)
        a += gi * (t - ta); ta = np.tanh(a); b += gi * (ta - tb); tb = np.tanh(b); c += gi * (tb - tc); tc = np.tanh(c); d += gi * (tc - td); td = np.tanh(d); y[i] = d
    return y
def ladder(x, fc, res=.3, drive=1.):
    f = np.clip(np.broadcast_to(np.asarray(fc, float), len(x) if x.ndim == 1 else len(x)), 20, 15000); g = 1 - np.exp(-2 * np.pi * f / SR); r = np.broadcast_to(np.asarray(res, float), len(x)).copy()
    if x.ndim == 2: return np.stack([_ladder(x[:, k].copy(), g, r, drive) for k in (0, 1)], 1)
    return _ladder(np.ascontiguousarray(x, dtype=float), g, r, drive)
ladder = ring_(ladder)
def tube(x, g=2., bias=.18):
    """Uneven saturation: adds even harmonics, as a tube or a transformer does."""
    y = np.tanh(g * x + bias) - np.tanh(bias); return hp(y, 18, 1) / np.tanh(g)
def clip(x, g=1.): x = x * g; return np.where(np.abs(x) < .6, x, np.sign(x) * (.6 + .4 * np.tanh((np.abs(x) - .6) / .4)))
def peakeq(x, f, gain, q=1.):
    """One bell of a channel EQ."""
    A = 10 ** (gain / 40); w = 2 * np.pi * f / SR; al = np.sin(w) / 2 / q; c = np.cos(w); a0 = 1 + al / A
    return sosfilt(np.array([[(1 + al * A) / a0, -2 * c / a0, (1 - al * A) / a0, 1, -2 * c / a0, (1 - al / A) / a0]]), x, axis=0)
def shelf(x, f, gain):
    A = 10 ** (gain / 40); w = 2 * np.pi * f / SR; c = np.cos(w); al = np.sin(w) / 2 * 2 ** .5; s = 2 * A ** .5 * al
    b = np.array([A * ((A + 1) + (A - 1) * c + s), -2 * A * ((A - 1) + (A + 1) * c), A * ((A + 1) + (A - 1) * c - s)]); a = np.array([(A + 1) - (A - 1) * c + s, 2 * ((A - 1) - (A + 1) * c), (A + 1) - (A - 1) * c - s])
    return sosfilt(np.concatenate([b, a])[None] / a[0], x, axis=0)
peakeq, shelf = ring_(peakeq), ring_(shelf)
def monolow(x, f=130): m = x.mean(1); s = (x[:, 0] - x[:, 1]) / 2; s = hp(s, f, 2); return np.stack([m + s, m - s], 1)
def narrow(x, most=.5):
    """Keep the sides below the middle, so that the sound survives a mono club system."""
    m = x.mean(1); s = (x[:, 0] - x[:, 1]) / 2; k = rms(s) / rms(m); return widen(x, min(1., most / k))
def tame(x, crest=13.):
    """Round off the few hits that stick out more than crest dB above the loudest stretch."""
    c = 10 ** ((lloud(x) + .7 + crest) / 20); return clip(x / c, 1.) * c
def widen(x, k): m = x.mean(1); s = (x[:, 0] - x[:, 1]) / 2 * k; return np.stack([m + s, m - s], 1)


# ------------------------------------------------------------------ circular time: everything in a loop wraps
def fold(x, n):
    x = st(x); y = np.zeros((n, 2))
    for i in range(0, len(x), n): c = x[i:i + n]; y[:len(c)] += c
    return y
def circ(fn, x, lead=1.):
    """Run an effect with memory around a loop: it hears the end of the loop before the start."""
    n = len(x); k = min(n, N(lead)); y = fn(np.concatenate([x[-k:], x])); y = y[k:]; return y[:n]
def cverb(x, t=1.2, m=.25, dark=.4, size=1.3, pre=0., lo=200):
    """Reverb whose tail runs over the loop point. m is the wet level against the dry one, by loudness."""
    w = verb(x, t, 1., dark, size, pre, lo); w[:len(x)] -= st(x) * .5; w = fold(w, len(x)); return st(x) + w * m * rms(x) / (rms(w) + 1e-9)
def cecho(x, time, fb=.5, n=7, m=.35, lo=350, hi=4200):
    """Ping-pong echo on a circle, every repeat duller than the last, worked out in one step in the frequency domain."""
    x = st(x); L = len(x); f = np.fft.rfftfreq(L, 1 / SR); z = 1j * f
    H = z / (z + lo) * hi / (z + hi) * np.exp(-2j * np.pi * f * N(time) / SR); X = rfft(x.mean(1), workers=1)
    a = [np.cos((-.8 + 1) * np.pi / 4) * 1.1892, np.sin((-.8 + 1) * np.pi / 4) * 1.1892]; R = [0, 0]; Q = H.copy()
    for i in range(n):
        R[0] = R[0] + Q * a[i % 2]; R[1] = R[1] + Q * a[(i + 1) % 2]; Q = Q * H * fb
    return x + np.stack([irfft(X * q, L, workers=1) for q in R], 1) * m
def rms(x): return np.sqrt((x ** 2).mean()) + 1e-12
def duck(x, bpm, depth=.8, back=.5, hits=None):
    """Sidechain. Without hits: every beat. With hits: a list of steps that carry the kick."""
    b = 60 / bpm; n = len(x)
    if hits is None: n_ = N(b * round(n / SR / b)); return x * np.resize(pump(n + N(b * 4), b, depth, back)[N(b * 4):], n)[:, None]
    p = np.full(n, 9.); t = np.arange(n) / SR; L = n / SR
    for s in hits: d = (t - s * b / 4) % L; p = np.minimum(p, d)
    return x * circ(lambda z: lp(z, 90, 1), 1 - depth * np.clip(1 - p / b / back, 0, 1) ** 1.5, .2).clip(0, 1)[:, None]


# ------------------------------------------------------------------ score
def lay(*xs):
    xs = [st(x) for x in xs]; y = np.zeros((max(map(len, xs)), 2))
    for x in xs: y[:len(x)] += x
    return y
def toks(s):
    """'0! . 3~ - .' -> [(step, length, semitones, accent, slide, short, ghost)]. '.' rest, '-' hold."""
    o = []; t = s.split()
    for i, k in enumerate(t):
        if k in '.-': continue
        n = 1
        while i + n < len(t) and t[i + n] == '-': n += 1
        num = k.rstrip("!~'g"); f = k[len(num):]
        for v in num.split('/'): o.append((i, n, float(v), '!' in f, '~' in f, "'" in f, 'g' in f))
    return o, len(t)
def play(score, root, bpm, total, inst, swing=0., legato=.9, human=.0015, vel=1.):
    """A new performance of the instrument for every note: inst(midi, seconds, velocity) -> sound."""
    ev, L = toks(score); s = 15 / bpm; y = np.zeros((total + N(8), 2)); r = 0
    while N(r * L * s) < total - 10:
        for i, n, v, ac, sl, sh, gh in ev:
            t = (r * L + i) * s + (swing * s if i % 2 else 0) + abs(dsp.rng.normal(0, human)); a = N(t)
            if a >= total: continue
            x = st(inst(root + v, n * s * (.45 if sh else legato), vel * (1. if ac else .42 if gh else .78) * dsp.rng.uniform(.95, 1.))); x = x[:len(y) - a]; y[a:a + len(x)] += x
        r += 1
    return fold(y, total)
def mono(score, root, bpm, total, glide=.045, gate=.8):
    """One voice with slides. Gives pitch in Hz, gate, accent, and seconds since the last attack, all as curves around the loop."""
    ev, L = toks(score); s = 15 / bpm; n = total; f = np.zeros(n); g = np.zeros(n); ac = np.zeros(n); on = np.full(n, 1e3); R = int(np.ceil(n / N(L * s) - .01)); al = [(r * L + e[0],) + e[1:] for r in range(R) for e in ev]; al = [e for e in al if N(e[0] * s) < n]
    for j, (i, l, v, a_, sl, sh, gh) in enumerate(al):
        a = N(i * s); nx = al[(j + 1) % len(al)]; tie = nx[4] and (nx[0] - i) % round(n / N(s)) == l; b = min(n, N((i + (l if tie else l - 1 + (gate if not sh else gate * .5))) * s)); e = min(n, N((nx[0] if j + 1 < len(al) else n / SR / s) * s))
        f[a:max(b, e)] = np.log(hz(root + v)); g[a:b] = 1.; ac[a:b] = 1. if a_ else .3 if gh else .6
        if not sl: on[a:] = np.arange(n - a) / SR
    if al[0][0] > 0: f[:N(al[0][0] * s)] = np.log(hz(root + al[-1][2]))
    c = np.concatenate([f, f]); w = np.exp(-1 / (glide * .3 * SR)); c = _slew(c, w)[n:]; return np.exp(c), g, ac, on
@njit(cache=True)
def _slew(x, w):
    y = np.empty(len(x)); s = x[0]
    for i in range(len(x)): s = x[i] + (s - x[i]) * w; y[i] = s
    return y
def smooth(g, ms=3.): n = len(g); w = np.exp(-1 / (ms / 1000 * SR)); return _slew(np.concatenate([g, g]), w)[n:]


# ------------------------------------------------------------------ drums
def kick(m=29, d=.42, style='ber', punch=1., dirt=1.):
    """Three sweeps: beater (a few ms), chest (30 ms) and a tail that sits still on the note."""
    t = T(d); f0 = hz(m); a = dict(ber=(9., .0045, 2.6, .021, .30), hel=(6., .004, 1.9, .017, .26), hard=(12., .005, 3.4, .026, .30), deep=(5., .005, 1.4, .024, .42), rave=(10., .006, 3., .034, .24))[style]
    f = f0 * (1 + a[0] * punch * np.exp(-t / a[1]) + a[2] * np.exp(-t / a[3])); y = sine(f); hold = np.clip((t - .05) / (d * a[4] * 1.9), 0, None); y = y * np.exp(-hold ** 1.25 * 2.6) * ar(len(t), .0004, .03)
    c = hp(noise(.02), 2500, 2) * dec(.02, .012); g = dict(ber=2.6, hel=1.7, hard=5.5, deep=1.5, rave=4.)[style] * dirt; y = tube(y, g, .14); y[:len(c)] += norm(c) * .3 * punch
    k = hit(1.2, 1200, 9000); y[:len(k)] += norm(k) * .5 * punch
    if style in ('ber', 'hard', 'rave'): b = lp(sat(bp(y, 120, 2500, 1), 6.), 4200, 2) * np.exp(-t / .055); y = y + .32 * dirt * norm(b)
    if style == 'hard': y = clip(peakeq(y, 2400, 4, 1.), 1.5)
    return norm(peakeq(clip(norm(y), 1.25), 300, -4.5, .9)) * ar(len(t), .0002, .02)
def rumble(pattern, m, bpm, total, drive=3., dark=130, t=1.1, depth=.95, back=.6, hits=None):
    """The Berlin trick: the kick sent into a hall, the hall crushed into one note, then ducked by the kick."""
    w = fold(verb(pattern, t, 1., .95, 1.7, 0., 28), total); w = circ(lambda z: lp(z, dark, 4), st(w.mean(1))); w = sat(norm(w), drive); f = np.full(total, hz(m)); b = circ(lambda z: svf(z, hz(m) * 1.0, 1.1, 'bp'), w); y = norm(w) * .45 + norm(b) * .7
    return duck(circ(lambda z: lp(hp(z, 30), dark * 2.2, 2), sat(norm(y), 1.6)), bpm, depth, back, hits)
SQ = (205.3, 304.4, 369.6, 522.7, 540., 800.)
def hat(d=.05, city='hel', open_=False, bright=1.):
    t = T(d); o = []
    for c in (0, 1):
        if city == 'hel': x = hp(noise(d), 7200, 4) * .8 + hp(metal(3100 * bright, d, d * 1.5, 40, 3.6, int(dsp.rng.integers(5)) + c, 1.)[:, c], 6000, 2) * .5
        else:
            x = sum(pulse(np.full(N(d), f * 4.1 * bright * (1 + .001 * c)), .5) for f in SQ) / 6; x = hp(norm(x), 6800, 4) + .75 * hp(noise(d), 6200, 4); x = crush(norm(x), 9, 30000)
        o.append(norm(x))
    y = np.stack(o, 1); y = widen(y, .55); e = np.exp(-t / (d * (.42 if open_ else .24))) * ar(len(t), .0003, d * .12); return norm(sat(hp(y, 5000, 2), 1.5) * e[:, None])
_cy = {}
def ride(d=.5, m=0., seed=3):
    k = (d, seed + int(dsp.rng.integers(3)))
    if k not in _cy: _cy[k] = cymbal(d, d * 1.7, k[1], 1.) * .6
    y = _cy[k]; p = strike([hz(97 + m) * r for r in (1, 1.483, 2.21, 2.74, 3.51)], [d * .8] * 5, [1, .7, .6, .5, .3], d, .3, 3000, 15000, .6); return norm(hp(y + .4 * st(p), 3200, 2)) * dec(d, d * 1.3)[:, None]
def clap(d=.28, city='hel', spread=1.):
    o = []
    for c in (0, 1):
        y = np.zeros(N(d)); t = T(d)
        for k, a in ((0, .55), (.0095, .7), (.0195, .85), (.030, 1.)): i = N(k * spread * dsp.rng.uniform(.93, 1.07)); b = noise(d)[:N(d) - i] * np.exp(-T(d)[:N(d) - i] / (.0045 if k < .03 else .038 if city == 'hel' else .055)); y[i:] += b * a
        o.append(y)
    y = np.stack(o, 1); y = widen(y, .6); lo, hi = (900, 9500) if city == 'hel' else (650, 7000); y = bp(y, lo, hi, 1) + .6 * bp(y, 1000 if city == 'hel' else 800, 1900, 2); y = norm(y); y = sat(y, 2.2 if city == 'hel' else 4.); return norm(verb(y, .35, .16 if city == 'hel' else .24, .4, .7)[:N(d + .12)] * ar(N(d + .12), .0002, .08)[:, None])
def snare(d=.22, m=53, city='ber'):
    t = T(d); b = sine(hz(m) * (1 + .9 * np.exp(-t / .008))) * np.exp(-t / .045) + .5 * sine(hz(m) * 1.61 * (1 + .5 * np.exp(-t / .008))) * np.exp(-t / .03); n = bp(ns(d), 1400, 11000, 1) * np.exp(-t / .055)[:, None]; return norm(sat(st(norm(b)) * .75 + norm(n) * .7, 2.8 if city == 'ber' else 1.8)) * ar(len(t), .0002, .03)[:, None]
def shaker(d=.09, bright=1.): u = u_(d); e = np.sin(np.pi * u ** .7) ** 2 * (.7 + .3 * np.sin(2 * np.pi * 47 * T(d))); return norm(bp(ns(d), 4800 * bright, 14500, 1) * e[:, None] + .5 * hp(gravel(d, 1500, 4000, 14000, heavy=2.6), 4000) * e[:, None])
def conga(m=60, d=.26, slap=0.): t = T(d); f = hz(m) * (1 + .35 * np.exp(-t / .011)); y = sum(sine(f * r) * np.exp(-t / (d * k)) * a for r, k, a in ((1, .32, 1.), (1.59, .14, .45), (2.14, .1, .3), (2.9, .06, .2))); n = bp(noise(d), 900 + 1500 * slap, 6500, 1) * np.exp(-t / (.006 + .008 * slap)); return norm(sat(norm(y) * (1 - .5 * slap) + norm(n) * (.3 + .6 * slap), 1.7)) * ar(len(t), .0004, .03)
def tom(m=41, d=.4): t = T(d); y = sine(hz(m) * (1 + 1.1 * np.exp(-t / .018))) * np.exp(-t / (d * .33)); return norm(tube(y + .12 * lp(noise(d), 1800) * np.exp(-t / .012), 2.2)) * ar(len(t), .0004, .04)
def rim(m=81, d=.07): return norm(sat(timber(hz(m), 11, ms=.3, d=d, modes=PLANK, hard=1.2) + .5 * strike([hz(m - 7), hz(m) * 1.9], [.03, .02], [1, .6], d, .3), 2.4))


# ------------------------------------------------------------------ synths. (midi, seconds, velocity) -> sound
def aenv(d, a, dk, s, r): t = T(d + r); y = np.where(t < a, t / a, s + (1 - s) * np.exp(-np.maximum(t - a, 0) / dk)); g = np.where(t < d, 1., np.exp(-(t - d) / (r * .28))); return y * g * ar(len(t), min(a, .001), .004)
def rubber(m, d, v):
    """Tech house bass: square and saw through a ladder that closes at once, over a clean sub."""
    r = .06; n = d + r; t = T(n); f = np.full(len(t), hz(m)); o = .6 * pulse(f, .42) + .5 * saw(f * 1.004); y = ladder(o, hz(m) * 1.6 + (900 + 4200 * v) * np.exp(-t / (.04 + .05 * v)), .32, 1.8); s = sine(f) * .75
    return (norm(tube(norm(y), 3.)) * .75 + s) * aenv(d, .0015, .16, .45, r) * (.55 + .45 * v)
def roller(m, d, v): r = .05; n = d + r; t = T(n); f = np.full(len(t), hz(m)); y = ladder(saw(f) + .5 * saw(f * 2.003), hz(m) * 3 + 3200 * v * np.exp(-t / .06), .25, 2.2); return (norm(tube(norm(y), 4.)) * .7 + .7 * sine(f)) * aenv(d, .003, .22, .5, r) * (.5 + .5 * v)
def donk(m, d, v): r = .1; n = d + r; t = T(n); i = 7.5 * v * np.exp(-t / .03) + .5; y = np.sin(2 * np.pi * np.cumsum(np.full(len(t), hz(m))) / SR + i * np.sin(2 * np.pi * np.cumsum(np.full(len(t), hz(m) * 2.)) / SR)); return norm(tube(y, 3.)) * aenv(d, .001, .11, .22, r) * (.5 + .5 * v)
def italo(m, d, v): r = .05; n = d + r; t = T(n); f = np.full(len(t), hz(m)); o = pulse(f, .5 - .12 * np.exp(-t / .1)) + .7 * saw(f * .997); y = ladder(o, hz(m) * 4 + 7000 * v * np.exp(-t / .055), .38, 1.2); return norm(tube(norm(y), 2.5)) * aenv(d, .001, .13, .3, r) * (.5 + .5 * v)
def acid(score, root, bpm, total, base=170, sweep=2600, res=.93, drive=5., open_=None):
    """A mono line with slides and accents; open_ is a slow curve 0..1 over the whole loop."""
    f, g, a, on = mono(score, root, bpm, total, .055, .72); o = np.linspace(0, 1, total) * 0 + .5 if open_ is None else open_; c = base * (1 + 5 * o) + sweep * (.35 + .9 * o) * np.exp(-on / (.05 + .11 * (1 - a) + .05 * o)) * (.3 + a); x = .5 * saw(f) + .5 * pulse(f, .47)
    y = circ(lambda z: z, x); k = N(.5); y = ladder(np.concatenate([x[-k:], x]), np.concatenate([c[-k:], c]), np.concatenate([(res * (.82 + .18 * a))[-k:], res * (.82 + .18 * a)]), .9)[k:]
    y = y * smooth(g * (.6 + .4 * a), 2.5); return norm(peakeq(sat(norm(y), drive), 900, 3, .8))
def reese(score, root, bpm, total, cut_=1000, move=.5, det=.011):
    f, g, a, on = mono(score, root, bpm, total, .03, .92); n = total; w = 2 * np.pi * np.arange(n) / n; y = np.stack([saw(f * (1 + det * s)) + saw(f * (1 - det * .7 * s)) + .5 * pulse(f, .5) for s in (1, -1)], 1); c = cut_ * (1 + move * np.sin(4 * w)) * (.7 + .9 * a * np.exp(-on / .12)); y = np.stack([ladder(y[:, k], c, .28, 2.) for k in (0, 1)], 1); y = monolow(sat(norm(y), 4.), 180) * smooth(g, 4)[:, None]; return norm(norm(y) * .8 + st(sine(f) * smooth(g, 4)) * .7)
def subline(score, root, bpm, total, h=.15): f, g, a, on = mono(score, root, bpm, total, .03, .9); return st(tube(sine(f) + h * sine(f * 2), 1.4) * smooth(g * (.7 + .3 * a), 5))
# Helsinki
def glass(m, d, v):
    """Struck glass over a plucked string: FM with a sine an odd fifth above, and a little breath of ice."""
    r = 1.3; n = d + r; t = T(n); w = 2 * np.pi * hz(m) * t; i = 1.8 * v * np.exp(-t / .16); y = np.sin(w + i * np.sin(w * 3.0 + .8 * np.exp(-t / .03) * np.sin(w * 7.02))) * np.exp(-t / .34) + .35 * np.sin(2 * w + .6 * v * np.exp(-t / .05) * np.sin(w * 5)) * np.exp(-t / .18)
    k = kantele(hz(m) / 2 ** (0), min(n, 1.6), .5 + .3 * v, 1.1); k = st(k); z = st(y) * .75; z[:len(k)] += norm(k)[:len(z)] * .4; h = hp(ns(.03), 6000) * dec(.03, .02)[:, None]; z[:len(h)] += h * .1 * v; return z * np.exp(-np.clip(t - d - .1, 0, None) / .25)[:, None] * ar(len(t), .0008, .08)[:, None] * (.45 + .55 * v)
def aurora(m, d, v): r = .35; n = d + r; t = T(n); f = np.full(len(t), hz(m)) * (1 + .0025 * np.sin(2 * np.pi * 5.1 * t) * np.clip(t / .5 - .4, 0, 1)); y = supersaw(f, 7, .13); y = st(y); y = np.stack([ladder(y[:, k], 1100 + 5200 * v * (.35 + .65 * np.exp(-t / .3)), .14, .8) for k in (0, 1)], 1); a = hp(ns(n), 7000) * .03; return (norm(y) + a) * aenv(d, .006, .5, .72, r)[:, None] * (.5 + .5 * v)
def juno(m, d, v): r = .5; n = d + r; t = T(n); f = np.full(len(t), hz(m)); o = pulse(f, .5 + .32 * np.sin(2 * np.pi * .6 * t + m)) + .8 * saw(f) + .5 * pulse(f / 2, .5); y = ladder(o, 900 + 5200 * v * np.exp(-t / .35), .16, .7); return chorus(norm(y), .55, .0028, .008, .55)[:len(t)] * aenv(d, .004, .6, .6, r)[:, None] * (.5 + .5 * v)
def organ(m, d, v): r = .05; n = d + r; t = T(n); y = sum(sine(np.full(len(t), hz(m) * k)) * a * np.exp(-t / tt) for k, a, tt in ((.5, .5, 9), (1, 1., 9), (1.5, .45, .5), (2, .55, 1.2), (3, .4, .14), (4, .25, .09), (6, .2, .03))); return norm(tube(y / 2.5, 1.7)) * aenv(d, .001, .2, .5, r) * (.45 + .55 * v)
def pad_(notes, d, bright=1., move=.3):
    n = int(round(d * SR)); w = 2 * np.pi * np.arange(n) / n; y = 0
    for i, m in enumerate(notes): y = y + st(supersaw(np.full(n, hz(m)), 7, .16)) * np.array([1 - .3 * np.sin(i * 2.2), 1 + .3 * np.sin(i * 2.2)])
    c = 1700 * bright * np.exp(move * np.sin(w * 1 - 1.2)); return chorus(norm(np.stack([ladder(y[:, k], c * (1 + .06 * k), .1, .5) for k in (0, 1)], 1)), .23, .004, .012, .5)[:n]
# Berlin
def stabb(m, d, v): r = .09; n = d + r; t = T(n); f = np.full(len(t), hz(m)); o = np.stack([pulse(f * (1 + .004 * s), .5) + saw(f * (1 - .006 * s)) + .7 * saw(f * 2.01) for s in (1, -1)], 1); y = np.stack([ladder(o[:, k], 260 + 5200 * v * np.exp(-t / .05), .45, 2.5) for k in (0, 1)], 1); return norm(sat(norm(y), 4.)) * aenv(d, .001, .09, .25, r)[:, None] * (.45 + .55 * v)
def steel(m, d, v):
    """Two operators eating their own output: a bent sheet of metal that still holds the note."""
    r = .16; n = d + r; t = T(n); y = np.stack([fm(np.full(len(t), hz(m) * (1 + .002 * s)), 2. if v < .9 else 3., .8 + (4 * v if v < .9 else 3.2) * np.exp(-t / .06), None, .35) + .3 * fm(np.full(len(t), hz(m)), 1.414, 5, None, .5) * np.exp(-t / .016) for s in (1, -1)], 1); y = sat(norm(y), 3.); y = bp(y, 110, 7500, 1); return norm(y) * aenv(d, .001, .12, .28, r)[:, None] * (.45 + .55 * v)
def hoover(m, d, v):
    r = .16; n = d + r; t = T(n); b = 2 ** ((-7 * min(1., d / .3) * np.exp(-t / min(.03, .1 * d)) + .12 * np.sin(2 * np.pi * 6 * t)) / 12); o = []
    for s in (1, -1): f = hz(m) * b; o.append(sum(pulse(f * k * (1 + .006 * s * j), .5 + .42 * np.sin(2 * np.pi * (3.1 + j) * t + j)) for j, k in enumerate((.5, 1, 1, 2))) + .8 * saw(f * (1 - .009 * s)))
    y = np.stack([ladder(x, 5200 + 3000 * v, .1, 1.) for x in o], 1); return norm(chorus(sat(norm(y), 3.), 1.1, .004, .008, .6)[:len(t)]) * aenv(d, .004, .5, .8, r)[:, None] * (.5 + .5 * v)
def inverter(m, d, v):
    """The motor of a metro train: the grid chopped into pulses, so the note arrives with sidebands and a growl underneath."""
    r = .05; n = d + r; t = T(n); f = hz(m); w = 2 * np.pi * f * t; lo = 2 * np.pi * f / 8 * t; y = np.sign(np.sin(w) - .55 * np.sin(lo)) * .6 + np.sin(2 * w + 1.3 * np.sin(lo)) * .7 + .5 * np.sin(w); y = bp(y, 120, 6500, 1) + .1 * bp(noise(n), 900, 5000, 1); return norm(ladder(norm(y), 1400 + 3200 * v, .25, 2.)) * aenv(d, .012, .5, .8, r) * (.5 + .5 * v)


# ------------------------------------------------------------------ voices
_v = {}
def _an(name):
    if name not in _v:
        w = wave.open(f'{HERE}/voice/hxb/{name}.wav'); x = np.frombuffer(w.readframes(w.getnframes()), '<i2') / 32768.; k = w.getframerate()
        if k != FS: x = resample_poly(x, 441, 320); h = hp_fs(x, 5200); x = x + .0 * h
        q = np.where(np.abs(x) > .012 * np.abs(x).max())[0]; x = x[max(0, q[0] - 200):q[-1] + 500]; x = x / np.abs(x).max()
        f, t = pw.harvest(x, FS, 60, 420, FP); f = pw.stonemask(x, f, t, FS); sp = pw.cheaptrick(x, f, t, FS); ap = pw.d4c(x, f, t, FS, threshold=.3); _v[name] = f, sp, ap
    return _v[name]
def hp_fs(x, f): return sosfilt(butter(2, f / (FS / 2), 'high', output='sos'), x)
def say(name, note=None, d=None, scale=1., breath=.12, tilt=1.2, whisper=False, shift=0., flat=0., drop=0.):
    """Speak one chunk. note: sing it on that pitch. d: seconds to fill, stretched mostly in the vowels. scale > 1: smaller throat.
    flat 0..1: how much of the natural melody is taken away. Returns (sound, seconds from its start to the first vowel)."""
    f, sp, ap = _an(name); n = len(f); vo = f > 0; md = np.exp(np.log(f[vo]).mean()) if vo.any() else 150.; pw_ = sp.sum(1); steady = np.where(vo, 1., .15)
    m = n if d is None else max(8, int(round(d * 1000 / FP))); w = np.cumsum(1 / np.where(steady > .5, m / n if m > n else max(m / n, .3), 1.)) if False else None
    if m == n: src = np.arange(n) * 1.
    else:
        extra = m - n; per = np.clip(1 + extra * steady / steady.sum(), .25, None); c = np.concatenate([[0], np.cumsum(per)]); src = np.interp(np.linspace(0, c[-1], m, endpoint=False), c, np.arange(n + 1))
    src = np.clip(gaussian_filter1d(src, 1.) if m > 12 else src, 0, n - 1.001); i = src.astype(int); w = (src - i)[:, None]; SP = np.exp(np.log(sp[i] + 1e-14) * (1 - w) + np.log(sp[i + 1] + 1e-14) * w); AP = np.clip(ap[i] * (1 - w) + ap[i + 1] * w, 1e-3, 1.); V = vo[i]
    full = np.interp(np.arange(n), np.where(vo)[0], f[vo]) if vo.any() else np.full(n, md); F = np.interp(src, np.arange(n), full); r = dsp.rng; tt = np.arange(m) * FP / 1000
    if note is not None: F = hz(note) * (F / md) ** .06 * 2 ** ((-.8 * np.exp(-tt / .035) + .14 * np.sin(2 * np.pi * 5.4 * tt) * np.clip((tt - .22) / .2, 0, 1)) / 12)
    else: F = md * (F / md) ** (1 - flat)
    F = F * 2 ** ((shift - drop * (np.arange(m) / m) ** 1.5) / 12) * np.exp(.004 * gaussian_filter1d(r.standard_normal(m), 5) * 3); y = _render(np.where(V, F, 0), _tract(SP, scale, tilt), AP, breath, whisper); y = y * ar(len(y), .002, .015); y = hp(norm(y), 85)
    e = env(np.abs(y), .003, .09); y = norm(sat(norm(y * (np.maximum(e, .04) / e.max()) ** -.35), 1.4)); p = pw_[i] * V; on = int(np.argmax(p > .3 * p.max())) * FP / 1000 if V.any() else 0.
    return y, on
def words(line, bpm, total, fx=None, **k):
    """line: [(step, chunk, options)]. Every chunk is placed so that its vowel, not its consonant, lands on the step."""
    s = 15 / bpm; o = np.zeros((total + N(6), 2))
    for step, name, *op in line:
        q = dict(k); q.update(op[0] if op else {}); g = q.pop('g', 1.); pn = q.pop('pan', 0.); L = q.pop('len', None)
        if L: q['d'] = L * s
        y, on = say(name, **q); a = N(step * s) - N(on); y = pan(y, pn) * g
        if fx: y = fx(y)
        if a < 0: a += total
        o[a:a + len(y)] += y[:len(o) - a]
    return fold(o, total)
def crowd(d, k=26, names=None, lo=.8, hi=1.25):
    """A room full of people, both languages at once, nobody in particular."""
    names = names or [n[:-4] for n in sorted(os.listdir(f'{HERE}/voice/hxb'))]; o = np.zeros((N(d) + N(6), 2)); L = N(d)
    long_ = [n for n in names if n.split('_')[1] in ('gleis', 'keinelichter', 'juna', 'aamu', 'eikelloja', 'morgen', 'naechste', 'seuraava', 'ovet', 'einsteigen')]
    for i in range(k):
        p = rn(-1, 1); sc = rn(lo, hi); t = -rn(0, 2.); far = rn(.25, 1.)
        while t < d:
            nm = str(dsp.rng.choice(long_ if dsp.rng.random() < .75 else names)); y, _ = say(nm, scale=sc, shift=rn(-5, 4) + (-7 if sc < .95 else 0), breath=.2, tilt=-1.5); a = N(t); y = lp(pan(y, p), 1500 + 5000 * far) * far
            if a < 0: y = y[-a:]; a = 0
            o[a:a + len(y)] += y[:max(0, len(o) - a)]; t += len(y) / SR + rn(.1, 1.6)
    return o


# ------------------------------------------------------------------ desk
_k = {}
def loud(x):
    """Loudness after BS.1770, without the gate: what a meter reads for a loop."""
    x = st(x); y = shelf(x, 1500, 4.); y = hp(y, 38, 2); return -.691 + 10 * np.log10((y ** 2).mean(0).sum() + 1e-12)
def lloud(x, w=.4):
    """Loudness of the loudest stretches only, so that sparse parts are not mistaken for quiet ones."""
    x = st(x); n = N(w); x = x if len(x) >= n else np.concatenate([x, np.zeros((n - len(x), 2))]); y = hp(shelf(x, 1500, 4.), 38, 2); k = max(1, len(y) // n); p = (y[:k * n] ** 2).sum(1).reshape(k, n).mean(1); p = np.sort(p)[::-1]; return -.691 + 10 * np.log10(p[:max(1, k // 4)].mean() + 1e-12)
def level(x, db_): return x * 10 ** ((db_ - lloud(x)) / 20)
BANDS = np.array([31.5, 63, 125, 250, 500, 1000, 2000, 4000, 8000, 16000]); CLUB = np.array([-7., 0, -3.2, -7.5, -9.5, -11., -12.5, -14.5, -17., -23.])      # octave levels of a loud club master, against its 63 Hz octave
def octaves(x): P = (np.abs(np.fft.rfft(st(x), axis=0)) ** 2).sum(1); f = np.fft.rfftfreq(len(x), 1 / SR); v = np.array([10 * np.log10(P[(f >= b / 2 ** .5) & (f < b * 2 ** .5)].sum() + 1e-12) for b in BANDS]); return v
def balance(x, amount=.6, most=4., ref=CLUB):
    """Broad, gentle correction towards a club master, at most a few dB, linear phase and round the loop."""
    v = octaves(x); d = ref - v; d -= np.average(d[1:9]); d = np.clip(d * amount, -most, most); f = np.fft.rfftfreq(len(x), 1 / SR); g = 10 ** (np.interp(np.log2(np.maximum(f, 20)), np.log2(BANDS), d) / 20); return np.fft.irfft(np.fft.rfft(x, axis=0) * g[:, None], len(x), axis=0)
def gluebus(x, amt=2.5, at=.012, re=.14):
    a = np.abs(x).max(1); a = np.concatenate([a[-N(.6):], a]); e = 20 * np.log10(env(a, at, re) + 1e-6)[N(.6):]; th = np.percentile(e, 55); g = -np.clip(e - th, 0, None) * .45; g = np.clip(g, -amt * 1.6, 0); return x * (10 ** (g / 20))[:, None]
def limit(x, target=-8.5, ceil=.88):
    """Clip, then look ahead: as loud as asked, no pumping, nothing above the ceiling."""
    for _ in range(3):
        y = x * 10 ** ((target - loud(x)) / 20); y = clip(y / ceil, 1.) * ceil; a = np.abs(y).max(1); la = N(.0012); a = np.roll(a, -la); g = env(np.maximum(np.concatenate([a[-N(.3):], a]), ceil), .0004, .05)[N(.3):]; y = y * (ceil / g)[:, None]; x = y
        if abs(loud(y) - target) < .3: break
    return y
def out(x, n=None, peak=None, circular=True):
    """To 44.1 kHz. Circular for loops, so that not even the resampler knows where the loop starts. peak None keeps the level."""
    x = st(x)
    if circular: k = min(len(x), 4410 * 2) // 2 * 2; y = resample_poly(np.concatenate([x[-k:], x, x[:k]]), 1, 2, axis=0)[k // 2:k // 2 + len(x) // 2]
    else: y = resample_poly(np.concatenate([x, np.zeros((64, 2))]), 1, 2, axis=0)[:(len(x) + 1) // 2]
    if peak is not None: y = y * 10 ** (peak / 20) / np.abs(resample_poly(y, 4, 1, axis=0)).max()
    return y


# ------------------------------------------------------------------ MIDI
def midi(path, tracks, bpm=None, tempo=None, beats=32):
    """tracks: [(name, [(beat, length, note, velocity)])]. tempo: [(beat, bpm)] for a tempo map."""
    PPQ = 480; vl = lambda v: bytes([v]) if v < 128 else vl(v >> 7)[:-1] + bytes([(v >> 7) & 127 | 128, v & 127]) if v < 16384 else bytes([v >> 14 & 127 | 128, v >> 7 & 127 | 128, v & 127])
    def trk(ev): ev = sorted(ev, key=lambda e: (e[0], e[1])); b = b''; t = 0; 
    def chunk(name, ev):
        b = b'\0\xff\x03' + bytes([len(name)]) + name.encode(); t = 0
        for a, _, m in sorted(ev, key=lambda e: (e[0], e[1])): b += vl(a - t) + m; t = a
        b += vl(max(0, int(beats * PPQ) - t)) + b'\xff\x2f\0'; return b'MTrk' + struct.pack('>I', len(b)) + b
    c = [chunk('tempo', [(int(b * PPQ), 0, b'\xff\x51\x03' + struct.pack('>I', int(round(6e7 / v)))[1:]) for b, v in (tempo or [(0, bpm)])])]
    for i, (nm, no) in enumerate(tracks):
        ev = []
        for b, l, n, v in no: a = int(round(b * PPQ)); e = int(round((b + l) * PPQ)); ev += [(a, 1, bytes([0x90, int(n), int(np.clip(v, 1, 127))])), (max(a + 1, e), 0, bytes([0x80, int(n), 0]))]
        c.append(chunk(nm, ev))
    open(path, 'wb').write(b'MThd' + struct.pack('>IHHH', 6, 1, len(c), PPQ) + b''.join(c))
def notes(score, root, steps, legato=.9):
    ev, L = toks(score); return [((r * L + i) / 4, n / 4 * (.45 if sh else 1.02 if False else legato), root + v, 122 if ac else 52 if gh else 96) for r in range(int(np.ceil(steps / L))) for i, n, v, ac, sl, sh, gh in ev if r * L + i < steps]
