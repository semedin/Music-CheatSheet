"""Models of natural materials: fire, wood, stone, water, wind, leaves and thunder. Everything is stereo unless noted."""
import numpy as np
import dsp
from dsp import *
from nature import *
from numba import njit


def rn(a, b): return dsp.rng.uniform(a, b)
def lrn(a, b): return np.exp(dsp.rng.uniform(np.log(a), np.log(b)))
def ns(d): return np.stack([noise(d), noise(d)], 1)
def E(x, e):
    if len(e) != len(x): e = np.concatenate([e, np.full(max(0, len(x) - len(e)), e[-1])])[:len(x)]
    return x * (e[:, None] if x.ndim == 2 else e)
def times(n, dens):
    """n random moments in 0..1, distributed like the curve dens."""
    c = np.cumsum(np.maximum(dens, 0)); return np.interp(dsp.rng.random(n) * c[-1], c, np.linspace(0, 1, len(c)))


@njit(cache=True)
def _bursts(n, s, amp, f, q, t60, att, pl, pr, sr, seed):
    """Short noise bursts, each through a resonance of its own."""
    np.random.seed(seed); y = np.zeros((n, 2))
    for i in range(len(s)):
        g = np.tan(np.pi * min(f[i], sr * .45) / sr); k = 1 / q[i]; d = 1 / (1 + g * (g + k)); a = 0.; b = 0.; dc = 10 ** (-3 / (t60[i] * sr)); e = 1.; na = max(1, int(att[i] * sr)); m = int(t60[i] * sr * 1.2) + na
        for j in range(m):
            z = s[i] + j
            if z >= n: break
            if j < na: w = (j + 1) / na
            else: e *= dc; w = e
            x = np.random.normal() * w; v1 = d * (a + g * (x - b)); v2 = b + g * v1; a = 2 * v1 - a; b = 2 * v2 - b
            v = v1 * k * amp[i]; y[z, 0] += v * pl[i]; y[z, 1] += v * pr[i]
    return y


def bursts(d, t, amp, f, q=1.2, t60=.01, att=.0002, spread=1.):
    n = len(t); o = lambda v: np.broadcast_to(np.asarray(v, float), n).copy(); p = (dsp.rng.uniform(-spread, spread, n) + 1) * np.pi / 4; f, t60 = o(f), o(t60)
    amp = o(amp) * np.sqrt(8000 / np.maximum(f / o(q), 50))                       # a narrow band of noise carries less energy
    return _bursts(N(d), (np.asarray(t) * d * SR).astype(np.int64), amp, f, o(q), t60, o(att), np.cos(p) * 1.19, np.sin(p) * 1.19, SR, int(dsp.rng.integers(1 << 30)))


def drip(f, d=.1, rise=.06):
    """A drop that lands on its note: the chirp comes first, the pitch then holds."""
    t = T(d); return sine(f * (1 - .45 * np.exp(-t / .003) + rise * (t / d) ** 2)) * dec(d, d * .9) * ar(len(t), .0008, .004)
def fade(d, part=.3): u = np.arange(N(d)) / N(d); return (np.clip((1 - u) / part, 0, 1) ** 2)[:, None]
# ------------------------------------------------------------------ fire
def crackle(d, rate, lo=1000, hi=11000, env=None, heavy=1.1, big=.7):
    """Wood gas escaping: dry clicks of a few milliseconds, mostly faint, now and then a loud pop with a body."""
    n = max(1, dsp.rng.poisson(rate * d)); e = np.ones(64) if env is None else env; t = times(n, e); a = np.minimum(dsp.rng.pareto(heavy, n) + .1, 18)
    f = np.exp(dsp.rng.uniform(np.log(lo), np.log(hi), n)); y = bursts(d, t, a, f, dsp.rng.uniform(.5, 1.6, n), .002 + .012 * dsp.rng.random(n) ** 2 * (1 + a / 12), .00004)
    k = a > 5; m = int(k.sum())
    if m: y += bursts(d, t[k], a[k] * .5 * big, dsp.rng.uniform(250, 900, m), 1.4, dsp.rng.uniform(.015, .04, m), .0003)
    return y


def flames(d, env=None, size=1., flap=1.):
    """The air above a fire: a low roar torn by turbulence, with flaps when a tongue lets go."""
    u = np.stack([np.exp(.9 * wander(d, 3) + .7 * wander(d, 9) + .45 * wander(d, 24)) for _ in (0, 1)], 1); w = lp(ns(d), 420 / size, 1); w = hp(w, 28 / size, 2) * u
    y = norm(w) + .16 * norm(bp(ns(d), 500, 2600, 1) * u ** 1.4)
    if flap:
        k = max(2, dsp.rng.poisson(5 * d)); y += .5 * flap * norm(bursts(d, dsp.rng.random(k), dsp.rng.random(k) ** 2, dsp.rng.uniform(60, 240, k), .8, dsp.rng.uniform(.06, .22, k), .03, .6))
    return y if env is None else E(y, env)


