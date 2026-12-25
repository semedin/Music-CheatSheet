"""python3 talk.py PREACHER.wav VOICE_LESSON.wav SPOT_A_COMMUNIST.wav JFK.wav OUTDIR
Chops and cross-talk from three 1950s recordings plus the JFK excerpt used by chops.py. The recordings are not in
this repository. Times are seconds into each file. JFK's words stay in the order he spoke them."""
import sys, os, zlib, subprocess
import numpy as np
from multiprocessing import Pool
from scipy.signal import resample_poly, istft, stft
from scipy.ndimage import gaussian_filter, percentile_filter, uniform_filter1d
import dsp, chops
from dsp import *
from nature import *
from build import write24
from recipes import cut, E, raw
from recipes2 import chord, ns, radio, comb
from chops import hitp, retune, seqw

H, Q = 60 / 126, 60 / 135; h, q = H / 4, Q / 4
W = dict(
 P=dict(rocknroll=(7.17, 7.86), why=(7.93, 8.86), heart=(9.84, 10.74), factor=(11.63, 13.04), delinquency=(13.60, 14.58), today=(14.64, 15.02), hundred=(16.09, 17.24), percent=(16.36, 16.84), believe=(18.94, 19.25),
        feels=(19.88, 21.08), sing=(21.05, 21.62), does=(22.46, 23.52), iknow=(24.88, 25.60), evil=(25.92, 26.80), feeling=(27.31, 27.61), feelsing=(27.31, 28.70), lost=(31.40, 31.90), lostpos=(31.27, 33.55), inthebeat=(32.98, 33.55),
        first=(41.46, 42.44), firstbeat=(41.46, 43.54), beat3=(42.46, 43.54), the1=(42.465, 42.55), beat1=(42.575, 42.80), the2=(42.915, 42.98), beat2=(42.985, 43.19), the_=(43.25, 43.315), beat=(43.335, 43.54), beatbig=(33.30, 33.56)),
 V=dict(points=(1.24, 3.44), heard=(4.93, 6.14), understood=(6.58, 8.02), pleasing=(9.10, 10.22), youmust=(4.93, 5.46), heardw=(5.44, 6.14), underw=(7.12, 8.02), pleasew=(9.60, 10.22), short=(11.92, 12.62), nights=(20.24, 21.10), jungle=(23.08, 23.88), looking=(23.98, 24.80), hunters=(24.96, 25.95),
        night=(26.85, 27.60), sundown=(30.16, 31.93), weheard=(32.58, 33.10), noise=(34.28, 35.76), noisew=(34.28, 34.80), something=(37.42, 38.26), creeping=(39.55, 40.76), creepw=(39.55, 40.13), sudden=(42.20, 43.06), attacked=(45.40, 46.36), tacked=(45.67, 45.96), ostrich=(49.51, 50.38), ostrichw=(49.68, 50.38),
        clutter=(54.32, 57.80), uh1=(47.09, 47.52), uh2=(48.60, 49.02), uh3=(18.91, 19.50), uh4=(22.58, 23.02), er1=(44.40, 45.02), er2=(38.50, 39.02), er3=(39.17, 39.47), itwas=(47.60, 48.42)),
 S=dict(appearance=(7.02, 8.80), counts=(7.88, 8.80), nothing=(8.38, 8.80), declares=(9.75, 12.40), word=(12.90, 14.22), hemay=(22.84, 24.20), shemay=(34.15, 35.55), allthese=(48.84, 50.02), period=(50.00, 51.27), person=(48.02, 51.27), hemust=(52.20, 53.80), must=(52.46, 53.12), communist=(53.15, 53.80), dontshow=(56.82, 58.98),
        faces=(58.02, 58.98), facesw=(58.38, 58.98), real=(58.02, 58.40)))
_c = {}; REG = []; SETS = ['13 Saarnaaja - Preacher', '14 Puhekoulu - Voice Lesson', '15 Vakooja - Spot a Communist', '16 Kaikki Puhuu - Cross Talk']


def load(path):
    b = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', '1', '-ar', str(OUT), '-f', 'f32le', '-'], capture_output=True, check=True).stdout; return np.frombuffer(b, '<f4').astype(float)


