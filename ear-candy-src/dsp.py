"""DSP toolkit. Everything runs at 88.2 kHz and is decimated to 44.1 kHz on export."""
import numpy as np
from numba import njit
from scipy.signal import butter, sosfilt, sosfiltfilt, fftconvolve, oaconvolve, resample_poly

OUT = 44100
SR = OUT * 2
rng = np.random.default_rng(0)


def reseed(s):
    global rng
    rng = np.random.default_rng(s)
    return rng


LEN = None                                  # beats asked for, when a recipe is performed at another length


DUR = None                                  # length factor for free-length sounds: below 1 damped, above 1 ringing
KEY = 0                                     # semitones added to every tuned note


def sec(d): return d * (DUR or 1)
def rep(n, least=2): return max(least, int(round(n * (DUR or 1))))
def bt(beats): return LEN or beats
def many(n, beats, least=6):
    """Event count scaled with length, a little denser when short so that quick versions stay busy."""
    return n if not LEN else max(least, int(n * (LEN / beats) ** .8))


def N(d): return int(round(d * SR))
def T(d): return np.arange(N(d)) / SR
def db(x): return 10 ** (x / 20)
def hz(m): return 440 * 2 ** ((m + KEY - 69) / 12)
def noise(d): return rng.standard_normal(N(d))
def dec(d, t60): return 10 ** (-3 * T(d) / t60)
def line(d, *pts):
    """Piecewise curve from (fraction, value) pairs."""
    x, y = zip(*pts)
    return np.interp(np.linspace(0, 1, N(d)), x, y)
def eline(d, *pts): return np.exp(line(d, *[(a, np.log(b)) for a, b in pts]))


def ar(n, a=.001, r=.005):
    e = np.ones(n)
    na, nr = min(n, max(1, N(a))), min(n, max(1, N(r)))
    e[:na] *= .5 - .5 * np.cos(np.linspace(0, np.pi, na))
    e[-nr:] *= .5 + .5 * np.cos(np.linspace(0, np.pi, nr))
    return e


def _f(x, kind, f, o):
    return sosfilt(butter(o, np.clip(np.array(f) / (SR / 2), 1e-5, .99), kind, output='sos'), x, axis=0)
def lp(x, f, o=2): return _f(x, 'low', f, o)
def hp(x, f, o=2): return _f(x, 'high', f, o)
def bp(x, a, b, o=2): return _f(x, 'band', (a, b), o)


@njit(cache=True)
def _svf(x, f, q, mode, sr):
    y = np.empty_like(x); a = 0.; b = 0.
    for i in range(len(x)):
        g = np.tan(np.pi * min(f[i], sr * .45) / sr); k = 1 / q[i]
        d = 1 / (1 + g * (g + k))
        v1 = d * (a + g * (x[i] - b)); v2 = b + g * v1
        a = 2 * v1 - a; b = 2 * v2 - b
        y[i] = v2 if mode == 0 else (v1 * k if mode == 1 else x[i] - k * v1 - v2)
    return y


def svf(x, f, q=1., mode='lp'):
    n = len(x)
    f = np.broadcast_to(np.asarray(f, float), n).copy()
    q = np.broadcast_to(np.asarray(q, float), n).copy()
    m = {'lp': 0, 'bp': 1, 'hp': 2}[mode]
    if x.ndim == 2:
        return np.stack([_svf(x[:, c].copy(), f, q, m, SR) for c in (0, 1)], 1)
    return _svf(np.ascontiguousarray(x), f, q, m, SR)


def phase(f, d=None):
    if d is not None: f = np.full(N(d), float(f))
    return np.cumsum(f) / SR
def sine(f, d=None, ph=0.): return np.sin(2 * np.pi * (phase(f, d) + ph))


@njit(cache=True)
def _saw(f, p, sr):
    y = np.empty_like(f)
    for i in range(len(f)):
        dt = f[i] / sr; p += dt; p -= np.floor(p); v = 2 * p - 1
        if p < dt: u = p / dt; v -= u + u - u * u - 1
        elif p > 1 - dt: u = (p - 1) / dt; v -= u * u + u + u + 1
        y[i] = v
    return y


def saw(f, d=None):
    f = np.full(N(d), float(f)) if d is not None else np.asarray(f, float)
    return _saw(f, rng.random(), SR)
def pulse(f, w=.5):
    f = np.asarray(f, float); p = rng.random()
    return _saw(f, p, SR) - _saw(f, (p + w) % 1, SR)
def supersaw(f, n=7, det=.12):
    """Stereo detuned stack; det in semitones."""
    out = np.zeros((len(f), 2))
    for i in range(n):
        u = 2 * i / (n - 1) - 1
        out += pan(saw(f * 2 ** (u * det / 12)), u * .9 * (1 if i % 2 else -1))
    return out / np.sqrt(n)


