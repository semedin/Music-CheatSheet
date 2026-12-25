"""Physical and spectral building blocks shared by the recipes."""
import numpy as np
import dsp
from dsp import *
from scipy.signal import fftconvolve, oaconvolve


def wander(d, rate=3.):
    """Smooth random curve, roughly -1..1."""
    k = max(4, int(d * rate) + 4); p = dsp.rng.uniform(-1, 1, k)
    u = np.linspace(1, k - 2.001, N(d)); i = u.astype(int); f = u - i
    a, b, c, e = p[i - 1], p[i], p[i + 1], p[np.minimum(i + 2, k - 1)]
    return b + .5 * f * (c - a + f * (2 * a - 5 * b + 4 * c - e + f * (3 * (b - c) + e - a)))


def hit(ms=1.5, lo=300, hi=9000):
    """Broadband contact burst that excites a resonator."""
    return bp(noise(ms / 1000 * 4), lo, hi, 1) * dec(ms / 1000 * 4, ms / 1000 * 3)


def strike(freqs, t60s, amps, d, ms=1.2, lo=300, hi=9000, direct=.4, bend=None):
    """Modal body plus the audible contact that sets it ringing."""
    r = modal(freqs, t60s, amps, d, bend); h = hit(ms, lo, hi)
    w = fftconvolve(r, h / np.sqrt((h ** 2).sum()))[:len(r)] * .6 + r * .4
    y = norm(w); m = min(len(h), len(y)); y[:m] += norm(h)[:m] * direct
    return y


def cloud(d, rate, lo=1500, hi=9000, ring_=.004, streams=12, env=None, spread=1., heavy=1.4):
    """Poisson crackle: independent streams of micro-impacts, each its own resonance and place.
    Amplitudes are heavy-tailed: mostly tiny with a few big ones, as in fire, snow and ice."""
    y = np.zeros((N(d), 2)); n = N(d); r = dsp.rng
    e = np.ones(n) if env is None else env
    for _ in range(streams):
        k = r.poisson(rate * d / streams)
        if not k: continue
        x = np.zeros(n); s = r.integers(0, n, k); s = s[r.random(k) < e[s]]
        x[s] = r.choice([-1, 1], len(s)) * np.minimum(r.pareto(heavy, len(s)) + .15, 14)
        f = np.exp(r.uniform(np.log(lo), np.log(hi)))
        t = T(ring_ * 6); h = np.sin(2 * np.pi * f * t) * 10 ** (-3 * t / (ring_ * 6 * r.uniform(.4, 1)))
        h += .5 * np.sin(2 * np.pi * f * r.uniform(1.4, 2.7) * t) * 10 ** (-3 * t / (ring_ * 2))
        y += pan(oaconvolve(x, h)[:n], r.uniform(-spread, spread))
    return y


def disperse(x, D, tail=.6, fmax=16000):
    """Flexural waves in a plate of ice: high frequencies arrive first, at a delay ~ 1/sqrt(f).
    This is what makes a frozen lake sing."""
    x = pad(x, tail + D / 5); n = len(x)
    f = np.fft.rfftfreq(n, 1 / SR); g = np.clip(f, 30., fmax)          # no negative delays, which would wrap round to the end
    ph = -2 * np.pi * D * (2 * np.sqrt(g) - g / np.sqrt(fmax))
    X = np.fft.rfft(x, axis=0)
    k = np.exp(1j * ph)
    y = hp(np.fft.irfft(X * (k if x.ndim == 1 else k[:, None]), n, axis=0), 45)
    e = ar(n, .0001, .3)
    return y * (e if x.ndim == 1 else e[:, None])


