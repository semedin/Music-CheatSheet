"""python3 chops.py RECORDING.wav OUTDIR
Chops for one 15 s excerpt of John F. Kennedy's speech at American University, 10 June 1963. The recording is
not in this repository. Words stay in the order he spoke them, in phrases and loops alike."""
import sys, os, zlib, subprocess
import numpy as np
import pyworld as pw
from multiprocessing import Pool
from scipy.signal import resample_poly, istft, stft
from scipy.ndimage import gaussian_filter, gaussian_filter1d
import dsp
from dsp import *
from nature import *
from build import write24
from recipes import cut, E, raw
from recipes2 import chord, ns, radio

H, Q = 60 / 126, 60 / 135
W = dict(breeding=(.13, .50), suspicion=(.50, 1.15), other=(1.41, 1.72), and_=(2.49, 2.73), new=(2.73, 2.87), weapons=(2.87, 3.42), begetting=(4.11, 4.56), counter=(4.56, 4.87),
         counterweapons=(4.56, 5.38), weapons2=(4.87, 5.38), short=(6.49, 6.87), in_short=(6.36, 6.87), both=(6.87, 7.10), united=(7.18, 7.56), allies=(8.47, 9.12), soviet=(10.16, 10.62), union=(10.62, 11.02),
         allies2=(11.58, 12.25), mutually=(13.21, 13.79), deep=(13.79, 14.06), interest=(14.05, 14.68),
         p_suspicion=(.13, 1.74), p_weapons=(2.49, 3.42), p_new=(2.73, 3.42), p_counter=(4.11, 5.38), p_states=(6.87, 9.12), p_soviet=(10.10, 12.25), p_deep=(13.09, 14.68), p_interest=(13.79, 14.68))
PAUSE = ((1.85, 2.4), (5.5, 6.2), (9.2, 9.8), (12.25, 12.85))
REG = []; _c = {}