def fm(f, ratio, index, d=None, fb=0.):
    if d is not None: f = np.full(N(d), float(f))
    p = phase(f)
    m = np.sin(2 * np.pi * p * ratio)
    if fb: m = np.sin(2 * np.pi * p * ratio + fb * m)
    return np.sin(2 * np.pi * p + index * m)


def modal(freqs, t60s, amps, d, bend=None):
    d = sec(d); t60s = [q * (DUR or 1) for q in t60s]; t = T(d); y = np.zeros(len(t))
    if bend is not None: bend = np.concatenate([bend, np.full(max(0, len(t) - len(bend)), bend[-1])])[:len(t)]
    ph = t if bend is None else np.cumsum(bend) / SR
    for f, r, a in zip(freqs, t60s, amps):
        if f < 20000:
            y += a * np.sin(2 * np.pi * f * ph + rng.random() * .6) * 10 ** (-3 * t / r)
    return y * ar(len(y), .0002, .003)


def pluck(f, d, bright=.6, t60=1.):
    """Karplus-Strong, done in blocks of one period."""
    d, t60 = sec(d), sec(t60); n = N(d); return _ks(n, SR / f, bright, 10 ** (-3 / (t60 * f)), rng.uniform(-1, 1, int(SR / f) + 2))


@njit(cache=True)
def _ks(n, per, br, g, buf):
    L = len(buf); y = np.zeros(n); lp_ = 0.
    for i in range(n):
        if i < L: x = buf[i]
        else:
            r = i - per; j = int(np.floor(r)); fr = r - j
            x = 0. if j < 0 else y[j] * (1 - fr) + y[min(j + 1, i - 1)] * fr
        lp_ += br * (x - lp_)
        y[i] = lp_ * (g if i >= L else 1.)
    return y


# --- space ---------------------------------------------------------------
def pan(x, p):
    p = np.asarray(p, float); a = (p + 1) * np.pi / 4
    return np.stack([x * np.cos(a), x * np.sin(a)], 1) * 1.1892
def st(x): return x if x.ndim == 2 else np.stack([x, x], 1)
def pad(x, d):
    return np.concatenate([x, np.zeros((N(d),) + x.shape[1:])])


_ir = {}
def ir(t60, dark=.35, size=1.):
    """Decorrelated stereo tail: 8 bands with their own decay and a diffuse onset."""
    k = (round(t60, 3), dark, size)
    if k in _ir: return _ir[k]
    r = np.random.default_rng(int(t60 * 1000) + int(dark * 100) + int(size * 10))
    n = N(t60 * 1.15); t = np.arange(n) / SR; h = np.zeros((n, 2))
    ed = [90, 200, 400, 800, 1600, 3200, 6400, 11000, 17000]
    for i in range(8):
        w = r.standard_normal((n, 2))
        w = sosfilt(butter(2, [ed[i] / (SR / 2), ed[i + 1] / (SR / 2)], 'band', output='sos'), w, axis=0)
        w /= np.sqrt(np.mean(w ** 2))
        rt = t60 * (1.05 - dark * (i / 7) ** 1.3 * 1.9 if dark < .5 else 1.0 * (1 - .93 * (i / 7) ** .7))
        h += w * (10 ** (-3 * t / max(rt, .05)))[:, None] * (.8 - .07 * i)
    h *= (1 - np.exp(-t / (.006 * size)))[:, None]
    for _ in range(14):
        j = N(r.uniform(.003, .045) * size); h[j, r.integers(2)] += r.choice([-1, 1]) * r.uniform(1, 4)
    h /= np.sqrt((h ** 2).sum(0).mean())
    _ir[k] = h; return h


def verb(x, t60=1.2, mix=.3, dark=.35, size=1., pre=0., locut=180, tail=None):
    if DUR: t60, mix = t60 * DUR ** (.6 if DUR > 1 else .9), mix * min(1.25, DUR ** .35)
    x = st(x); h = ir(t60, dark, size)
    s = hp(x, locut)
    w = np.stack([oaconvolve(s[:, c], h[:, c]) for c in (0, 1)], 1)
    if pre: w = np.concatenate([np.zeros((N(pre), 2)), w])
    m = len(w); y = np.zeros((m, 2)); y[:len(x)] += x * (1 - mix * .5)
    # match the wet level to the dry peak, so that mix means the same for every source
    y += w * mix * np.abs(x).max() / (np.abs(w).max() + 1e-9)
    return y if tail is None else y[:len(x) + N(tail)]