def fire(d, env=None, rate=110, size=.8, roar=.15, pops=1.):
    e = np.ones(N(d)) if env is None else env
    return norm(crackle(d, rate, env=e)) * pops + E(norm(flames(d, None, size)) * roar + norm(hp(ns(d) * np.exp(.6 * wander(d, 11))[:, None], 2500, 1)) * .1, e)


# ------------------------------------------------------------------ wood
PLANK = (1, 2.572, 4.644, 6.984, 9.723, 12.)                                          # beam modes of a real, thick bar
LOG = (1, 1.83, 2.41, 3.12, 4.05, 5.3, 6.9, 8.8)
def timber(f, q=20, amp=1., ms=1.2, d=None, modes=LOG, hollow=None, dull=.5, hard=.45):
    """A piece of wood being struck. Wood loses its highs fast: every mode rings for the same number of cycles."""
    fr = np.array(modes) * f * np.exp(dsp.rng.normal(0, .025, len(modes)) * (np.arange(len(modes)) > 0)); t = 2.2 * q / fr * dsp.rng.uniform(.7, 1.2, len(modes)); d = d or max(.05, t[0] * 1.3)
    y = strike(fr, t, [i ** -dull * dsp.rng.uniform(.6, 1.2) for i in range(1, len(modes) + 1)], d, ms, max(120, f * .7), min(12000, 3500 + f * 5), hard)
    if hollow: h = np.zeros(len(y)); k = hit(4, 60, 1500)[:len(y)]; h[:len(k)] = k; y = norm(y) * .7 + norm(svf(h, hollow, 12, 'bp')) * .6
    return y * amp


def splinter(d, n=26, env=None, lo=900, hi=7000, bodies=3, f=400):
    """Fibres letting go one after another, some of them taking the whole plank with them."""
    e = np.linspace(.3, 1, 64) if env is None else env; t = np.sort(times(n, e)); a = dsp.rng.pareto(1.3, n) + .2; a = np.minimum(a, 7)
    y = bursts(d, t, a, np.exp(dsp.rng.uniform(np.log(lo), np.log(hi), n)), dsp.rng.uniform(.8, 3, n), dsp.rng.uniform(.004, .022, n), .00005, .7); o = [(norm(y), 0, .8)]
    for i in np.argsort(-a)[:bodies]: o.append((pan(timber(f * lrn(.6, 2.2), 24, ms=.6, hard=.9), rn(-.6, .6)), t[i] * d, .7 * rn(.5, 1)))
    return mix(*o)


@njit(cache=True)
def _slip(n, rate, jit, sr, seed):
    np.random.seed(seed); y = np.zeros(n); p = 0.; nx = 1.
    for i in range(n):
        p += rate[i] / sr
        if p >= nx: y[i] = .5 + np.random.random(); nx = p + max(.15, 1 + np.random.normal() * jit)
    return y
def creak(d, rate, body=(560, 910, 1380, 2050, 2900, 4100), q=16, jit=.12, env=None, tone=.5):
    """Stick and slip: the joint grips, gives, grips again. rate is slips per second, as a curve."""
    r = np.broadcast_to(np.asarray(rate, float), N(d)).copy() if np.ndim(rate) == 0 else rate; s = _slip(N(d), r, jit, SR, int(dsp.rng.integers(1 << 30))); s = np.convolve(s, hit(.35, 300, 9000), 'same') if len(s) < 4000 else fftconvolve(s, hit(.4, 300, 9000))[:len(s)]
    y = np.zeros((len(s), 2))
    for i, b in enumerate(body): y += pan(svf(s, b * np.exp(.05 * wander(d, 2)) * (r / r.mean()) ** (.25 * tone), q * (1 + .2 * i), 'bp') * (.85 ** i), .5 * np.sin(i * 2.1))
    y = hp(norm(y), 380, 2) + .3 * norm(st(hp(s, 2500)))                          # a joint is small: nothing below the wood itself
    return y if env is None else E(y, env)


# ------------------------------------------------------------------ stone
def stone(f=1500, size=1., amp=1., hard=.8, d=None, n=14, q=34):
    """Stone on stone: a dense knot of high modes that is gone in a few hundredths of a second."""
    fr = f * np.sort(np.exp(dsp.rng.uniform(.12, 1.9, n))); fr[0] = f; t = 2.2 * q / fr * dsp.rng.uniform(.5, 1.3, n) * size ** .5; d = d or .02 + t.max()
    y = strike(fr, t, dsp.rng.uniform(.3, 1, n) * (fr / f) ** -.35, d, .5, 700, 14000, hard); return norm(y) * amp


