"""Performed voices. Recorded Finnish diphones (voice/) are taken apart with the WORLD vocoder into pitch,
vocal-tract shape and breath, then put back together with new timing, melody, effort and tract size."""
import os, wave
import numpy as np
import pyworld as pw
from scipy.signal import resample_poly
from scipy.ndimage import gaussian_filter1d
import dsp
from dsp import *

HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'voice')
FS, FP = 22050, 5.0                         # analysis rate, frame period in ms
VOW = set('aeiouy@7')                       # @ is ä and 7 is ö in the label files
VOICED = VOW | set('lmnjvrNG')
_an = {}


def analyse(name):
    if name not in _an:
        w = wave.open(f'{HERE}/{name}.wav'); assert w.getframerate() == FS
        x = np.frombuffer(w.readframes(w.getnframes()), '<i2') / 32768.
        f, t = pw.harvest(x, FS, 45, 420, FP); f = pw.stonemask(x, f, t, FS); seg = []; a = 0.
        for l in open(f'{HERE}/{name}.lab', encoding='latin-1').read().split('#\n', 1)[1].splitlines():
            e, _, p = l.split(); seg.append((a, float(e), p)); a = float(e)
        v = np.where(f > 0)[0]; full = np.interp(np.arange(len(f)), v, f[v])
        for a, b, p in seg:                 # vowels, nasals and liquids are voiced even where a fading voice hides its pitch
            if p[0] in VOICED: i, j = int(a * 200) + 1, int(b * 200); f[i:j] = np.where(f[i:j] > 0, f[i:j], full[i:j])
        sp = pw.cheaptrick(x, f, t, FS); ap = pw.d4c(x, f, t, FS, threshold=0.)
        lim = np.interp(np.linspace(0, FS / 2, ap.shape[1]), (0, 1500, 4000, 8000), (.12, .3, .6, .95))      # no voiced frame may turn to pure noise
        ap = np.where((f > 0)[:, None], np.minimum(ap, lim), ap); _an[name] = f, sp, ap, seg
    return _an[name]


def _tract(sp, scale, tilt):
    """Shift formants by scale (small tract > 1) and change effort in dB per octave above 500 Hz."""
    k = sp.shape[1]; b = np.arange(k); fr = b * FS / 2 / (k - 1); L = np.log(sp + 1e-16)
    if scale != 1: L = np.stack([np.interp(b / scale, b, r) for r in L])
    return np.exp(L + tilt * np.log(10) / 10 * np.log2(np.maximum(fr, 500) / 500))


def _render(f, sp, ap, breath, whisper):
    k = sp.shape[1]; fr = np.linspace(0, FS / 2, k); n = dsp.rng
    if whisper:
        f = np.zeros_like(f); ap = np.ones_like(ap); sp = sp * np.clip(fr / 900, .03, 1) ** 1.5     # no voicing bar
    else: ap = np.clip(ap + (1 - ap) * np.clip(breath * (.25 + fr / 5000), 0, .97), 0, 1)
    np.random.seed(int(n.integers(2 ** 31)))
    y = resample_poly(pw.synthesize(f.astype(float), np.ascontiguousarray(sp), np.ascontiguousarray(ap), FS, FP), 4, 1)
    e = env(np.abs(bp(y, 4500, 9500)), .002, .02)                       # extend sibilance and breath above 11 kHz
    return y + bp(n.standard_normal(len(y)), 9500, 17000) * e * .7