def clean(path):
    """Take out rumble and hiss, using the pauses as the noise fingerprint, then rebuild a little air."""
    b = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', '1', '-ar', str(OUT), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    x = np.frombuffer(b, '<f4').astype(float); K = 2048; f, t, X = stft(x, OUT, nperseg=K, noverlap=K * 3 // 4); P = np.abs(X) ** 2
    q = np.zeros(len(t), bool)
    for a, c in PAUSE: q |= (t > a) & (t < c)
    n = P[:, q].mean(1, keepdims=True) * 1.6; g = np.zeros_like(P); prev = np.zeros(len(f))
    for i in range(P.shape[1]):             # decision-directed Wiener gain: no musical noise
        snr = .96 * prev + .04 * np.maximum(P[:, i] / n[:, 0] - 1, 0); snr = np.maximum(snr, .3 * np.maximum(P[:, i] / n[:, 0] - 1, 0)); g[:, i] = snr / (1 + snr); prev = g[:, i] ** 2 * P[:, i] / n[:, 0]
    g = np.maximum(gaussian_filter(g, (1., .6)), db(-26)); _, y = istft(X * g, OUT, nperseg=K, noverlap=K * 3 // 4); y = resample_poly(y[:len(x)], 2, 1)
    y = lp(hp(y, 85, 3), 6800, 4); y = y + .55 * bp(y, 2200, 5200, 1) - .3 * bp(y, 260, 480, 1)
    e = env(np.abs(bp(y, 3200, 6000)), .002, .015); y = y + bp(dsp.rng.standard_normal(len(y)), 6500, 13500) * e * .5
    v = env(np.abs(y), .005, .12); return norm(y * (np.maximum(v, .04 * v.max()) / v.max()) ** -.3)


def w(name, a=.004, r=.014):
    """A word or phrase, its edges moved to the quietest point within 20 ms."""
    x = _c['x']; s, e = W[name]; k = N(.02); v = env(np.abs(x), .002, .006); q = lambda t: max(0, N(t) - k) + int(np.argmin(v[max(0, N(t) - k):N(t) + k])); y = x[q(s):q(e)]
    return norm(y * ar(len(y), a, r))


def hitp(x):
    """Where the ear hears the beat: the attack of the loudest syllable."""
    v = env(np.abs(bp(x if x.ndim == 1 else x.mean(1), 300, 3000)), .006, .03); return int(np.argmax(v > .6 * v.max())) / SR


def on(x, t, g=1.): return (x, max(0., t - hitp(x)), g)
def seqw(d, *p):
    """Place parts by their felt beat; anything that would start before zero wraps to the end of the loop."""
    o = []
    for x, t, g in p: s = t - hitp(x); o.append((x, s if s >= 0 else s + d, g))
    return mix(*o)


def retune(x, notes, hold=1., scale=1., glide=.02):
    """Same voice and words, melody moved to the given notes, spread evenly over the voiced part."""
    y = resample_poly(x, 1, 4); f, t = pw.harvest(y, 22050, 65, 400, 5.); f = pw.stonemask(y, f, t, 22050); sp = pw.cheaptrick(y, f, t, 22050); ap = pw.d4c(y, f, t, 22050)
    n = int(len(f) * hold); i = np.linspace(0, len(f) - 1, n).round().astype(int); f, sp, ap = f[i], sp[i], ap[i]; v = np.where(f > 0)[0]; m = np.full(n, float(notes[0]))
    for j, k in enumerate(notes): m[v[int(j * len(v) / len(notes))]:] = k
    m = gaussian_filter1d(m, glide * 200) + .18 * np.sin(np.arange(n) * .165) * np.clip(np.arange(n) / 60 - .5, 0, 1); f = np.where(f > 0, 440 * 2 ** ((m - 69) / 12), 0)
    if scale != 1: b = np.arange(sp.shape[1]); sp = np.stack([np.interp(b / scale, b, q) for q in sp])
    np.random.seed(1); z = resample_poly(pw.synthesize(f, np.ascontiguousarray(sp), np.ascontiguousarray(ap), 22050, 5.), 4, 1); return norm(z * ar(len(z), .004, .02))


def snd(name, desc, kind='shot', **k):
    def d(fn): REG.append(dict(name=name, desc=desc, kind=kind, fn=fn, **k)); return fn
    return d


# --- cleaned, dry ---------------------------------------------------------
for nm, de, k in (('Epaily', 'Breeding Suspicion on the Other', 'p_suspicion'), ('Aseet', 'And New Weapons', 'p_weapons'), ('Vasta-aseet', 'Begetting Counterweapons', 'p_counter'), ('Lyhyesti', 'In Short', 'in_short'),
                  ('Lansi', 'Both the United States and Its Allies', 'p_states'), ('Ita', 'The Soviet Union and Its Allies', 'p_soviet'), ('Syva Etu', 'A Mutually Deep Interest', 'p_deep')):
    snd(nm, de + ' dry')(lambda k=k: w(k))
for nm, de, k in (('Epaluulo', 'Suspicion', 'suspicion'), ('Uusi', 'New', 'new'), ('Ase', 'Weapons', 'weapons'), ('Vasta', 'Counter', 'counter'), ('Yhtynyt', 'United', 'united'), ('Liittolainen', 'Allies', 'allies'),
                  ('Neuvosto', 'Soviet', 'soviet'), ('Yhteinen', 'Mutually', 'mutually'), ('Syva', 'Deep', 'deep'), ('Etu', 'Interest', 'interest')):
    snd(nm, de + ' word dry')(lambda k=k: w(k))

# --- treated --------------------------------------------------------------
@snd('Varjoepaily', 'Suspicion Dub Throw')
def _(): return verb(echo(sat(w('suspicion'), 1.8), H * .75, .66, 9, .5, 320, 2600, True, 1.9, .001), 2.4, .24, .6, 1.6)

@snd('Tori', 'New Weapons over a City Square PA')
def _():
    p = sat(bp(w('p_new'), 330, 4200, 2) * 1.8, 2.4); return verb(mix((p, 0), (pan(p, -.8), .137, .4), (pan(p, .8), .219, .32), (pan(lp(p, 1800), -.3), .43, .22)), 4., .36, .6, 2.8, .03)

@snd('Syvyydesta', 'Deep Pitched Into the Floor')
def _():
    x = w('deep'); y = semis(x, -7); s = sine(eline(1.1, (0, 88), (.3, 46), (1, hz(29)))) * dec(1.1, .9) * ar(N(1.1), .01, .1); return verb(echo(sat(mix((y, 0), (semis(x, -12), 0, .5), (s, hitp(y), .5)), 2.2), H, .5, 4, .3, 160, 1800), 2.8, .28, .7, 1.9)

@snd('Kuoro', 'Deep Interest Chord Vocoder Fm')
def _():
    x = w('p_interest'); d = len(x) / SR + .02; c = chord((53, 60, 63, 68, 72), d, .13) + .1 * ns(d); return verb(chorus(sat(mix((vocode(x, c, 28), 0), (x, 0, .22)), 1.8), .5, .002, .009, .5), 2.2, .28, .35, 1.4)

@snd('Rukous', 'Mutually Deep Interest Tuned Fm')
def _():
    x = np.concatenate([w('mutually'), w('p_interest')]); a = retune(x, (53, 56, 60, 58, 56, 53), 1.35); b = retune(x, (60, 63, 68, 65, 63, 60), 1.35, 1.04); c = retune(x, (41, 41, 48, 46, 44, 41), 1.35, .93); return verb(mix((pan(a, 0), 0), (pan(b, -.65), .013, .4), (pan(c, .5), .01, .45)), 2.6, .3, .4, 1.6)

@snd('Hyokkays', 'Reverse Bloom into Suspicion')
def _():
    x = w('suspicion'); r = rev(verb(x, 1.6, .7, .35, 1.4)); r = r[-N(1.5):]; return mix((E(r, np.linspace(0, 1, len(r)) ** 1.7), 0, .75), (verb(sat(x, 1.6), 1.8, .24, .5), 1.5))

@snd('Lyhytaalto', 'In Short over Shortwave')
def _(): return verb(sat(radio(w('in_short'), .5), 1.8), .5, .08, .5, .7)

@snd('Muisto', 'Allies Frozen into a Halo Pad')
def _():
    x = w('allies'); i = N(hitp(x)); d = 4.; f = freeze(x[i:i + N(.22)], d, .28); g = freeze(semis(x[i:i + N(.22)], 12), d, .28); e = line(d, (0, 0), (.1, 1), (.45, .55), (1, 0)) ** 1.4
    return verb(mix((x, 0, .8), (chorus(E(mix((f, 0), (hp(g, 1200), 0, .35)), e), .3, .003, .01, .5), hitp(x), .6)), 2.8, .34, .3, 1.7)

@snd('Romahtava', 'Counterweapons Tape Stop')
def _():
    x = pad(w('counterweapons'), .5); n = N(1.25); u = np.linspace(0, 1, n); y = warp(x, np.where(u < .3, 1, np.clip(1 - (u - .3) / .66, 0, 1) ** .75)); return verb(E(sat(lp(y, 9000), 2.2), np.clip((1 - u) / .1, 0, 1)), 1., .16, .5, 1.2)

@snd('Konekivaari', 'New Weapons Stutter Build 1bar', 'to', beats=4, bpm=126)
def _():
    d = 4 * H; n = w('new'); p = w('weapons'); o = []; h = hitp(n)
    for i, (t, g) in enumerate([(0, .5), (1, .55), (2, .6), (3, .65), (4, .7), (5, .7), (6, .75), (6.5, .7), (7, .8), (7.5, .75), (8, .85), (8.5, .8), (9, .9), (9.5, .85)]): o.append((pan(cut(n, H / 4 * (.95 if i < 7 else .48), .001, .006).mean(1), .5 * (-1) ** i), t * H / 4, g))
    o.append((p[:N(6 * H / 4)], 10 * H / 4, 1.)); y = mix(*o)[:N(d)]; u = np.linspace(0, 1, len(y)); y = svf(y, eline(len(y) / SR, (0, 900), (.62, 9000), (1, 14000))[:len(y)], .9); return cut(sat(verb(y, .6, .12, .4), 2), d)

# --- loops ----------------------------------------------------------------
@snd('Epailyksen Kierre', 'Suspicion Chop Groove 2bar', 'loop', beats=8, bpm=126)
def _():
    s = H / 4; d = 8 * H; b = w('breeding'); x = w('suspicion'); k = cut(x[N(max(0, hitp(x) - .05)):], s * 1.5, .003, .02).mean(1); return verb(echo(sat(seqw(d, (b, 2 * s, .55), (x, 6 * s, 1.), (pan(k, -.7), 11 * s, .5), (pan(k, .7), 12.5 * s, .42), (x, 20 * s, .9), (pan(semis(k, 3), .6), 25 * s, .45), (pan(k, -.6), 26 * s, .4), (pan(semis(k, -4), 0), 28 * s, .6)), 1.6), H * .75, .42, 4, .24, 420, 3600), 1.1, .13, .45)

@snd('Kilpavarustelu', 'Weapons Counterweapons Call and Answer 2bar', 'loop', beats=8, bpm=135)
def _():
    s = Q / 4; d = 8 * Q; a = w('p_new'); b = w('counterweapons'); c = cut(w('counter'), s * .95, .002, .008).mean(1); B = sat(bp(b, 350, 4200, 2), 2.4)
    return verb(echo(sat(seqw(d, (pan(a, -.35), 4 * s, 1.), (pan(c, .8), 13 * s, .45), (pan(c, .8), 14 * s, .5), (pan(c, .8), 15 * s, .55), (pan(B, .4), 20 * s, .8), (pan(semis(cut(w('weapons2'), .3).mean(1), -5), 0), 28 * s, .5)), 1.7), Q * .75, .38, 4, .22, 400, 3800), .9, .12, .45)

@snd('Syvassa', 'Deep Interest Sparse Dub 4bar', 'loop', beats=16, bpm=126)
def _():
    s = H / 4; d = 16 * H; p = w('deep'); return verb(echo(sat(seqw(d, (w('mutually'), 3 * s, .6), (semis(p, -4), 8 * s, .9), (w('interest'), 14 * s, .8), (pan(semis(p, -4), -.5), 34 * s, .7), (pan(semis(p, -7), .5), 40 * s, .7), (vocode(w('interest'), chord((53, 60, 63, 68), 1.), 26), 46 * s, .6)), 1.6), H * .75, .62, 8, .45, 300, 2600, True, 1.6), 2.6, .26, .6, 1.8)

@snd('Radiohaamu', 'Granular Speech Ghost Texture 4bar', 'loop', beats=16, bpm=135)
def _():
    d = 16 * Q; x = _c['x']; g = np.zeros((N(d + 1), 2))
    for i in range(16):                     # one short window of the speech per beat, scattered: consonants without words
        y = grains(x[N(dsp.rng.uniform(6.4, 13.2)):][:N(.5)], Q * 1.1, 26, (.03, .11), (-12, 0, 0, 7), dens=lambda u: (1 - u) ** 1.2 + .1); s = N(i * Q); y = y[:len(g) - s]; g[s:s + len(y)] += y * (.6 + .4 * (i % 4 == 0))
    return verb(sat(norm(hp(g, 160)), 1.8), 1.8, .28, .5, 1.5)


def job(a):
    i, path, out = a; r = REG[i]; dsp.reseed(7)
    if 'x' not in _c: _c['x'] = clean(path)
    dsp.reseed(zlib.crc32(r['name'].encode())); y = finish(r['fn'](), r['kind'], r.get('beats'), r.get('bpm')); b = f" {r['bpm']}bpm" if 'bpm' in r else ''
    write24(f"{out}/{i + 1:02d} {r['name']} - JFK {r['desc']}{b}.wav", y); m = y.mean(1); q = 'bpm' in r and len(y) != round(r['beats'] * 60 / r['bpm'] * OUT)
    return f"{i + 1:02d} {r['name'][:18]:18s} {len(y) / OUT:5.2f}s peak {20 * np.log10(np.abs(y).max()):5.1f} crest {20 * np.log10(np.abs(y).max() / np.sqrt((y ** 2).mean())):5.1f} mono {20 * np.log10(np.sqrt((m ** 2).mean() / (y ** 2).mean())):5.1f} end {20 * np.log10(np.abs(y[-20:]).max() + 1e-9):6.1f}" + (' LENGTH' if q else '') + ('' if np.isfinite(y).all() else ' NAN')


if __name__ == '__main__':
    os.makedirs(sys.argv[2], exist_ok=True)
    with Pool(4) as p:
        for l in p.imap(job, [(i, sys.argv[1], sys.argv[2]) for i in range(len(REG))]): print(l)