def gravel(d, rate, lo=1400, hi=6500, env=None, heavy=1.5, wet=0., spread=1.):
    """Many pebbles, each a tiny stone of its own."""
    e = np.ones(64) if env is None else env; n = max(1, dsp.rng.poisson(rate * d)); t = times(n, e); a = np.minimum(dsp.rng.pareto(heavy, n) + .15, 9); f = np.exp(dsp.rng.uniform(np.log(lo), np.log(hi), n))
    y = bursts(d, t, a, f, 9, .004 + 14 / f, .00004, spread); y = y + .7 * bursts(d, t, a, f * dsp.rng.uniform(1.5, 2.6, n), 12, .003 + 9 / f, .00004, spread) + .5 * bursts(d, t, a, 5200, .7, .0025, .00003, spread)
    return norm(y)


def rubble(d, env, big=8, f=(180, 700)):
    """Boulders going down: thuds, knocks and a skin of gravel."""
    y = [(gravel(d, 420, env=env, heavy=1.2), 0, .5), (norm(E(lp(ns(d) * np.exp(1.1 * wander(d, 13))[:, None], 170, 2), env)), 0, .8)]
    for t in np.sort(times(big, env)):
        s = lrn(*f); a = np.interp(t, np.linspace(0, 1, len(env)), env); y += [(pan(stone(s * 2.4, 2.2, hard=.7), rn(-.8, .8)), t * d, .55 * rn(.4, 1) * a ** .5), (pan(thud(s * .22, .3), rn(-.4, .4)), t * d, .75 * rn(.5, 1) * a ** .5)]
    y = mix(*y); return y * fade(len(y) / SR, .2)


def thud(f, d=.35, drop=1.1, dirt=.35):
    """Mass meeting the ground."""
    t = T(d); y = sine(f * (1 + drop * np.exp(-t / .016))) * dec(d, d * .85) * ar(len(t), .0008, .02); n = lp(noise(d), f * 9, 1) * dec(d, d * .22); return norm(norm(y) + dirt * norm(n))


def grind(d, speed, f=(420, 900, 1700, 2900, 4600), env=None):
    """Granite dragged over granite: grit catching at a rate that follows the speed."""
    v = np.broadcast_to(np.asarray(speed, float), N(d)); c = np.stack([noise(d) * (dsp.rng.random(N(d)) < 900 * v / SR) * dsp.rng.pareto(2., N(d)) for _ in (0, 1)], 1); y = np.zeros_like(c)
    for i, b in enumerate(f): y += svf(c, b * np.exp(.18 * wander(d, 6)), 6, 'bp') * .85 ** i
    y = norm(y) + .5 * norm(lp(ns(d) * np.exp(1. * wander(d, 18))[:, None], 200, 2)); return y if env is None else E(y, env)


# ------------------------------------------------------------------ water
@njit(cache=True)
def _bub(n, s, r, a, xi, pl, pr, sr):
    y = np.zeros((n, 2))
    for i in range(len(s)):
        f = 3. / r[i]; d = .13 / r[i] + .0072 * r[i] ** -1.5; m = int(min(6.9 / d, .5) * sr); sg = xi[i] * d; p = 0.
        for j in range(m):
            z = s[i] + j
            if z >= n: break
            t = j / sr; p += f * (1 + sg * t) / sr
            if p > 1e9: break
            v = a[i] * np.sin(2 * np.pi * p) * np.exp(-d * t) * min(1., j / (.0006 * sr)); y[z, 0] += v * pl[i]; y[z, 1] += v * pr[i]
    return y
def bubbles(d, rate, rmin=.0006, rmax=.006, env=None, gamma=1.6, rise=.1, spread=1., size=None):
    """Air caught under water. A bubble of radius r metres rings at 3/r Hz and climbs as it nears the surface."""
    e = np.ones(64) if env is None else env; n = max(1, dsp.rng.poisson(rate * d)); t = times(n, e); u = dsp.rng.random(n) ** gamma; r = rmin * (rmax / rmin) ** u
    if size is not None: r = r * np.interp(t, np.linspace(0, 1, len(size)), size)
    p = (dsp.rng.uniform(-spread, spread, n) + 1) * np.pi / 4; a = (r / rmax) ** .85 * dsp.rng.random(n) ** 1.5 * np.interp(t, np.linspace(0, 1, len(e)), np.minimum(e, 1)) ** .3
    return _bub(N(d), (t * d * SR).astype(np.int64), r, a, np.where(dsp.rng.random(n) < .5, rise * dsp.rng.random(n), 0.), np.cos(p) * 1.19, np.sin(p) * 1.19, SR)


def stream(d, env=None, rate=4800, big=.25, spray=.5):
    e = np.ones(N(d)) if env is None else env; g = np.exp(.5 * wander(d, 4))
    y = norm(bubbles(d, rate, .0008, .008, e * g, .9, .18)) + big * norm(bubbles(d, rate * .05, .003, .011, e, 1., .25)) + spray * norm(E(hp(ns(d), 850, 1) * np.exp(.18 * wander(d, 8))[:, None], e)); return y