def clean(x, top, K=2048):
    """Noise tracked bin by bin as the quiet end of the surrounding 2.4 s, so it follows hiss and a droning music bed alike."""
    f, t, X = stft(x, OUT, nperseg=K, noverlap=K * 3 // 4); P = np.abs(X) ** 2; n = percentile_filter(uniform_filter1d(P, 5, axis=1)[:, ::4], 18, size=(1, int(2.4 * OUT / (K // 4)) // 4)); n = np.repeat(n, 4, axis=1)[:, :P.shape[1]] * 2.6 + 1e-14
    g = np.zeros_like(P); prev = np.zeros(len(f))
    for i in range(P.shape[1]): r = np.maximum(P[:, i] / n[:, i] - 1, 0); s = np.maximum(.96 * prev + .04 * r, .3 * r); g[:, i] = s / (1 + s); prev = g[:, i] ** 2 * P[:, i] / n[:, i]
    y = istft(X * np.maximum(gaussian_filter(g, (1., .6)), .05), OUT, nperseg=K, noverlap=K * 3 // 4)[1][:len(x)]; y = resample_poly(y, 2, 1); y = lp(hp(y, 85, 3), top, 4); y = y + .5 * bp(y, 2200, 5200, 1) - .3 * bp(y, 260, 480, 1)
    e = env(np.abs(bp(y, top * .5, top * .95)), .002, .015); y = y + bp(dsp.rng.standard_normal(len(y)), top, 13500) * e * .45; v = env(np.abs(y), .005, .12); return norm(y * (np.maximum(v, .03 * v.max()) / v.max()) ** -.3)


def w(key, a=.004, r=.016):
    """'P.beat': a word or phrase, its edges moved to the quietest point within 12 ms. 'J.' takes JFK from chops.py."""
    s, k = key.split('.')
    if s == 'J': return chops.w(k)
    x = _c[s]; b, e = W[s][k]; m = N(.012); v = env(np.abs(x), .002, .006); z = lambda t: max(0, N(t) - m) + int(np.argmin(v[max(0, N(t) - m):N(t) + m])); y = x[z(b):z(e)]; return norm(y * ar(len(y), a, r))


def snd(name, desc, kind='shot', **k):
    def d(fn): REG.append(dict(name=name, desc=desc, kind=kind, fn=fn, set=SET, **k)); return fn
    return d
def dry(*rows):
    for nm, de, k in rows: snd(nm, de + ' dry')(lambda k=k: w(k))


def line_(step, *p):
    """Quantised speech: (key, sixteenth[, gain, pan, semitones, max sixteenths]). Each word gives way to the next one."""
    o = []
    for i, a in enumerate(p):
        k, t, g, pn, st_, mx = (*a, *(1., 0., 0, None)[len(a) - 2:]); x = w(k) if isinstance(k, str) else k; x = semis(x, st_) if st_ else x; x = x if x.ndim == 1 else x.mean(1)
        L = min(mx * step if mx else 9, 9); x = x[:N(L + hitp(x))] if len(x) > N(L + hitp(x)) else x; o.append((pan(x * ar(len(x), .002, .012), pn), t * step, g))
    return o
def grv(step, *p):
    """line_ as a loop of whole bars, the loudest syllable of every word on its sixteenth."""
    return seqw(np.ceil((max(a[1] for a in p) + .01) / 16) * 16 * step, *line_(step, *p))
def tight(k, d, a=.02): x = w(k) if isinstance(k, str) else k; i = max(0, N(hitp(x) - a)); y = x[i:i + N(d)]; return y * ar(len(y), .002, .012)
def dub(x, t=H * .75, fb=.62, n=8, m=.45, t60=2.2, dark=.55): return verb(echo(x, t, fb, n, m, 320, 2700, True, 1.8, .001), t60, .24, dark, 1.6)
def tape(x, a=.35, d=1.2): n = N(d); u = np.linspace(0, 1, n); return E(warp(pad(x, d), np.where(u < a, 1, np.clip(1 - (u - a) / (.98 - a), 0, 1) ** .8)), np.clip((1 - u) / .08, 0, 1))
def crowd(k, n=7, spread=.05):
    """One voice turned into a hall of them: different sizes, places and moments."""
    x = w(k); return mix((x, .02, .8), *[(pan(retune(x, (52 + rng_(-5, 6),), 1 + rng_(-.03, .03), rng_(.86, 1.16)) if i % 2 else semis(x, rng_(-2.5, 2.5)), rng_(-1, 1)), rng_(0, spread), .4) for i in range(n)])
def rng_(a, b): return dsp.rng.uniform(a, b)
def sung(k, notes, hold=1.2, harm=((7, .4, -.6), (12, .25, .6)), scale=1.):
    x = w(k); return mix((retune(x, notes, hold, scale), 0), *[(pan(retune(x, [m + i for m in notes], hold, scale * 1.03), p), .012, g) for i, g, p in harm])
def talkbox(k, notes, ch=(53, 60, 63, 68), wet=.8, hold=1.): x = retune(w(k), notes, hold); d = len(x) / SR + .02; return mix((vocode(x, chord(ch, d, .14) + .08 * ns(d), 28), 0, wet), (x, 0, 1 - wet * .7))


# =============================================================== the preacher
SET = 0
dry(('Syke', 'The Beat the Beat the Beat', 'P.beat3'), ('Eka Asia', 'First Thing Theyll Say Is the Beat the Beat the Beat', 'P.firstbeat'), ('Sadan Prosentin', 'One Hundred Percent Believe', 'P.hundred'), ('Koko Sydan', 'With All of My Heart', 'P.heart'), ('Tunnen Sen', 'I Know How It Feels', 'P.feels'),
    ('Kun Laulat', 'When You Sing It', 'P.sing'), ('Mita Se Tekee', 'I Know What It Does to You', 'P.does'), ('Paha Tunne', 'The Evil', 'P.evil'), ('Laulun Voima', 'Feeling That You Feel When You Sing It', 'P.feelsing'), ('Kadonnut Asento', 'The Lost Position That You Get Into in the Beat', 'P.lostpos'), ('Sykkeessa', 'In the Beat', 'P.inthebeat'),
    ('Rokki', 'Rock and Roll Music', 'P.rocknroll'), ('Miksi Saarnaan', 'Why I Preach Against It', 'P.why'), ('Nuoriso', 'Juvenile Delinquency', 'P.delinquency'), ('Isku', 'Beat word', 'P.beatbig'), ('Kadonnut', 'Lost word', 'P.lost'), ('Tunne', 'Feeling word', 'P.feeling'), ('Tiedan', 'I Know', 'P.iknow'))

@snd('Paha Syke', 'The Evil Dub Throw')
def _(): return dub(sat(mix((w('P.evil'), 0), (semis(w('P.evil'), -12), 0, .4)), 2.))

@snd('Seurakunta', 'The Beat Congregation Shout')
def _(): return verb(sat(mix(*[(crowd(k), t, 1) for k, t in (('P.beat1', 0), ('P.beat2', Q), ('P.beat', 2 * Q))]), 2.), 2.4, .32, .5, 2.)

@snd('Eksynyt', 'Lost Frozen in the Rafters')
def _():
    x = w('P.lost'); i = N(hitp(x)); d = 3.6; f = freeze(x[i:i + N(.16)], d, .26); e = line(d, (0, 0), (.08, 1), (.4, .5), (1, 0)) ** 1.4; return verb(mix((x, 0, .9), (chorus(E(mix((f, 0), (hp(freeze(semis(x[i:i + N(.16)], 12), d), 1300), 0, .3)), e), .3, .003, .01, .5), hitp(x), .55)), 3., .36, .35, 1.9)

@snd('Virsi', 'When You Sing It Sung in Harmony Fm')
def _(): return verb(echo(sat(sung('P.sing', (60, 63, 65), 2.2, ((3, .45, -.7), (8, .4, .7), (-12, .4, 0))), 1.5), H * .75, .42, 4, .22, 500, 4500), 2.6, .32, .3, 1.6)

@snd('Kirous', 'Evil Feeling Reverse Bloom')
def _():
    x = np.concatenate([w('P.evil'), w('P.feeling')]); r = rev(verb(x, 1.8, .7, .4, 1.5))[-N(1.6):]; return mix((E(r, np.linspace(0, 1, len(r)) ** 1.6), 0, .7), (verb(sat(x, 2.), 2., .26, .55), 1.6))

@snd('Loppu Syke', 'The Beat Tape Stop')
def _(): return verb(sat(tape(w('P.beat3'), .55, 1.6), 2.), 1.2, .16, .5)

@snd('Sykekiihdytys', 'The Beat Stutter Build 1bar', 'to', beats=4, bpm=126)
def _():
    b = tight('P.beatbig', .16, .03); t = [0, 2, 4, 5, 6, 7] + [8 + i / 2 for i in range(8)] + [12 + i / 4 for i in range(16)]; o = [(pan(semis(b, 7 * (x / 16) ** 2)[:N(h * (1.8 if x < 4 else .95 if x < 8 else .48 if x < 12 else .24))], .6 * (-1) ** i), x * h, .3 + .7 * x / 16) for i, x in enumerate(t)]
    y = mix(*o)[:N(4 * H)]; y = svf(y, eline(len(y) / SR, (0, 700), (.7, 6000), (1, 15000)), 1.); return cut(sat(verb(y, .5, .12), 2.2), 4 * H)

@snd('Syke Nousee', 'The Beat Long Build 4bar', 'to', beats=16, bpm=126)
def _():
    b = [tight('P.beat1', .2, .03), tight('P.beat2', .2, .03), tight('P.beat', .2, .03)]; o = []; d = 16 * H
    for bar, div in enumerate((4, 2, 1, .5)):
        for i in range(int(16 / div)): t = bar * 16 + i * div; v = t / 64; o.append((pan(semis(b[i % 3], 12 * v ** 2)[:N(div * h * .95)] if div < 2 else semis(b[i % 3], 12 * v ** 2), .7 * np.sin(i * 1.7) * v), t * h, .25 + .75 * v))
    y = mix(*o)[:N(d)]; y = svf(y, eline(len(y) / SR, (0, 500), (.6, 3500), (1, 15000)), 1.2); z = E(svf(ns(len(y) / SR), eline(len(y) / SR, (0, 500), (1, 9000)), 1.5, 'bp')[:len(y)], np.linspace(0, 1, len(y)) ** 2.5); return cut(sat(verb(mix((y, 0), (norm(z), 0, .22)), .9, .18), 2.), d)

@snd('Sykekoukku', 'The Beat House Hook 2bar', 'loop', beats=8, bpm=126)
def _():
    y = grv(h, ('P.the1', 2, .7), ('P.beat1', 4), ('P.the2', 7, .7), ('P.beat2', 8), ('P.the_', 11, .7), ('P.beat', 12), ('P.the1', 18, .7), ('P.beat1', 20), ('P.beat', 22.5, .5, -.7, 0, .9), ('P.beat', 23.5, .5, .7, 0, .9), ('P.the_', 26, .8), ('P.beatbig', 28, 1.1), ('P.beat', 30, .55, .5, -3, .9), ('P.beat', 31, .5, -.5, -5, .9))
    return verb(echo(sat(y, 1.8), H * .75, .38, 4, .18, 450, 4000), .8, .12, .4)

@snd('Sykelaulu', 'The Beat Talkbox Riff Fm 2bar', 'loop', beats=8, bpm=126)
def _():
    o = [(pan(talkbox('P.beatbig', (m,), (m - 12, m, m + 7, m + 12), .85, 1.35).mean(1), .25 * (-1) ** i), t * h, g) for i, (t, m, g) in enumerate(((0, 53, 1), (3, 56, .9), (6, 58, 1), (10, 56, .8), (12, 53, 1), (14, 51, .8), (16, 53, 1), (19, 60, 1), (22, 58, .9), (24, 56, .9), (27, 58, .8), (30, 51, .9)))]
    return verb(echo(sat(seqw(8 * H, *o), 1.8), H * .75, .42, 5, .24, 450, 4500), 1.2, .18, .35)

@snd('Paha Kierre', 'Evil Feeling Hypnotic 2bar', 'loop', beats=8, bpm=135)
def _():
    y = grv(q, ('P.evil', 2, 1., 0, -3), ('P.feeling', 10, .9, 0, -3), ('P.feeling', 13, .45, -.8, -3, 1.5), ('P.feeling', 14.5, .4, .8, -3, 1.5), ('P.evil', 18, 1., 0, -3), ('P.lost', 26, .8, 0, -5)); return dub(sat(y, 2.2), Q * .75, .55, 6, .32, 1.8, .6)

@snd('Tiedan Sen', 'I Know What It Does to You Vocoder Hook Fm 4bar', 'loop', beats=16, bpm=126)
def _():
    a = talkbox('P.does', (53, 53, 56, 53, 60, 58), (41, 53, 60, 63, 68), .7, 1.25); b = talkbox('P.sing', (60, 63, 65), (51, 58, 63, 67), .7, 1.4); y = seqw(16 * H, (a, 4 * h, 1), (b, 26 * h, .9), (a, 36 * h, .95), *line_(h, ('P.iknow', 56, .8), ('P.iknow', 60, .7))); return dub(sat(y, 1.7), H * .75, .48, 6, .28, 1.8, .4)

# =============================================================== the voice lesson
SET = 1
dry(('Kuultava', 'You Must Be Heard', 'V.heard'), ('Ymmarrettava', 'You Must Be Understood', 'V.understood'), ('Miellyttava', 'You Must Be Pleasing', 'V.pleasing'), ('Kolme Kohtaa', 'Now Remember These Three Points', 'V.points'), ('Viidakko', 'Jungle', 'V.jungle'), ('Paanmetsastajat', 'Headhunters', 'V.hunters'), ('Yo', 'One Night', 'V.night'),
    ('Aurinko Laskee', 'The Sun Was Going Down', 'V.sundown'), ('Aani Pensaissa', 'Noise in the Bushes', 'V.noise'), ('Jokin Oli', 'Something Was', 'V.something'), ('Hiipii', 'Creeping Towards Us', 'V.creeping'), ('Yhtakkia', 'All of a Sudden', 'V.sudden'), ('Hyokkasi', 'It Attacked Us', 'V.attacked'), ('Strutsi', 'An Ostrich', 'V.ostrich'),
    ('Epuhe', 'Many of Us Clutter Up Our Speech with Uhs and Ers', 'V.clutter'), ('Ooo', 'Uh Low', 'V.uh4'), ('Oo', 'Uh', 'V.uh1'), ('Aa', 'Er', 'V.er3'))

@snd('Viidakon Kaiku', 'Jungle Dub Throw')
def _(): return dub(sat(w('V.jungle'), 1.9), H * .75, .68, 10, .5, 2.8)

@snd('Strutsin Isku', 'It Was an Ostrich Drop')
def _():
    x = w('V.ostrich'); s = sine(eline(1.2, (0, 95), (.2, 48), (1, hz(29)))) * dec(1.2, 1.) * ar(N(1.2), .004, .1); return verb(sat(mix((w('V.itwas'), 0, .7), (tape(x, .5, 1.3), .95, 1.), (semis(x, -12), .95, .4), (s, .95 + hitp(x), .6)), 2.2), 1.6, .22, .6, 1.6)

@snd('Hiipija', 'Something Was Creeping Granular Crawl')
def _():
    x = np.concatenate([w('V.something'), w('V.creeping')]); d = len(x) / SR; g = grains(x, d * 1.5, 420, (.03, .11), (-12, -5, 0), pos=lambda u: u, dens=lambda u: .4 + .6 * u, spread=1.); return verb(sat(mix((semis(x, -4), .1, .8), (norm(g), 0, .6)), 1.9), 2.2, .3, .65, 1.8)

@snd('Yhtakkinen Nousu', 'All of a Sudden Predrop 1bar', 'to', beats=4, bpm=126)
def _():
    x = w('V.sudden'); s = tight(x[N(.35):], .1); u = np.linspace(0, 1, N(4 * H)); o = [(x, .12), *[(pan(s * (.5 + .05 * i), .6 * (-1) ** i), (10 + i * .5) * h) for i in range(8)]]; r = rev(verb(w('V.attacked'), 1.4, .8, .4))[-N(3 * H):]
    return cut(sat(mix((mix(*o), 0), (E(r, np.linspace(0, 1, len(r)) ** 2), H - .004, .55), (E(svf(ns(4 * H), eline(4 * H, (0, 300), (1, 9000)), 2, 'bp'), u ** 3), 0, .25)), 1.8), 4 * H)

@snd('Hyokkays', 'It Attacked Us Bitten to Pieces')
def _():
    x = w('V.attacked'); s = .045; y = mix((x[:N(.5)], 0), *[(pan(crush(tight(x[N(.27):], s), int(3 + i % 4), 6000 + 900 * i), rng_(-.9, .9)), .5 + i * s, .95 ** i) for i in range(18)]); return verb(sat(y, 2.4), 1.2, .2, .45)

@snd('Kuoro Kuultava', 'You Must Be Heard Choir Fm')
def _(): return verb(sat(sung('V.heard', (53, 53, 56, 60), 1.35, ((7, .5, -.7), (12, .4, .7), (15, .25, .2), (-12, .5, 0))), 1.6), 3., .36, .4, 1.9)

@snd('Ooo Laulu', 'Uh Er Sung Riff Fm 1bar', 'loop', beats=4, bpm=126)
def _():
    o = [(pan(retune(w(k)[:N(l * h * 1.1)], (m,), 1., 1.), p), t * h, g) for k, t, l, m, p, g in (('V.uh1', 0, 3, 53, 0, 1), ('V.uh2', 3, 3, 56, -.3, .9), ('V.er3', 6, 2, 60, .3, 1), ('V.uh1', 8, 3, 58, 0, .9), ('V.er2', 11, 3, 56, -.3, .9), ('V.uh4', 14, 2, 51, .3, .9))]; y = mix(*o); return verb(echo(sat(y, 1.7), H * .75, .42, 4, .22, 450, 4500), 1., .16, .4)

@snd('Takeltelu', 'Uh Er Stammer Percussion 2bar', 'loop', beats=8, bpm=126)
def _():
    K = ['V.uh1', 'V.uh2', 'V.er3', 'V.er1', 'V.uh4', 'V.er2']; r = dsp.rng; hits = [(0, 0, -5), (3, 1, 0), (4, 2, 3), (6, 0, 0), (7, 3, 5), (10, 4, 0), (11, 2, 7), (12, 1, -5), (14, 5, 3), (15, 2, 0)]
    o = [(pan(semis(tight(K[(k + b) % 6], .11, .012), p + 2 * b * (t > 10)), .75 * np.sin(t * 2.3)), (t + 16 * b + (.14 if t % 2 else 0)) * h, r.uniform(.55, 1)) for b in (0, 1) for t, k, p in hits]; return verb(echo(sat(mix(*o), 2.2), H * .75, .35, 3, .18, 500, 5000), .6, .12, .4)

@snd('Kolme Saantoa', 'Heard Understood Pleasing Quantised 4bar', 'loop', beats=16, bpm=126)
def _():
    y = grv(h, ('V.youmust', 0), ('V.heardw', 4), ('V.heardw', 7, .5, -.7, 0, 1.4), ('V.heardw', 10, .45, .7, 0, 1.4), ('V.youmust', 16), ('V.underw', 20), ('V.youmust', 32), ('V.pleasew', 36), ('V.pleasew', 39, .5, .7, 3, 1.4), ('V.pleasew', 42, .45, -.7, 5, 1.4), ('V.youmust', 48), ('V.youmust', 50, .8), ('V.youmust', 52, .85), ('V.heardw', 56, 1.1))
    return verb(echo(sat(y, 1.7), H * .75, .42, 5, .24, 420, 4000), 1.1, .16, .4)

@snd('Viidakon Yo', 'Creeping in the Jungle Dark Loop 4bar', 'loop', beats=16, bpm=135)
def _():
    o = grv(q, ('V.something', 4, .9, -.3, -2), ('V.creepw', 14, 1., .3, -2), ('V.creepw', 18, .5, .8, -2, 1.5), ('V.creepw', 20, .4, -.8, -2, 1.5), ('V.jungle', 28, 1., 0, -2), ('V.noisew', 42, .8, .5, -5), ('V.tacked', 52, 1., 0, -2, 3), ('V.tacked', 55, .6, -.6, -2, 1.4), ('V.tacked', 56.5, .5, .6, -2, 1.4)); return verb(mix((dub(sat(o, 2.), Q * .75, .55, 7, .34, 2.2, .65), 0), *[(raw('Taikarumpu'), t * q, .18) for t in (0, 11, 24, 32, 43, 60)]), 1.6, .2, .6)

# =============================================================== how to spot
SET = 2
dry(('Ulkonako', 'Physical Appearance Counts for Nothing', 'S.appearance'), ('Han On', 'She May Be a Communist', 'S.shemay'), ('Han Lienee', 'He May Be a Communist', 'S.hemay'), ('Pakko Olla', 'He Must Be a Communist', 'S.hemust'), ('Sanaan Luotamme', 'We Take His Word for It', 'S.word'), ('Kaikki Nama', 'All These Things', 'S.allthese'), ('Pitka Aika', 'Over a Period of Time', 'S.period'),
    ('Todelliset Kasvot', 'Dont Show Their Real Faces', 'S.dontshow'), ('Kasvot', 'Real Faces', 'S.faces'), ('Ei Mitaan', 'Nothing word', 'S.nothing'), ('Toveri', 'Communist word', 'S.communist'), ('Taytyy', 'Must Be', 'S.must'))

@snd('Naamio', 'Real Faces Dark Vocoder Fm')
def _(): return verb(echo(sat(mix((talkbox('S.faces', (53, 51, 53), (41, 48, 53, 56, 60), .85, 1.5), 0), (semis(w('S.faces'), -7), .02, .3)), 2.2), H * .75, .5, 5, .28, 350, 3200), 2.6, .3, .5, 1.7)

@snd('Tyhjyys', 'Nothing Falling Away')
def _():
    x = w('S.nothing'); y = mix(*[(pan(lp(semis(x, -2.5 * i), 9000 * .72 ** i), .7 * (-1) ** i * (i > 0)), i * H * .75, .78 ** i) for i in range(7)]); return verb(sat(y, 1.7), 3., .32, .6, 2.)

@snd('Kuulustelu', 'He Must Be a Communist PA Hall')
def _(): p = sat(bp(w('S.hemust'), 330, 4300, 2) * 1.8, 2.4); return verb(mix((p, 0), (pan(p, -.8), .137, .4), (pan(p, .8), .219, .32), (pan(lp(p, 1800), -.3), .43, .22)), 3.6, .34, .6, 2.6, .03)

@snd('Punainen Lanka', 'She May He May Ping Pong 2bar', 'loop', beats=8, bpm=126)
def _():
    y = grv(h, ('S.shemay', 2, 1., -.6, 0, 5), ('S.communist', 9, .8, 0), ('S.hemay', 18, 1., .6, 0, 5), ('S.communist', 25, .8, 0), ('S.communist', 28, .5, -.7, 3, 1.2), ('S.communist', 29.5, .5, .7, 3, 1.2), ('S.communist', 31, .5, 0, 5, .9)); return verb(echo(sat(y, 1.8), H * .75, .4, 4, .22, 420, 4200), .9, .14, .4)

@snd('Tavutanssi', 'Communist Syllable Chop Groove 1bar', 'loop', beats=4, bpm=126)
def _():
    x = w('S.communist'); a = x[:N(.2)]; b = x[N(.2):N(.38)]; c = x[N(.38):]; f = lambda y: y * ar(len(y), .002, .01); o = [(pan(semis(f(z), p), pn), t * h, g) for t, z, p, pn, g in ((0, a, -5, 0, 1), (2, b, 0, -.5, .7), (3, c, 0, .5, .7), (4.1, a, 0, 0, .9), (6, a, 3, .4, .7), (7.1, b, 3, -.4, .7), (8, c, -3, 0, .8), (10, a, -5, 0, 1), (11.1, b, 7, .7, .6), (12, a, 0, 0, .9), (13.1, b, 0, -.6, .7), (14, c, 5, .3, .7), (15.1, b, -5, 0, .7))]; return verb(sat(mix(*o), 2.2), .6, .12, .4)

@snd('Kasvoton', 'Dont Show Their Real Faces Techno 2bar', 'loop', beats=8, bpm=135)
def _():
    y = grv(q, ('S.dontshow', 2, 1., 0, -3), ('S.real', 20, .9, 0, -3), ('S.facesw', 24, 1., 0, -3), ('S.facesw', 27, .5, -.7, -3, 1.4), ('S.facesw', 28.5, .45, .7, -3, 1.4)); return dub(sat(mix((y, 0), (comb(y, hz(41) * np.ones(len(y)), .75), 0, .1)), 2.4), Q * .75, .5, 6, .28, 1.6, .6)

@snd('Todistaja', 'Granular Witness Ghost Texture 4bar', 'loop', beats=16, bpm=126)
def _():
    x = _c['S'][N(6.8):N(58.9)]; g = np.zeros((N(17 * H), 2))
    for i in range(16): s = dsp.rng.uniform(0, 50); y = grains(x[N(s):N(s + .6)], H * 1.1, 24, (.03, .12), (-12, 0, 0, 7), dens=lambda u: (1 - u) ** 1.2 + .1); k = N(i * H); y = y[:len(g) - k]; g[k:k + len(y)] += norm(y) * (.6 + .4 * (i % 4 == 0))
    return verb(sat(norm(hp(g, 160)), 1.8), 2., .3, .5, 1.6)

# =============================================================== cross talk
SET = 3
@snd('Kuule Syke', 'You Must Be Heard The Beat House Hook 4bar', 'loop', beats=16, bpm=126)
def _():
    y = grv(h, ('V.youmust', 0, .9, -.25), ('V.heardw', 4, .9, -.25), ('P.the1', 14, .7), ('P.beat1', 16, 1.), ('P.the2', 19, .7), ('P.beat2', 20, 1.), ('P.the_', 23, .7), ('P.beat', 24, 1.), ('P.beat', 27, .5, .7, 0, .9), ('P.beat', 28, .5, -.7, 0, .9), ('V.youmust', 32, .9, .25), ('V.underw', 36, .9, .25), ('P.the1', 46, .7), ('P.beat1', 48, 1.), ('P.the2', 51, .7), ('P.beat2', 52, 1.), ('P.the_', 55, .7), ('P.beatbig', 56, 1.1), *[('P.beat', 58 + i * .75, .5 + .05 * i, .6 * (-1) ** i, i, .7) for i in range(8)])
    return verb(echo(sat(y, 1.8), H * .75, .4, 4, .2, 420, 4200), 1., .14, .4)

@snd('Yhteinen Etu', 'A Mutually Deep Interest In the Beat 4bar', 'loop', beats=16, bpm=126)
def _():
    y = grv(h, ('J.mutually', 4, .9, -.3), ('J.deep', 8, 1., -.3), ('J.interest', 12, .9, -.3), ('P.inthebeat', 24, 1., .3), ('P.beat', 27, .5, .8, 0, 1), ('P.beat', 28, .45, -.8, 0, 1), ('J.deep', 40, 1., -.2, -4), ('P.the1', 46, .7), ('P.beat1', 48, 1.), ('P.the2', 51, .7), ('P.beat2', 52, 1.), ('P.the_', 55, .7), ('P.beat', 56, 1.)); return dub(sat(y, 1.8), H * .75, .42, 5, .24, 1.4, .45)

@snd('Lyhyesti Syke', 'In Short The Beat Oneshot')
def _(): return verb(echo(sat(mix((w('J.in_short'), 0, .95), (w('P.beat3'), 1.0, 1.)), 1.7), H * .75, .42, 5, .24, 400, 3800), 1.4, .18, .45)

@snd('Epaily Viidakossa', 'Creeping Suspicion Dark Story 8bar', 'loop', beats=32, bpm=135)
def _():
    o = grv(q, ('J.suspicion', 4, .9, .3, -2), ('V.something', 22, .9, -.3, -2), ('V.creepw', 32, 1., -.3, -2), ('P.evil', 52, 1., 0, -3), ('P.feeling', 60, .9, 0, -3), ('V.jungle', 76, .9, -.3, -2), ('S.nothing', 92, .8, .4, -3), ('P.lost', 104, .9, 0, -3), ('S.facesw', 118, .9, .3, -3), ('S.facesw', 121, .4, -.7, -3, 1.4), ('S.facesw', 123, .35, .7, -3, 1.4)); return dub(sat(o, 2.), Q * .75, .6, 8, .4, 2.6, .65)

@snd('Strutsikomitea', 'He Must Be an Ostrich Breakdown')
def _(): return verb(sat(mix((w('S.person'), 0, .8), (w('S.must'), 3.75, .9), (tape(w('V.ostrich'), .62, 1.5), 4.5, 1.), (semis(w('V.ostrichw'), -12), 4.7, .35)), 1.7), 1.8, .2, .5, 1.6)

@snd('Sataprosenttinen', 'Appearance Nothing Hundred Percent Beat 4bar', 'loop', beats=16, bpm=126)
def _():
    y = grv(h, ('S.appearance', 0, .9, -.3), ('P.hundred', 20, 1., .3), ('P.percent', 28, .5, -.7, 0, 1.6), ('P.percent', 30, .5, .7, 0, 1.6), ('S.nothing', 36, .9, -.3), ('S.nothing', 39, .45, .7, 0, 1.4), ('P.the1', 46, .7), ('P.beat1', 48, 1.), ('P.the2', 51, .7), ('P.beat2', 52, 1.), ('P.the_', 55, .7), ('P.beatbig', 56, 1.), ('P.beat', 60, .5, .6, 3, .9), ('P.beat', 61.5, .5, -.6, 5, .9), ('P.beat', 63, .5, 0, 7, .9)); return verb(echo(sat(y, 1.7), H * .75, .4, 4, .2, 420, 4200), 1., .14, .4)

@snd('Aseet ja Syke', 'New Weapons The Beat Peak Loop 2bar', 'loop', beats=8, bpm=135)
def _():
    y = grv(q, ('J.new', 2, .9, -.3), ('J.weapons', 4, 1., -.3), ('P.beat', 10, .8, .6, 0, 1.2), ('P.beat', 12, 1., .3), ('J.weapons', 18, .6, .7, 0, 1.4), ('J.weapons', 19.5, .6, -.7, 0, 1.4), ('P.the_', 22, .7), ('P.beatbig', 24, 1.1), ('P.beat', 28, .6, -.5, -3, .9), ('P.beat', 29, .6, .5, -3, .9), ('P.beat', 30, .65, -.5, -5, .9), ('P.beat', 31, .7, .5, -7, .9)); return verb(echo(sat(y, 2.4), Q * .75, .42, 4, .22, 400, 3800), .9, .14, .45)

@snd('Suurkokous', 'Everybody Beat Crowd Chant 1bar', 'loop', beats=4, bpm=126)
def _(): return verb(sat(mix(*[(crowd('P.beatbig' if i % 2 else 'P.beat1', 8, .03), i * H + .0, 1.) for i in range(4)], (pan(w('V.uh1')[:N(.12)], .5), 7 * h, .5), (pan(w('V.er3')[:N(.12)], -.5), 15 * h, .5)), 2.2), 1.4, .24, .5, 1.6)

def kit():
    """Drum sounds cut from mouths: plosives, sibilants and breath."""
    b = tight('P.beatbig', .12, .03); k = mix((semis(b, -12), 0, .7), (sine(eline(.24, (0, 150), (.2, 58), (1, 44))) * dec(.24, .2) * ar(N(.24), .001), .004, 1.)); s1 = hp(w('V.short')[N(.26):N(.42)], 2500); s2 = hp(w('S.facesw')[-N(.2):-N(.05)], 3500); t = hp(tight('V.tacked', .09, .02), 700)
    f = lambda x, d: norm(x[:N(d)] * dec(d, d * .9)[:len(x[:N(d)])]); return k.mean(1), f(s1, .11), f(s2, .06), f(t, .08), tight('S.communist', .1, .02)
@snd('Puherummut', 'Speech Beatbox House 2bar', 'loop', beats=8, bpm=126)
def _():
    k, s, t, c, m = kit(); o = [(sat(norm(k), 1.6), i * H, 1.) for i in range(8)] + [(pan(s, .1), (4 + 8 * i) * h, .75) for i in range(4)] + [(pan(t, .35), (2 + 4 * i) * h, .5) for i in range(8)] + [(pan(t, -.5), (i * 2 + 1.12) * h, .2) for i in range(16)]
    o += [(pan(c, .7 * np.sin(x)), (x + .1) * h, .45) for x in (3, 7, 10, 19, 22.9, 27, 30)] + [(pan(semis(m, p), -.4), x * h, .45) for x, p in ((6, 0), (11, 3), (14, -4), (22, 0), (26, 5), (29, -4))]; return verb(sat(mix(*o), 1.8), .5, .1, .4)

@snd('Puhekone', 'Speech Beatbox Techno 2bar', 'loop', beats=8, bpm=135)
def _():
    k, s, t, c, m = kit(); o = [(sat(norm(k), 3), i * Q, 1.) for i in range(8)] + [(pan(t, .4 * (-1) ** i), (i + .0) * q, .22 + .25 * (i % 4 == 2)) for i in range(32)] + [(pan(crush(semis(c, -5), 6, 9000), .6 * np.sin(x * 1.3)), x * q, .55) for x in (3, 6, 11, 14, 19, 22, 25, 27, 30)] + [(pan(s, 0), x * q, .55) for x in (12, 28)] + [(pan(semis(m, -7), .3), x * q, .5) for x in (7, 15, 23, 31)]; return verb(sat(mix(*o), 2.4), .8, .14, .55)

@snd('Haamukokous', 'Four Ghosts Chord Pad Fm')
def _():
    d = 5.; o = []
    for k, m, p in (('J.deep', 53, -.7), ('P.evil', 60, .7), ('V.jungle', 63, -.25), ('S.real', 68, .25)): x = retune(w(k), (m,), 1.2); i = N(hitp(x) + .03); o.append((E(freeze(x[i:i + N(.15)], d, .3), line(d, (0, 0), (.25, 1), (.6, .7), (1, 0)) ** 1.3) * np.array([1 - max(0, p), 1 + min(0, p)]), 0, .6))
    return verb(chorus(sat(mix(*o), 1.5), .3, .004, .012, .5), 3.6, .4, .4, 2.)


def job(a):
    i, paths, out = a; r = REG[i]
    if not _c:
        dsp.reseed(7)
        for k, p, top in zip('PVS', paths, (7200, 5600, 7600)): _c[k] = clean(load(p), top)
        dsp.reseed(7); chops._c['x'] = chops.clean(paths[3])
    n = sum(1 for z in REG[:i + 1] if z['set'] == r['set']); dsp.reseed(zlib.crc32(r['name'].encode()))
    try: y = finish(r['fn'](), r['kind'], r.get('beats'), r.get('bpm'))
    except Exception: import traceback; return 'FAIL ' + r['name'] + traceback.format_exc()[-400:]
    b = f" {r['bpm']}bpm" if 'bpm' in r else ''; os.makedirs(f"{out}/{SETS[r['set']]}", exist_ok=True); write24(f"{out}/{SETS[r['set']]}/{n:02d} {r['name']} - {r['desc']}{b}.wav", y); m = y.mean(1); z = 'bpm' in r and len(y) != round(r['beats'] * 60 / r['bpm'] * OUT)
    return f"{r['set']}.{n:02d} {r['name'][:18]:18s} {len(y) / OUT:5.2f}s peak {20 * np.log10(np.abs(y).max()):5.1f} crest {20 * np.log10(np.abs(y).max() / np.sqrt((y ** 2).mean())):5.1f} mono {20 * np.log10(np.sqrt((m ** 2).mean() / (y ** 2).mean())):5.1f} end {20 * np.log10(np.abs(y[-20:]).max() + 1e-9):6.1f}" + (' LENGTH' if z else '') + ('' if np.isfinite(y).all() else ' NAN')


if __name__ == '__main__':
    with Pool(4) as p:
        for l in p.imap_unordered(job, [(i, sys.argv[1:5], sys.argv[5]) for i in range(len(REG))]): print(l)