def perform(name, base=None, tune=None, notes=None, spread=3., scale=1., breath=.15, tilt=0., whisper=False,
            speed=1., vowel=1., last=1.5, glide=.03, vib=.0, rough=0., sel=None):
    """tune: semitones from base for each vowel. notes: MIDI note for each vowel (sung). With neither, a
    spoken melody is drawn: stress on early syllables, falling line, `spread` semitones of movement."""
    f, sp, ap, seg = analyse(name); r = dsp.rng
    if sel: seg = seg[sel[0]:sel[1]]
    while seg[0][2] == '#': seg = seg[1:]
    while seg[-1][2] == '#': seg = seg[:-1]
    vi = [i for i, s in enumerate(seg) if s[2][0] in VOW]; src = []; mid = []; t = 0.
    for i, (a, b, p) in enumerate(seg):
        k = (vowel if p[0] in VOW else 1.) / speed
        if i == vi[-1]: k *= last
        if p != '#': k *= np.exp(r.normal(0, .09))
        d = (b - a) * k; m = max(1, int(round(d * 1000 / FP))); src.append(np.linspace(a, b, m, endpoint=False)); mid.append(t + m * FP / 2000); t += m * FP / 1000
    s = np.concatenate(src) * 1000 / FP; s = np.clip(gaussian_filter1d(s, 1.), 0, len(f) - 1.001); i0 = s.astype(int); w = (s - i0)[:, None]
    SP = np.exp(np.log(sp[i0] + 1e-16) * (1 - w) + np.log(sp[i0 + 1] + 1e-16) * w); AP = ap[i0] * (1 - w) + ap[i0 + 1] * w; V = f[i0] > 0
    n = len(s); tt = np.arange(n) * FP / 1000; vt = np.array([mid[i] for i in vi]); m = len(vi)
    if notes is not None:
        tg = np.array([notes[i % len(notes)] for i in range(m)], float); on = np.array([sum(len(q) for q in src[:max(0, i - 1)]) for i in vi]); st = np.zeros(n)
        for j, o in enumerate(on): st[o:] = tg[j]
        st[:on[0]] = tg[0]; st = gaussian_filter1d(st, glide * 1000 / FP); st -= 1.1 * np.exp(-tt / .05); held = np.clip((tt - vt[-1] + .05) / .25, 0, 1)
        st += vib * np.sin(2 * np.pi * np.cumsum(5.3 + .4 * gaussian_filter1d(r.standard_normal(n), 20) * 6) * FP / 1000) * (.25 + .75 * held); F = 440 * 2 ** ((st - 69) / 12)
    else:
        if tune is None: tune = [spread * (.9 * (i % 3 == 0) - .45 * (i % 3 == 2) + r.normal(0, .35)) - spread * .9 * i / m for i in range(m)]
        tg = np.array([tune[i % len(tune)] for i in range(m)], float)
        st = gaussian_filter1d(np.interp(tt, vt, tg), glide * 1000 / FP) if m > 1 else tg[0] - 3 * tt / tt[-1] + 1.5 * np.exp(-((tt - .1) / .08) ** 2)
        dip = np.concatenate([np.full(len(q), 0. if g[2][0] in VOW else 1.) for q, g in zip(src, seg)]); st = st - 1.1 * gaussian_filter1d(dip, 4)   # consonants pull pitch down
        F = base * 2 ** (st / 12)
    drift = gaussian_filter1d(r.standard_normal(n), 14); drift /= drift.std() + 1e-9; jit = r.standard_normal(n)
    F = F * 2 ** ((.14 * drift + .055 * jit) / 12) * (1 + rough * .09 * np.sign(np.sin(np.arange(n) * 2.1)) * np.clip(drift + .6, 0, 1))
    SP = _tract(SP, scale, tilt) * np.exp(.1 * gaussian_filter1d(r.standard_normal(n), 3) * 2)[:, None]
    y = _render(np.where(V, F, 0), SP, AP, breath, whisper); y = y * ar(len(y), .004, .03)
    if rough: y = sat(norm(y), 1 + 3 * rough)
    return mic(y)


def mic(x):
    """Close microphone and channel strip: rumble out, level evened, a little presence."""
    x = hp(norm(x), 75); e = env(np.abs(x), .004, .11); x = x * (np.maximum(e, .03) / e.max()) ** -.35
    return norm(sat(norm(x + .25 * bp(x, 2500, 7000, 1)), 1.2))


_bank = {}
def vowels(sex):
    """Average vocal-tract shape of each vowel, measured over every steady frame in the recordings."""
    if sex not in _bank:
        B = {}
        for nm in {'f': ('lahemmas', 'loitsu', 'keiju', 'valo', 'yo', 'noita', 'hiljaa'), 'm': ('kansa', 'huuto', 'mutina', 'loppu', 'radio', 'syvemmalle', 'joiku', 'sisu')}[sex]:
            f, sp, ap, seg = analyse(nm)
            for a, b, p in seg:
                if p[0] in VOW:
                    i, j = int((a + .3 * (b - a)) * 200), int((a + .7 * (b - a)) * 200) + 1; q = f[i:j] > 0
                    if q.any(): B.setdefault(p[0], []).append((np.log(sp[i:j][q] + 1e-16).mean(0), ap[i:j][q].mean(0)))
        _bank[sex] = {k: tuple(np.mean([(v[c] - v[c].max() * (c == 0)) for v in z], 0) for c in (0, 1)) for k, z in B.items()}
    return _bank[sex]


def sing(f, vs, d, scale=1.15, breath=.06):
    """Held voice gliding through vowels. f is Hz, one value or a curve at the working rate."""
    sex, sc = ('f', scale / 1.17) if scale > 1.02 else ('m', scale); B = vowels(sex); n = int(d * 1000 / FP) + 2; r = dsp.rng
    f = np.full(n, float(f)) if np.isscalar(f) else np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(f)), f)
    vs = [v if v in B else 'o' for v in vs]; vs = vs * 2 if len(vs) == 1 else vs; u = np.linspace(0, len(vs) - 1.0001, n); i = u.astype(int); w = (u - i)[:, None]; w = w * w * (3 - 2 * w)
    L = np.stack([B[v][0] for v in vs]); A = np.stack([B[v][1] for v in vs]); g = lambda s: gaussian_filter1d(r.standard_normal(n), s) * np.sqrt(3.5 * s)
    sp = np.exp(L[i] * (1 - w) + L[i + 1] * w + .1 * g(4)[:, None]); ap = A[i] * (1 - w) + A[i + 1] * w
    f = f * 2 ** ((.13 * np.sin(2 * np.pi * np.cumsum(5.3 + .35 * g(30)) * FP / 1000) * np.clip(np.arange(n) * FP / 400 - .3, 0, 1) + .11 * g(25) + .03 * r.standard_normal(n)) / 12)
    y = _render(f, _tract(sp, sc, 0), ap, breath * 1.6, False); y = np.concatenate([y, np.zeros(max(0, N(d) - len(y)))])[:N(d)]; return norm(y)