def splash(d=1.2, size=1., deep=1.):
    """Something heavy goes in: slap, cavity, crown falling back."""
    t = T(d); s = norm(bp(ns(.09), 400, 9000 / size, 1) * dec(.09, .06)[:, None]); e = np.exp(-((t - .1 * size) / (.12 * size)) ** 2) + .5 * np.exp(-t / (.3 * size)); c = sine(np.interp(t, (0, .05 * size, .16 * size, d), (260 / size, 90 / size, 190 / size, 210 / size))) * np.exp(-((t - .09 * size) / (.05 * size)) ** 2)
    e = e * fade(d, .5)[:, 0]; return mix((s, 0, .75), (pan(c, 0), 0, .6 * deep), (norm(E(bp(ns(d), 900, 10000, 1) * np.exp(.8 * wander(d, 30))[:, None], e)), 0, .5), (norm(bubbles(d, 900, .0006, .006 * size, e)), 0, .75), (norm(bubbles(d, 30, .004, .013 * size, np.exp(-t / .4), 1., .4)), .05 * size, .45))[:N(d)] * fade(d, .3)


# ------------------------------------------------------------------ wind, leaves, thunder
def wind(d, speed=None, low=115, high=460, howl=.08, spread=.7):
    """Gusts: when the air moves faster it gets louder, brighter and starts to whistle."""
    v = np.ones(N(d)) if speed is None else speed; o = []
    for s in (-1, 1):
        g = v * np.exp(.22 * wander(d, .7) + .16 * wander(d, 2.3) + .1 * wander(d, 7)); w = noise(d); w = lp(w, 2600, 1)
        y = svf(w, low * (high / low) ** np.clip(g, .05, 1.6), .7) * g ** 1.6; y = norm(hp(y, 60, 1)) + howl * sum(norm(svf(noise(d), np.clip(f * (.55 + .45 * g) * np.exp(.04 * wander(d, 3)), 60, 9000), 26, 'bp') * g ** 3) * a for f, a in ((430, .7), (690, 1), (1130, .5)))
        o.append(pan(y, spread * s))
    return norm(o[0] + o[1])


def leaves(d, env=None, rate=900, lo=2200, hi=9500, dry=.5):
    """Leaves and needles touching: soft little brushes, no hard edges."""
    e = np.ones(64) if env is None else env; n = max(1, dsp.rng.poisson(rate * d)); return norm(bursts(d, times(n, e), dsp.rng.random(n) ** 2 + .1, np.exp(dsp.rng.uniform(np.log(lo), np.log(hi), n)), dsp.rng.uniform(.6, 1.4, n), dsp.rng.uniform(.008, .045, n) * (1.3 - dry), .002 + .008 * (1 - dry)))


def thunder(d=5., near=1., crack=1., low=1.):
    """A crooked channel kilometres long bangs everywhere at once; we hear it bend by bend."""
    n = N(d); y = np.zeros((n, 2)); pos = np.zeros(3); k = 1400; step = dsp.rng.normal(0, 1, (k, 3)); step[:, 2] = np.abs(step[:, 2]) + .5; step = np.cumsum(step * .35 + np.repeat(dsp.rng.normal(0, 1, (k // 50, 3)) * np.array([1.6, 1.6, .4]), 50, 0), 0) * 1.15
    for c, ear in enumerate((-9., 9.)):
        q = step - np.array([ear, -160 / near - 40, 0]); r = np.sqrt((q ** 2).sum(1)); t = (r - r.min()) / 343.; i = (t * SR).astype(int) + N(.004); ok = i < n - 1; x = np.zeros(n); np.add.at(x, i[ok], (r.min() / r[ok]) ** 1.1 * dsp.rng.uniform(.3, 1, ok.sum()))
        m = N(.007); w = np.linspace(1, -1, m) * ar(m, .0002, .0004); x = fftconvolve(x, w)[:n]; y[:, c] = x
    u = T(d); y = norm(y); far = lp(y, 260, 1); y = far * .8 + (y - far) * np.exp(-u / (.35 * near))[:, None] * near * .8; rum = norm(lp(ns(d) * np.exp(1.2 * wander(d, 5) + .6 * wander(d, 14))[:, None], 110, 2)) * (np.exp(-u / (d * .3)) * np.minimum(1, u / .05))[:, None]
    y = norm(y) + low * .7 * rum; c = E(norm(crackle(.4, 500, 800, 9000, np.exp(-np.linspace(0, 5, 64)))), dec(.4, .4)); y[:len(c)] += crack * .5 * c[:n]; return norm(y) * fade(d, .35)