def echo(x, time, fb=.55, n=8, mix=.5, lo=300, hi=5000, pong=True, drive=0., drift=0.):
    """Tape-style echo: every repeat goes through the filters (and drive) again."""
    if DUR: n = max(1, int(round(n * DUR))); fb = fb ** (1 / DUR ** .6)
    x = st(x); L = N(time); y = np.zeros((len(x) + L * n + N(.05), 2)); y[:len(x)] = x
    r = x.mean(1)[:, None] * np.ones((1, 2)) if pong else x.copy()
    for i in range(1, n + 1):
        r = lp(hp(r, lo, 1), hi, 1) * fb
        if drive: r = np.tanh(r * drive) / drive
        o = pan(r.mean(1), .8 * (-1) ** i) if pong else r
        s = i * L + int(rng.normal(0, drift) * SR)
        y[s:s + len(o)] += o * mix / fb
    return y


def wide(x, ms=9., amt=.5):
    """Decorrelate the highs with short allpass noise; lows stay mono and the mono sum is intact."""
    x = st(x); m = x.mean(1); k = N(ms / 1000)
    h = rng.standard_normal(k) * np.exp(-np.linspace(0, 5, k)); h /= np.sqrt((h ** 2).sum())
    s = hp(fftconvolve(m, h)[:len(m)], 500) * amt
    return x + np.stack([s, -s], 1)


def chorus(x, rate=.6, depth=.003, base=.009, mix=.5):
    x = st(x); n = len(x); i = np.arange(n); o = np.empty_like(x)
    for c in (0, 1):
        d = (base + depth * np.sin(2 * np.pi * (rate * i / SR + c * .25))) * SR
        o[:, c] = x[:, c] * (1 - mix * .4) + mix * np.interp(i - d, i, x[:, c], left=0)
    return o