def stretch(x, d, win=.18):
    """Random-phase spectral stretch: freezes any sound into an evolving stereo bed."""
    m = st(x); W = N(win) // 2 * 2; H = W // 4; n = N(d); y = np.zeros((n + W, 2)); w = np.hanning(W)
    m = np.concatenate([np.zeros((W // 2, 2)), m, np.zeros((W, 2))])
    for s in range(0, n, H):
        a = int(s / n * (len(m) - W)); X = np.fft.rfft(m[a:a + W] * w[:, None], axis=0)
        p = np.exp(2j * np.pi * dsp.rng.random(X.shape))
        y[s:s + W] += np.fft.irfft(np.abs(X) * p, W, axis=0) * w[:, None]
    return norm(y[:n])


def freeze(x, d, win=.25):
    """Like stretch, but every frame reads a random spot: a steady bed that never decays."""
    m = st(x); W = N(win) // 2 * 2; H = W // 4; n = N(d); y = np.zeros((n + W, 2)); w = np.hanning(W)
    if len(m) < W + 8: m = np.concatenate([m, np.zeros((W + 8 - len(m), 2))])
    S = [np.abs(np.fft.rfft(m[a:a + W] * w[:, None], axis=0)) for a in dsp.rng.integers(0, len(m) - W, 24)]
    for s in range(0, n, H):
        X = S[dsp.rng.integers(24)] * .5 + S[dsp.rng.integers(24)] * .5
        y[s:s + W] += np.fft.irfft(X * np.exp(2j * np.pi * dsp.rng.random(X.shape)), W, axis=0) * w[:, None]
    return norm(y[:n])


def bed(y, d):
    """Seamless loop of length d: whatever runs past the end is crossfaded, equal power, into the start."""
    n = N(d); k = len(y) - n; f = np.sin(np.linspace(0, np.pi / 2, k))[:, None]
    y = y.copy(); y[:k] = y[:k] * f + y[n:] * f[::-1]; return y[:n]


def morph(a, b, d=None):
    """Convolve two sounds: a's rhythm speaking through b's body."""
    a, b = st(a), st(b); y = np.stack([fftconvolve(a[:, c], b[:, c]) for c in (0, 1)], 1)
    return norm(y if d is None else y[:N(d)])


def bubble(f, d=.08, rise=1.5):
    t = T(d); return sine(f * (1 + rise * (t / d) ** 1.5)) * dec(d, d * .9) * ar(len(t), .0008, .004)


def steam(d, env, centre=4500, q=.7, grit=.5):
    """Hiss with 1/f turbulence and droplets, decorrelated left and right."""
    y = []
    for _ in (0, 1):
        turb = np.exp(.5 * wander(d, 9) + .35 * wander(d, 40) + .25 * wander(d, 150))
        y.append(svf(noise(d) * turb, centre * np.exp(.25 * wander(d, 5)), q, 'bp'))
    y = np.stack(y, 1); y = .75 * y + .25 * y[:, ::-1]
    if grit: y += cloud(d, 260, 3000, 13000, .0012, env=env ** .5) * .06 * grit
    return y * env[:, None]


def kantele(f, d=2.5, bright=.55, t60=2.6):
    """Finnish zither: paired strings, plectrum position comb, carved-wood body."""
    a = pluck(f * 1.0008, d, bright, t60) + pluck(f * .9991, d, bright * .9, t60 * .85)
    k = int(SR / f * .17); a[k:] -= .7 * a[:-k]
    body = sum(svf(a, b, 9, 'bp') * g for b, g in ((205, .5), (410, .45), (690, .4), (1240, .25)))
    b2 = pluck(f * 1.0031, d, bright * .8, t60)
    c = norm(a + body)
    click = np.zeros(len(c)); h = hit(1.2, 900, 7000); click[:len(h)] = norm(h) * .12
    return np.stack([c + click + .22 * b2, c + click - .22 * b2], 1)


def bowed(f, d, press=.5, vib=.1):
    """Jouhikko: horsehair on horsehair. Stick-slip noise, unstable pitch, hollow body."""
    if np.isscalar(f): f = np.full(N(d), float(f))
    v = np.sin(2 * np.pi * 5.2 * T(d) + wander(d, 2)) * np.clip(T(d) / .4 - .3, 0, 1)
    f = f * 2 ** ((vib * v + .13 * wander(d, 7) + .05 * wander(d, 45)) / 12)
    s = saw(f); hair = noise(d) * (.35 + .65 * (s > .2)) * (.5 + .5 * np.abs(wander(d, 60)))
    s = s * np.exp(.25 * wander(d, 25)) + hair * press
    y = lp(s, 5200, 1) * .25
    for b, g, q in ((290, .7, 6), (480, .9, 8), (820, .7, 9), (1450, .6, 8), (2600, .45, 7), (3900, .25, 6)): y += svf(s, b, q, 'bp') * g
    return norm(y)


def bell(f, d=4., t60=3.5, kind='bowl', beat=.8):
    R = {'bowl': (1, 2.71, 5.15, 8.21, 11.7), 'cow': (1, 1.51, 2.31, 2.98, 3.62, 4.84, 6.3), 'plate': (1, 1.47, 2.09, 2.56, 3.18, 4.2, 5.33, 6.9, 8.4),
         'bar': (1, 2.756, 5.404, 8.933), 'tube': (1, 2.0, 2.99, 4.17, 5.43, 6.79), 'glass': (1, 2.32, 4.25, 6.63, 9.38)}[kind]
    o = []
    for s in (-1, 1):                       # each mode is a detuned pair, split across the sides
        fr, tt, am = [], [], []
        for i, r in enumerate(R):
            fr += [f * r + s * beat * .5 * (1 + i * .4), f * r * 1.0007]; tt += [t60 / (1 + i * .75)] * 2
            am += [1 / (1 + i * .8), .5 / (1 + i * .8)]
        o.append(modal(fr, tt, am, d))
    y = np.stack(o, 1); h = np.zeros(len(y)); k = hit(.9, 1500, 12000); h[:len(k)] = norm(k) * .25
    return norm(y) + h[:, None]


def drum(f, d=.5, t60=.35, drop=.5, skin=.4):
    """Shaman drum: tensioned hide with a pitch drop and a frame."""
    t = T(d); b = 1 + drop * np.exp(-t / .018) + .06 * np.exp(-t / .1)
    R = (1, 1.594, 2.136, 2.296, 2.653, 2.918, 3.5); y = strike([f * r for r in R], [t60 / (1 + i * .55) for i in range(7)], [1, .55, .4, .28, .25, .18, .12], d, 4, 120, 4500, skin, b * 1.)
    return y


def voice(f, vowels, d, scale=1.15, breath=.06):
    if np.isscalar(f): f = np.full(N(d), float(f))
    f = f * 2 ** ((.12 * np.sin(2 * np.pi * 5.4 * T(d)) + .1 * wander(d, 8)) / 12)
    s = glottal(f) + breath * noise(d) * (.6 + .4 * np.sin(2 * np.pi * phase(f)))
    return norm(formant(s, vowels, d, scale))


def metal(f, d, t60, n=26, spread_=9., seed=1, hard=.5):
    """Inharmonic steel plate: many random modes, denser with frequency."""
    r = np.random.default_rng(seed); o = []
    fr = np.sort(f * (1 + spread_ * r.random(n) ** 1.3)); fr[0] = f
    for s in (0, 1):
        o.append(strike(fr * (1 + .0012 * r.standard_normal(n)), t60 * (f / fr) ** .55 * r.uniform(.5, 1, n), r.uniform(.3, 1, n) * (f / fr) ** (.7 - hard * .5), d, .8, 500, 14000, .35))
    return norm(np.stack(o, 1))


def spring(x, t60=2.2, delay=.041, mix_=.6):
    """Spring tank: every pass along the coil smears highs further behind lows, hence the splashy drip."""
    x = pad(st(x), t60); n = len(x); f = np.fft.rfftfreq(n, 1 / SR); y = x.copy() * (1 - mix_ * .5)
    X = np.fft.rfft(hp(x.mean(1), 180)); wet = np.zeros((n, 2))
    for c, dl in enumerate((delay, delay * 1.137)):
        H = np.zeros(len(f), complex); fc = 4300.; u = np.minimum(f / fc, .985)
        for k in range(1, int(t60 / dl) + 1):          # group delay k * dl / sqrt(1 - u^2) -> phase via arcsin
            tau = k * dl * (.55 + .45 / np.sqrt(1 - u ** 2)); ph = -2 * np.pi * np.cumsum(tau) * (f[1] - f[0])
            H += (-1) ** k * 10 ** (-3 * k * dl / t60) * np.exp(1j * ph) * np.exp(-(f / 3900) ** 8) * np.exp(-tau * .8)
        wet[:, c] = np.fft.irfft(X * H, n)
    wet *= ar(n, .0001, .4)[:, None]
    return y + norm(wet) * mix_ * np.abs(x).max()


def vocode(mod, car, bands=22, lo=140, hi=9000, rel=.018):
    """Channel vocoder; car may be stereo."""
    e = np.geomspace(lo, hi, bands + 1); car = st(car); n = min(len(mod), len(car)); y = np.zeros((n, 2))
    for a, b in zip(e[:-1], e[1:]):
        v = env(np.abs(bp(mod[:n], a, b)), .002, rel); c = bp(car[:n], a, b)
        y += c / (np.sqrt((c ** 2).mean()) + 1e-6) * v[:, None]
    return norm(y)


def spoken(name):
    """A Finnish word or phrase from voice/ (made with espeak-ng), trimmed, at the working rate."""
    import os, wave
    from scipy.signal import resample_poly
    w = wave.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'voice', name + '.wav'))
    x = np.frombuffer(w.readframes(w.getnframes()), '<i2') / 32768.; assert w.getframerate() == 22050
    i = np.where(np.abs(x) > .01)[0]; y = resample_poly(x[max(0, i[0] - 60):i[-1] + 200], 4, 1); return norm(y * ar(len(y), .002, .025))


def cymbal(d, t60=2.5, seed=3, bright=1.):
    """Struck plate with ~400 modes: a wash rather than a chord."""
    r = np.random.default_rng(seed); t = T(d); o = []
    for _ in (0, 1):
        fr = np.exp(r.uniform(np.log(320), np.log(15500), 190)); y = np.zeros(len(t))
        for f in fr: y += np.sin(2 * np.pi * (f * t + r.random())) * 10 ** (-3 * t / (t60 * (900 / f) ** .22 * r.uniform(.5, 1.1))) * (f / 3000) ** (.35 * bright) * r.uniform(.2, 1)
        n = hp(r.standard_normal(len(t)), 4500) * 10 ** (-3 * t / (t60 * .5)) * 2.5
        o.append((y + n) * (1 - .6 * np.exp(-t / .012)))
    return norm(np.stack(o, 1))