# --- colour --------------------------------------------------------------
def sat(x, g=2.): return np.tanh(x * g) / np.tanh(g)
def norm(x, p=1.): return x * p / (np.abs(x).max() + 1e-12)
def fold(x, g): return np.sin(x * g)
def crush(x, bits=6, rate=8000):
    h = max(1, int(SR / rate)); i = (np.arange(len(x)) // h) * h
    q = 2 ** (bits - 1); return np.round(x[i] * q) / q
def ring(x, f): 
    m = np.sin(2 * np.pi * f * np.arange(len(x)) / SR); return x * (m if x.ndim == 1 else m[:, None])


def warp(x, speed):
    """Variable-speed playback, as with a tape: speed is one value or one per output sample."""
    speed = np.asarray(speed, float)
    if speed.ndim == 0: speed = np.full(int(len(x) / speed), float(speed))
    p = np.cumsum(speed) - speed[0]; i = np.arange(len(x))
    if x.ndim == 1: return np.interp(p, i, x, right=0)
    return np.stack([np.interp(p, i, x[:, c], right=0) for c in (0, 1)], 1)
def semis(x, s): return warp(x, 2 ** (s / 12))


def grains(src, d, count, size=(.02, .08), pitch=(0,), pos=None, spread=1., dens=None, rev=.2):
    """Cloud of Hann grains. pos and dens are functions of 0..1."""
    m = src if src.ndim == 1 else src.mean(1)
    y = np.zeros((N(d) + N(size[1] * 2), 2))
    for _ in range(count):
        u = rng.random()
        if dens is not None:
            while rng.random() > dens(u): u = rng.random()
        L = N(rng.uniform(*size)); sp = 2 ** (rng.choice(pitch) / 12); need = int(L * sp) + 2
        c = rng.random() if pos is None else np.clip(pos(u) + rng.normal(0, .03), 0, 1)
        if need >= len(m): continue
        a = int(c * (len(m) - need)); g = np.interp(np.arange(L) * sp, np.arange(need), m[a:a + need])
        if rng.random() < rev: g = g[::-1]
        s = int(u * N(d)); y[s:s + L] += pan(g * np.hanning(L), rng.uniform(-spread, spread)) * rng.uniform(.4, 1)
    return y


def rev(x): return x[::-1].copy()


def mix(*parts):
    """mix((signal, start_seconds, gain), ...)"""
    parts = [(st(p[0]), N(p[1]) if len(p) > 1 else 0, p[2] if len(p) > 2 else 1.) for p in parts]
    y = np.zeros((max(s + len(x) for x, s, _ in parts), 2))
    for x, s, g in parts: y[s:s + len(x)] += x * g
    return y


def formant(src, vowels, d, scale=1., q=11.):
    """Parallel formant bank gliding through a list of vowels."""
    V = {'a': (730, 1090, 2440, 3400), 'e': (530, 1840, 2480, 3500), 'i': (270, 2290, 3010, 3700),
         'o': (570, 840, 2410, 3300), 'u': (300, 870, 2240, 3200), 'y': (240, 1900, 2300, 3300), 'r': (430, 1200, 1600, 3300)}
    x = np.linspace(0, 1, len(vowels)); u = np.linspace(0, 1, len(src)); y = np.zeros(len(src))
    for i, g in enumerate((1., .75, .45, .25)):
        f = np.interp(u, x, [V[v][i] for v in vowels]) * scale if len(vowels) > 1 else np.full(len(src), V[vowels[0]][i] * scale)
        y += svf(src, f, q * (1 + i * .3), 'bp') * g
    return y


def glottal(f): 
    """Sung source: saw with drift, plus breath."""
    n = len(f); w = lp(rng.standard_normal(n), 6); w /= np.abs(w).max() + 1e-9
    s = lp(saw(f * (1 + .006 * w)), 3500, 1)
    return s + .06 * rng.standard_normal(n)


@njit(cache=True)
def _env(a, at, re):
    y = np.empty_like(a); e = 0.
    for i in range(len(a)):
        c = at if a[i] > e else re
        e = a[i] + c * (e - a[i]); y[i] = e
    return y
def env(a, at, re): return _env(a, np.exp(-1 / (at * SR)), np.exp(-1 / (re * SR)))


def master(x, kind):
    """Bring body and tail up behind the transient, limit gently, keep the mono sum safe."""
    x = x / (np.abs(x).max() + 1e-12)
    if kind == 'shot':                      # low-ratio upward compression: longer, more audible tails
        e = env(np.abs(x).max(1), .002, .09); x = x * ((np.maximum(e, 1e-3) / e.max()) ** -.12)[:, None]
        x /= np.abs(x).max()
    w = N(.05); c = np.concatenate([[0], np.cumsum((x ** 2).mean(1))])
    loud = np.sqrt((c[w:] - c[:-w]).max() / w) if len(c) > w else np.sqrt((x ** 2).mean())
    drive = np.clip(-10 - 20 * np.log10(loud), 0, 7)     # peak sits ~10 dB over the loudest 50 ms
    x = x * db(drive)
    a = np.abs(x).max(1); la = N(.0015)     # look-ahead limiter takes half, soft clip rounds the rest
    a = np.roll(a, -la); a[-la:] = 0
    g = env(np.maximum(a, 1.), .0005, .06); x = x / (g ** .5)[:, None]
    y = np.where(np.abs(x) < .7, x, np.sign(x) * (.7 + .3 * np.tanh((np.abs(x) - .7) / .3)))
    m = y.mean(1)[:, None]; s = y - m       # narrow until left/right correlation is comfortably positive
    r = np.sqrt((s ** 2).mean() / ((m ** 2).mean() + 1e-12))
    return m + s * min(1., .8 / (r + 1e-12))


# --- export --------------------------------------------------------------
def finish(x, kind, beats=None, bpm=None, peak=-1., mono=False):
    x = st(x)
    if kind != 'loop': x = master(x, kind)
    if kind == 'loop':
        n = int(round(beats * 60 / bpm * OUT)) * 2
        y = np.zeros((n, 2))
        for i in range(0, len(x), n):       # fold the tail back on to the start: seamless
            c = x[i:i + n]; y[:len(c)] += c
        y = master(np.tile(y, (3, 1)), kind)[n:2 * n]
        sos = butter(2, 24 / (SR / 2), 'high', output='sos')
        t = resample_poly(sosfilt(sos, np.tile(y, (3, 1)), axis=0), 1, 2, axis=0)
        y = t[n // 2: n]
    elif kind in ('to', 'from', 'dry'):     # exact length: ends (to) or starts (from, dry) on the beat
        n = int(round(beats * 60 / bpm * OUT)) * 2
        x = hp(x, 24)
        if kind == 'to':
            x = x[-n:] if len(x) >= n else np.concatenate([np.zeros((n - len(x), 2)), x])
            x = x * ar(n, .01, .004)[:, None]
        else:
            x = x[:n] if len(x) >= n else np.concatenate([x, np.zeros((n - len(x), 2))])
            x = x * ar(n, .0004, min(.3, n / SR * .2) if kind == 'from' else .006)[:, None]
        y = resample_poly(x, 1, 2, axis=0)[:n // 2]
    else:
        x = hp(x, 24); a = np.abs(x).max(1); pk = a.max()
        s = max(0, int(np.argmax(a > pk * db(-46))) - N(.0004))
        e = len(a) - int(np.argmax(a[::-1] > pk * db(-66)))
        x = x[s:e]; x = x * ar(len(x), .0003, min(.06, len(x) / SR * .25))[:, None]
        y = resample_poly(np.concatenate([x, np.zeros((64, 2))]), 1, 2, axis=0)
    if mono: y = y.mean(1, keepdims=True)
    tp = np.abs(resample_poly(y, 4, 1, axis=0)).max()
    return y * db(peak) / tp
