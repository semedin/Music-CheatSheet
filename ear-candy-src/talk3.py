"""python3 talk3.py PREACHER VOICE_LESSON SPOT JFK LSD TEENS LOOKS RUSSELL GROVE OUTDIR [--keys] [names]
Third batch: the narration of a film about the Spring Grove LSD research (GROVE), then every voice so far together with the sung
Joiku riffs, then single words sung on one note to play from a keyboard. The recordings are not in this repository. --keys renders
the tuned loops and one-shots in all twelve minor keys; the playable words need none, since a sampler moves them."""
import sys, os, zlib
import numpy as np
from types import SimpleNamespace
from multiprocessing import Pool
from scipy.signal import resample_poly, istft, stft
from scipy.ndimage import gaussian_filter, percentile_filter, uniform_filter1d
import dsp, chops, talk, talk2
from dsp import *
from nature import *
from build import write24, tag
from recipes import cut, E, raw
from recipes2 import chord, ns, radio, comb
from chops import hitp, retune, seqw
from talk import H, Q, h, q, w, line_, grv, tight, dub, tape, crowd, rng_
from talk2 import sung, talkbox, tune, fit, acid, step, HB, H2, H4, T1, T2, T4, KEYS

talk.W['G'] = dict(road=(.14, 1.62), extra=(2.18, 3.5), trip=(3.1, 3.5), intomind=(3.66, 4.95), humanmind=(3.97, 4.95), human=(3.97, 4.38), mind=(4.38, 4.95), lsd=(6.84, 7.7), el=(6.84, 7.05), es=(7.04, 7.36), dee=(7.38, 7.7), acidlong=(7.84, 9.8), acid=(8.42, 8.84), compound=(10.12, 11.46), accident=(11.62, 12.9), accw=(11.78, 12.32),
    fungus=(17.43, 19.36), fungusw=(18.76, 19.36), easy=(19.86, 21.22), potent=(21.38, 22.5), potentw=(21.86, 22.5), doses=(24.46, 26.72), dosew=(26.2, 26.72), drastic=(27.14, 29.3), drasticw=(27.86, 28.6), pictures=(38.5, 40.42), musicw=(39.92, 40.42), eerie=(42.62, 44.52), eeriew=(42.8, 43.2), excerpt=(45.37, 47.86),
    fantastic=(51.46, 53.16), fantw=(51.72, 52.56), merging=(53.16, 55.46), mergew=(53.86, 54.42), forms=(54.86, 55.46), bounds=(55.52, 56.84), dissolve=(56.08, 56.84), described=(58.74, 61.22), psych=(60.24, 61.22), delic=(60.7, 61.22), altering=(61.38, 62.62), turns=(63.1, 64.82), turnsw=(63.1, 63.46), senses=(63.5, 64.0), inside=(63.98, 64.82), out=(64.42, 64.82),
    seen=(65.08, 66.78), sounds=(65.08, 65.63), seenw=(66.16, 66.78), heard=(67.08, 68.44), colors=(67.28, 67.76), heardw=(67.72, 68.44), felt=(69.2, 71.64), words=(69.2, 69.78), ideas=(69.8, 70.34), feltw=(71.08, 71.64))
REG = []; SETS = ['22 Tapiolan Matka - Spring Grove', '23 Suuri Runonlaulu - Grand Cross Talk', '24 Sanojen Synty - Playable Words']
H8 = dict(beats=32, bpm=126); T8 = dict(beats=32, bpm=135)


def snd(name, desc, kind='shot', **k):
    def d(fn): REG.append(dict(name=name, desc=desc, kind=kind, fn=fn, set=SET, **k)); return fn
    return d
def deep(x, top=6400, K=2048):
    """For speech over film music: the background is tracked within .8 s, and frames without a voice in them are shut."""
    f, t, S = stft(x, OUT, nperseg=K, noverlap=K * 3 // 4); A = np.abs(S) ** 2; n = percentile_filter(uniform_filter1d(A, 3, axis=1)[:, ::2], 30, size=(1, int(.8 * OUT / (K // 4)) // 2)); n = np.repeat(n, 2, axis=1)[:, :A.shape[1]] * 5 + 1e-14
    g = np.zeros_like(A); prev = np.zeros(len(f))
    for i in range(A.shape[1]): r = np.maximum(A[:, i] / n[:, i] - 1, 0); s = np.maximum(.93 * prev + .07 * r, .3 * r); g[:, i] = s / (1 + s); prev = g[:, i] ** 2 * A[:, i] / n[:, i]
    v = (f > 250) & (f < 3500); p = (g[v] * A[v] ** .25).sum(0) / (A[v] ** .25).sum(0); p = np.clip((p - .12) / .25, 0, 1); p = uniform_filter1d(np.maximum.reduce([np.roll(p, k) for k in range(-3, 4)]), 5)
    y = istft(S * np.maximum(gaussian_filter(g, (.8, .6)) * (.15 + .85 * p), .02), OUT, nperseg=K, noverlap=K * 3 // 4)[1][:len(x)]; y = lp(hp(resample_poly(y, 2, 1), 85, 3), top, 4); y = y + .5 * bp(y, 2200, 5200, 1) - .3 * bp(y, 260, 480, 1)
    e = env(np.abs(bp(y, top * .5, top * .95)), .002, .015); y = y + bp(dsp.rng.standard_normal(len(y)), top, 13500) * e * .45; v = env(np.abs(y), .005, .12); return norm(y * (np.maximum(v, .1 * v.max()) / v.max()) ** -.3)
def dry(*rows):
    for nm, de, k in rows: snd(nm, de + ' dry')(lambda k=k: w(k))
def out(y, bpm=126, wet=.2, room=1., mix_=.14, drive=1.9, dark=.42, fb=.4): b = 60 / bpm; return verb(echo(sat(y, drive), b * .75, fb, 5, wet, 420, 4300), room, mix_, dark)
def wrap(y, d):
    """Fold a loop's tail on to its start and give back exactly d seconds."""
    n = N(d); y = st(y); z = np.zeros((n, 2))
    for i in range(0, len(y), n): c = y[i:i + n]; z[:len(c)] += c
    return z
def joik(name, times, d):
    """A sung riff (see riffs.py) repeated through d seconds."""
    x = st(raw(name)); L = d / times; x = norm(wrap(x, L)); return np.concatenate([x] * times)[:N(d)]
def duck(bed, voice, amt=.55):
    """Turn the bed down while somebody speaks."""
    v = env(np.abs(voice).max(1) if voice.ndim == 2 else np.abs(voice), .01, .16); v = np.clip(v / v.max() * 2, 0, 1); n = min(len(bed), len(v)); g = np.ones(len(bed)); g[:n] = 1 - amt * v[:n]; return bed * g[:, None]
def over(bed, y, d, g=.5, amt=.5): y = wrap(y, d); return mix((duck(st(bed)[:N(d)], y, amt), 0, g), (norm(y), 0, .8))
def pad_(k, note, chords, bar, bright=5200):
    """A choir frozen out of one vowel, a chord per `bar` seconds."""
    x = tune(k, note, 1.4); i = N(hitp(x) + .05); s = x[i:i + N(.2)]; o = []
    for b, ch in enumerate(chords):
        for n, m in enumerate(ch): f = freeze(semis(s, m - note), bar + 1., .3); o.append((E(f, line(bar + 1., (0, 0), (.14, 1), (.86, 1), (1, 0))) * np.array([1 - .3 * n, .35 + .3 * n]), b * bar, .4))
    return norm(lp(chorus(mix(*o), .25, .004, .012, .5), bright))


# =============================================================== the trip
SET = 0
dry(('Vahemman Kuljettu', 'Down a Road Less Traveled', 'G.road'), ('Erikoinen Matka', 'An Extraordinary Trip', 'G.extra'), ('Ihmismieleen', 'Into the Human Mind', 'G.intomind'), ('Ihmismieli', 'Human Mind', 'G.humanmind'), ('LSD', 'LSD', 'G.lsd'), ('Pitka Nimi', 'Lysergic Acid Diethylamide', 'G.acidlong'), ('Kemiallinen', 'A Chemical Compound', 'G.compound'), ('Vahinko', 'An Accident of Research', 'G.accident'),
    ('Sieni', 'Derived from a Plant Fungus', 'G.fungus'), ('Helppo Tehda', 'It Proved Easy to Make', 'G.easy'), ('Uskomattoman Vahva', 'Incredibly Potent', 'G.potent'), ('Kolmesataatuhatta', 'Three Hundred Thousand Doses', 'G.doses'), ('Jokainen Annos', 'Each Dose Drastic in Its Effects', 'G.drastic'), ('Kuvat ja Musiikki', 'In These Pictures and This Music', 'G.pictures'), ('Aavemaista', 'The Eerie Effects of LSD', 'G.eerie'), ('Tutkimuselokuva', 'An Excerpt from a Psychological Research Film', 'G.excerpt'),
    ('Fantastinen', 'This Fantastic Imagery', 'G.fantastic'), ('Sulautuvat', 'Forms Merging into Other Forms', 'G.merging'), ('Rajat', 'Boundaries Dissolving', 'G.bounds'), ('Kokemus', 'The Experience Described as Psychedelic', 'G.described'), ('Psykedeelinen', 'Psychedelic', 'G.psych'), ('Mielta Muuttava', 'Mind Altering', 'G.altering'), ('Nurin', 'Turns the Senses Inside Out', 'G.turns'), ('Aanet Nahdaan', 'Sounds May Be Seen', 'G.seen'), ('Varit Kuullaan', 'And Colors Heard', 'G.heard'), ('Sanat Tuntuvat', 'Words Ideas May Be Felt', 'G.felt'))

@snd('Aistit Nurin', 'Turns the Senses Inside Out Hook 4bar', 'loop', **H4)
def _():
    r_ = rev(w('G.inside')); y = grv(h, ('G.turns', 8, 1., -.2), (r_, 20, .7, .5), ('G.out', 25, .55, -.7, 0, 1.6), ('G.out', 27, .5, .7, 0, 1.6), ('G.turns', 40, 1., .2), (r_, 50, .7, -.5), ('G.inside', 56, .9), ('G.out', 59, .6, -.6, 3, 1.4), ('G.out', 60.5, .6, .6, 5, 1.4), ('G.out', 62, .6, -.6, 7, 1.4)); return out(y)

@snd('Nurinkaanto', 'Inside Out Folded Through Itself')
def _():
    x = w('G.inside'); r_ = rev(x); L = len(x); u = np.linspace(0, 1, L); return verb(echo(sat(mix((x, 0), (E(r_, u ** .5), L / SR - .05, .9), (semis(x, -12), 2 * L / SR - .1, .6), (pan(semis(r_, -12), .5), 2 * L / SR + .9, .45), (pan(semis(x, 12), -.6), L / SR * 1.5, .25)), 1.9), H * .75, .5, 6, .3, 350, 4000), 2.8, .3, .4, 1.9)

@snd('Synestesia', 'Sounds May Be Seen and Colors Heard Vocoder Fm 4bar', 'loop', keyed=True, **H4)
def _():
    a = talkbox('G.seen', (53, 56, 58, 60), (41, 53, 60, 63, 68), .62, 1.); b = talkbox('G.heard', (63, 60, 58), (44, 56, 60, 63, 67), .62, 1.); c = talkbox('G.seen', (53, 56, 60, 63), (37, 53, 56, 60, 68), .62, 1.); d = talkbox('G.heard', (65, 63, 60), (39, 51, 58, 63, 67), .62, 1.); e = talkbox('G.heardw', (60,), (53, 60, 63, 68), .62, 1.)
    return dub(sat(seqw(16 * H, (a, 6 * h, 1.), (b, 22 * h, 1.), (e, 28 * h, .5), (c, 38 * h, 1.), (d, 54 * h, 1.), (pan(fit(e, 1.4 * h).mean(1), .6), 59 * h, .55), (pan(fit(e, 1.4 * h).mean(1), -.6), 61.5 * h, .5)), 1.8), H * .75, .45, 5, .24, 1.5, .38)

@snd('Aistikone', 'Seen Heard Felt Techno Switchboard 2bar', 'loop', **T2)
def _(): return out(grv(q, ('G.sounds', 0, 1., 0, -3), ('G.seenw', 4, .95, -.4, -3, 3.8), ('G.seenw', 7, .45, .7, -3, 1.4), ('G.colors', 10, 1., 0, -3), ('G.heardw', 14, .95, .4, -3, 3.5), ('G.words', 18, 1., 0, -3), ('G.feltw', 22, .95, 0, -5, 3.8), ('G.feltw', 25, .7, -.6, -5, 1.4), ('G.feltw', 26.5, .7, .6, -5, 1.4), ('G.feltw', 28, .75, -.6, -7, 1.4), ('G.feltw', 29.5, .7, .6, -8, 1.4)), 135, drive=2.4, dark=.55)

@snd('Rajat Liukenevat', 'Boundaries Dissolving into Dust')
def _():
    x = w('G.bounds'); t = x[N(.55):]; g = grains(t, 4.6, 520, (.012, .1), (0, 0, -5, 7, 12), pos=lambda u: u ** .6, dens=lambda u: (1 - u) ** 1.7 + .02, spread=1.); return verb(sat(mix((x, 0, .95), (norm(g), .75, .6)), 1.7), 3.4, .36, .35, 2.1)

@snd('Sulautuma', 'Forms Merging Choir of Shapes')
def _():
    x = w('G.merging'); return verb(chorus(sat(mix(*[(pan(warp(pad(x, 3.2), 1 + .22 * i * (T(3.2) / 3.2 - .72)), .8 * np.sin(i * 2.2)), .012 * abs(i), 1. if i == 0 else .42) for i in range(-3, 4)]), 1.8), .4, .004, .01, .45), 2.6, .28, .4, 1.8)

@snd('Psykedeelinen Riffi', 'Psychedelic Talkbox Riff Fm 2bar', 'loop', keyed=True, **H2)
def _():
    a = talkbox('G.psych', (53, 56, 58, 60), (41, 53, 60, 63, 68), .75, 1.); d = [talkbox('G.delic', (m, m + s), (m - 12, m, m + 7, m + 12), .75, 1.) for m, s in ((60, -2), (58, -2), (56, -3), (63, 2))]
    y = seqw(8 * H, (a, 4 * h, 1.), *[(pan(fit(d[i], 2.6 * h).mean(1), .45 * (-1) ** i), t * h, .75) for i, t in ((0, 10), (1, 13), (2, 16))], (a, 20 * h, .95), *[(pan(fit(d[i], 2.4 * h).mean(1), .45 * (-1) ** i), t * h, .75) for i, t in ((0, 26), (3, 28.5), (0, 31))]); return out(comb(y, 700 * 2 ** (1.2 * np.sin(2 * np.pi * np.arange(len(y)) / N(8 * H))), .35), wet=.24, mix_=.18)

@snd('Triolimieli', 'Psychedelic Triplet Roll Techno 2bar', 'loop', **T2)
def _():
    t3 = 4 / 3; return out(grv(q, ('G.psych', 4, 1., 0, -4), *[('G.delic', 8 + t3 * i, .75 - .04 * i, .7 * (-1) ** i, -4 - i % 3 * 2, 1.25) for i in range(6)], ('G.psych', 20, 1., 0, -4), *[('G.delic', 24 + t3 * i, .6 + .05 * i, .7 * (-1) ** i, -4 + 2 * i, 1.25) for i in range(6)]), 135, drive=2.4, dark=.5)

@snd('Kolme Kirjainta', 'L S D Spelled Chop Groove 1bar', 'loop', **HB)
def _(): return out(grv(h, ('G.el', 0, 1.), ('G.es', 3, .9, -.4, 0, 2.2), ('G.dee', 6, 1., .3, 0, 2.6), ('G.el', 8, .9), ('G.es', 10, .8, .5, 0, 1.6), ('G.dee', 12, 1., 0, 0, 1.8), ('G.dee', 14, .7, -.5, 3, .95), ('G.dee', 15, .7, .5, 5, .95)), room=.7)

@snd('Kirjainnousu', 'L S D Build 4bar', 'to', **H4)
def _(): return build_(('G.el', 'G.es', 'G.dee'), 64, h, 12)

def build_(K, n, s, up, start=4, fade=.35):
    """Words that crowd together and climb; ends dead on the downbeat."""
    o = []; t = 0.; i = 0; d = n * s
    while t < n - .1:
        v = t / n; g = start if v < .25 else start / 2 if v < .5 else start / 4 if v < .75 else start / 8; x = tight(K[i % len(K)], .5, .025); o.append((pan(semis(x, up * v ** 1.9)[:N(s * g * .95)], .75 * np.sin(1.9 * i) * v), t * s, fade + (1 - fade) * v)); t += g; i += 1
    y = pad(mix(*o), d)[:N(d)]; u = np.linspace(0, 1, len(y)); z = E(svf(ns(d), 400 * 26 ** u, 1.8, 'bp')[:len(y)], u ** 2.5); return cut(sat(verb(mix((svf(y, 600 * 24 ** u, 1.1), 0), (norm(z), 0, .22)), .9, .14), 2.2), d)

@snd('Annosten Maara', 'Three Hundred Thousand Doses Multiplying')
def _():
    x = w('G.doses'); a = x[:N(1.72)]; b = w('G.dosew'); o = [(a, 0, .95)]; n = 1; t = 1.74
    for r in range(6):
        for i in range(n): o.append((pan(semis(b, 0 if n == 1 else rng_(-1.5 - r, 1.5 + r)), rng_(-1, 1) if n > 1 else 0), t + rng_(0, .02 * r), 1. / n ** .55))
        t += .44; n = min(24, n * 2)
    return verb(sat(mix(*o), 1.9), 2.8, .28, .45, 2.1)

@snd('Vahva Koukku', 'Incredibly Potent House Hook 2bar', 'loop', **H2)
def _(): return out(grv(h, ('G.potent', 4, 1.), ('G.potentw', 9, .5, .7, 0, 1.8), ('G.potentw', 11, .45, -.7, 0, 1.8), ('G.potent', 20, 1.), ('G.potentw', 24, .8, -.4, 3, 1.8), ('G.potentw', 26, .8, .4, 3, 1.8), ('G.potentw', 28, .8, -.4, 5, 1.4), ('G.potentw', 29.5, .8, .4, 7, 1.4), ('G.potentw', 31, .75, 0, 8, .95)))

@snd('Drastinen', 'Each Dose Drastic Hard Techno 2bar', 'loop', **T2)
def _():
    y = grv(q, ('G.drastic', 8, 1., 0, -3), ('G.drasticw', 18, 1., 0, -3, 3.6), ('G.drasticw', 22, .9, -.4, -5, 1.9), ('G.drasticw', 24, .9, .4, -5, 1.9), ('G.drasticw', 26, .9, -.4, -7, 1.4), ('G.drasticw', 27.5, .85, .4, -7, 1.4), ('G.drasticw', 29, .85, 0, -8, 1.4)); return out(mix((y, 0), (comb(y, hz(41) * np.ones(len(y)), .82), 0, .14)), 135, drive=2.9, dark=.55)

@snd('Laboratorio', 'An Accident of Research Smash and Slam')
def _(): x = w('G.accident'); g = st(raw('Lasi')); b = st(raw('Rautaovi')); return verb(sat(mix((tape(x, .5, 1.65), 0, 1.), (norm(b)[:N(3.)], 1.1, .45), (norm(g)[:N(2.6)], 1.0, .22), (semis(w('G.accw'), -12), 1.55, .4)), 1.9), 2., .2, .5, 1.8)

@snd('Rihmasto', 'Plant Fungus Growing Underneath')
def _():
    x = w('G.fungus'); d = 5.5; g = grains(w('G.fungusw'), d, 340, (.05, .22), (-12, -19, -7), dens=lambda u: u * (1 - u) * 4 + .02, spread=1.); s = sine(eline(d, (0, hz(29)), (.5, hz(29)), (1, hz(24)))) * line(d, (0, 0), (.4, 1), (1, 0)); return verb(sat(mix((x, 0, .95), (norm(lp(g, 2600)), 1., .6), (s, 1.3, .35)), 1.8), 2.8, .26, .65, 2.)

@snd('Aavemaiset Vaikutukset', 'The Eerie Effects Reverse Haunt')
def _():
    x = w('G.eerie'); r_ = rev(verb(x, 2.4, .85, .4, 2.))[-N(2.2):]; return dub(sat(mix((E(r_, np.linspace(0, 1, len(r_)) ** 1.7), 0, .7), (semis(x, -2), 2.2, .95), (pan(ring(x, 173), .6), 2.23, .2)), 1.8), H * .75, .58, 8, .38, 3.4, .5)

@snd('Kelaprojektori', 'Psychological Research Film Projector Intro')
def _():
    x = radio(w('G.excerpt'), .25); L = len(x) / SR; c = [(pan(tight('S.communist', .02, .004) * .6 if i % 2 else hit(1.2, 900, 7000), rng_(-.4, .4)), i / 18 + rng_(0, .004), .16 + .05 * (i % 3 == 0)) for i in range(int((L + 1.) * 18))]; return verb(sat(mix((x, .55, .9), *c), 1.6), .8, .1, .55, 1.1)

@snd('Tapiolan Portti', 'Extraordinary Trip into the Human Mind Breakdown 8bar Fm', 'loop', keyed=True, **H8)
def _():
    p = pad_('G.mind', 53, ((53, 60, 68), (49, 60, 68), (56, 60, 67), (51, 58, 67)), 8 * H); y = mix((p, 0, .42), (w('G.road'), 8 * h, .95), (w('G.extra'), 40 * h, 1.), (w('G.intomind'), 58 * h, 1.), (semis(w('G.humanmind'), -5), 88 * h, .7), (w('G.mind'), 104 * h, .6), (w('G.mind'), 110 * h, .4)); return dub(sat(y, 1.5), H * .75, .45, 6, .26, 3., .4)

@snd('Putoava Matka', 'Trip Falling Downlifter 2bar', 'from', **H2)
def _():
    x = w('G.trip'); d = 8 * H; o = [(pan(lp(semis(x, -1.9 * i), 11000 * .84 ** i), .75 * np.sin(1.8 * i)), .3 * i * (1 + .03 * i), .9 ** i) for i in range(10)]; u = np.linspace(0, 1, N(d)); z = E(svf(ns(d), 9000 * .03 ** u, 1.4, 'bp')[:N(d)], (1 - u) ** 1.6); return verb(sat(mix(*o, (norm(z), 0, .28), (norm(st(raw('Ukkonen')))[:N(2.)], 0, .35)), 1.8), 2.4, .24, .5, 1.8)

@snd('Mielen Kaiku', 'The Human Mind Dub Throw')
def _(): return dub(sat(w('G.humanmind'), 1.9), H * .75, .68, 11, .5, 3., .55)

@snd('Mielen Kuoro', 'Mind Sung in Harmony Fm', keyed=True)
def _(): return verb(echo(sat(sung('G.mind', (60, 58, 56), 1.9, ((2, .45, -.7), (4, .45, .7), (7, .22, .2), (-7, .4, 0))), 1.6), H * .75, .45, 5, .24, 450, 5000), 3.2, .36, .3, 1.9)

@snd('Fantastinen Kierto', 'Fantastic Imagery Swirl 2bar', 'loop', **H2)
def _(): y = grv(h, ('G.fantastic', 8, 1.), ('G.fantw', 18, .9, -.4, -2, 3.8), ('G.fantw', 22, .8, .4, 0, 3.8), ('G.fantw', 26, .75, -.4, 3, 1.9), ('G.fantw', 28, .75, .4, 5, 1.9), ('G.fantw', 30, .7, 0, 7, 1.9)); return out(mix((y, 0, .8), (comb(y, 240 * 2 ** (2 * np.sin(2 * np.pi * np.arange(len(y)) / N(4 * H))), .7), 0, .28)), wet=.24)

@snd('Dietyyliamidi', 'Long Name 303 Talkbox Fm 4bar', 'loop', keyed=True, **T4)
def _():
    p = [(41, 1, 0), (53, 0, 0), (41, 0, 0), (41, 1, 1), (44, 0, 0), (41, 0, 0), (48, 1, 1), (53, 0, 0), (41, 0, 0), (39, 1, 1), (41, 0, 0), (56, 1, 0), (41, 0, 0), (51, 0, 1), (48, 1, 0), (None, 0, 0)]; r_ = [(None if m is None else m - 5 if m > 45 else m - 2, a, s) for m, a, s in p]; a = acid(p * 3 + r_, q, 280, 3600, 10.); L = len(a)
    v = wrap(grv(q, ('G.acidlong', 10, 1.), ('G.acid', 24, .9, 0, 0, 1.9), ('G.acid', 27, .9, 0, 0, 1.9), ('G.acid', 30, .9, 0, 0, 1.9), ('G.acidlong', 42, 1.), ('G.acid', 56, .9, 0, 0, 1.4), ('G.acid', 57.5, .9, 0, 0, 1.4), ('G.acid', 59, .9, 0, 0, 1.4), ('G.acid', 60.5, .9, 0, 0, 1.4), ('G.acid', 62, .9, 0, 0, 1.4)), L / SR)[:L]
    return out(mix((norm(st(vocode(v.mean(1), sat(a, 3) + .05 * noise(L / SR)[:L], 30)[:L])), 0, 1.), (st(a), 0, .22), (v, 0, .1)), 135, .16, .8, .1, 2.4, .45)

@snd('Nurin Pudotus', 'Turns the Senses Inside Out Predrop 2bar', 'to', **H2)
def _():
    d = 8 * H; s = tight('G.out', .14, .02); r_ = rev(verb(w('G.inside'), 2., .85, .4, 1.9))[-N(3.4 * H):]; u = np.linspace(0, 1, N(d)); y = mix((w('G.turns'), 2 * h, 1.), *[(pan(semis(s, i * .7), .7 * (-1) ** i), (18 + i if i < 6 else 24 + (i - 6) * .5) * h, .3 + .035 * i) for i in range(18)])
    return cut(sat(verb(mix((st(pad(y, d))[:N(d)], 0), (E(r_, np.linspace(0, 1, len(r_)) ** 2), d - len(r_) / SR, .6), (E(svf(ns(d), 250 * 40 ** u, 2, 'bp')[:N(d)], u ** 3), 0, .28)), .8, .1), 1.9), d)

@snd('Tuntuva Sana', 'Ideas May Be Felt with Sub Weight')
def _():
    x = w('G.felt'); t = 1.88; s = sine(eline(1.8, (0, 110), (.12, 48), (1, hz(29)))) * dec(1.8, 1.5) * ar(N(1.8), .004, .2); return verb(sat(mix((x, 0, .9), (semis(w('G.feltw'), -12), t, .6), (s, t + .05, .7)), 2.1), 2., .2, .6, 1.8)

@snd('Alitajunta', 'Whole Trip Granular Undertow Texture 8bar', 'loop', **H8)
def _():
    x = _x = talk._c['G']; d = 32 * H; g = np.zeros((N(d + 4 * H), 2))
    for i in range(32):
        s = (rng_(0, 11), rng_(17, 28), rng_(51.5, 71))[i % 3]; y = grains(x[N(s):N(s + .9)], H * 2.2, 40, (.05, .2), (-12, -12, -5, 0, 7), dens=lambda u: np.sin(np.pi * min(u * 1.2, 1)) + .08); a = N(i * H); y = y[:len(g) - a]; g[a:a + len(y)] += norm(y) * (.5 + .5 * (i % 8 == 0))
    return verb(chorus(sat(norm(hp(lp(g, 5200), 140)), 1.6), .3, .004, .012, .4), 3.4, .4, .5, 2.2)

# =============================================================== everybody, and the singers
SET = 1
ALL = ('R.lovew', 'A.moneyw', 'P.beatbig', 'G.mind', 'T.yeah', 'L.acidw', 'R.factsw', 'G.heardw', 'V.jungle', 'L.isnt', 'G.psych', 'S.must')

@snd('Vipusen Sanat', 'Love Beat Mind Trip Chant 2bar', 'loop', **H2)
def _(): return out(grv(h, ('R.lovew', 0, 1.), ('P.beatbig', 4, 1.1), ('G.mind', 8, 1., 0, 0, 3.8), ('G.trip', 12, 1.1), ('G.trip', 14, .55, .7, 0, .95), ('G.trip', 15, .5, -.7, 0, .95), ('R.lovew', 16, 1., -.3), ('P.beatbig', 19, .9, .3), ('G.mind', 22, 1., 0, 0, 2.8), ('G.trip', 25, .9, -.4), ('G.trip', 26.5, .8, .4, 3, 1.4), ('G.trip', 28, 1., 0, 5), ('P.beat', 30, .6, -.6, 0, 1), ('P.beat', 31, .6, .6, 0, 1)), wet=.15, room=.7)

@snd('Hiiden Sanat', 'Evil Acid Facts Mind Dark Chant 2bar', 'loop', **T2)
def _(): y = grv(q, ('P.evil', 2, 1., 0, -4, 3.8), ('L.acidw', 6, 1., 0, -4, 3.8), ('R.factsw', 10, 1., 0, -5), ('G.mind', 14, 1., 0, -5, 3.6), ('P.evil', 18, 1., -.2, -4, 3.8), ('R.factsw', 22, .8, .5, -5, 1.4), ('R.factsw', 23.5, .8, -.5, -5, 1.4), ('L.acidw', 26, 1., .2, -4, 2.8), ('G.mind', 29, 1., 0, -7, 2.8)); return out(mix((y, 0), (comb(y, hz(41) * np.ones(len(y)), .8), 0, .12)), 135, .24, 1.6, .16, 2.7, .6, .48)

@snd('Nurin Sykkeessa', 'Senses Inside Out in the Beat 4bar', 'loop', **H4)
def _(): return out(grv(h, ('P.beat1', 0, 1.), ('P.the2', 3, .7), ('P.beat2', 4, 1.), ('P.the_', 7, .7), ('P.beat', 8, 1.), ('G.turns', 20, 1., -.25), ('P.inthebeat', 32, 1., .25), ('P.beat', 35, .5, .7, 0, .95), ('P.beat', 36, .5, -.7, 0, .95), ('G.inside', 44, .95, -.25), ('P.inthebeat', 52, 1., .25), ('G.out', 56, .9, 0, 0, 1.8), ('P.beat', 58, .7, .5, 0, .95), ('G.out', 59.5, .8, -.5, 3, 1.4), ('P.beat', 61, .75, .5, 5, .95), ('G.out', 62, .8, -.5, 7, 1.4)))

@snd('Kuullaan', 'Must Be Heard Colors Heard Rhyme Hook 2bar', 'loop', **H2)
def _(): return out(grv(h, ('V.heard', 8, 1., -.35), ('V.heardw', 11, .5, -.7, 0, 1.6), ('G.heardw', 13, .7, .6, 0, 2.6), ('G.heard', 22, 1., .35), ('G.heardw', 25, .75, .5, 0, 1.6), ('V.heardw', 27, .75, -.5, 0, 1.6), ('G.heardw', 29, .75, .5, 3, 1.4), ('V.heardw', 30.5, .75, -.5, 3, 1.4)))

@snd('Suosion Syke', 'The Key to Popularity Is the Beat 4bar', 'loop', **H4)
def _(): return out(grv(h, ('T.key', 8, 1., -.2), ('P.the1', 14, .7), ('P.beat1', 16, 1.), ('P.the2', 19, .7), ('P.beat2', 20, 1.), ('P.the_', 23, .7), ('P.beat', 24, 1.), ('T.popw', 29, .5, .7, 0, 1.8), ('T.popw', 31, .45, -.7, 0, 1.5), ('T.key', 40, 1., .2), ('P.beatbig', 48, 1.1), ('T.yeah', 50, .8, -.4, 0, 2.6), ('P.beatbig', 53, 1.), ('T.yeah2', 55, .8, .4, 0, 2.6), ('P.beatbig', 58, 1.), ('T.yeah', 60, .9, 0, 3, 3.6)))

@snd('Rakkaus Ikuisuudessa', 'Love Is Wise Eternity in an Hour Vocoder Fm 4bar', 'loop', keyed=True, **H4)
def _():
    a = talkbox('R.love', (56, 60, 58, 60), (41, 53, 60, 63, 68), .58, 1.); b = talkbox('L.eternity', (60, 63, 65, 63, 60, 58), (37, 53, 56, 60, 68), .58, 1.); c = talkbox('R.lovew', (63,), (51, 58, 63, 67), .6, 1.); return dub(sat(seqw(16 * H, (a, 4 * h, 1.), (pan(fit(c, 2.4 * h).mean(1), .6), 20 * h, .5), (pan(fit(c, 2.4 * h).mean(1), -.6), 23 * h, .45), (b, 36 * h, 1.), (c, 54 * h, .8), (c, 58 * h, .7)), 1.7), H * .75, .46, 5, .26, 1.8, .38)

@snd('Rahaa Ei Ole', 'Oh Money of Course It Isnt It Isnt 2bar', 'loop', **T2)
def _(): return out(grv(q, ('A.money', 4, 1., -.3, -1), ('L.isnt1', 10, .95, .3, -2, 3), ('L.isnt2', 13, .95, .3, -2, 3), ('L.isnt', 16, 1., .3, -2, 4), ('A.moneyw', 21, .8, -.5, -1, 2.6), ('A.moneyw', 24, .8, -.5, -3, 1.9), ('L.isnt', 26, .7, .6, -4, 1.9), ('L.isnt', 28, .7, -.6, -5, 1.9), ('L.isnt', 30, .7, .6, -7, 1.9)), 135, drive=2.3, dark=.5)

@snd('Faktat ja Strutsi', 'What Are the Facts It Was an Ostrich')
def _(): return verb(sat(mix((w('R.facts'), 0, .95), (w('V.itwas'), 1.95, .9), (tape(w('V.ostrich'), .62, 1.5), 2.85, 1.), (semis(w('V.ostrichw'), -12), 3.05, .35)), 1.8), 1.8, .2, .5, 1.6)

@snd('Lyhyesti Rakkaus', 'In Short Love Is Wise')
def _(): return verb(echo(sat(mix((w('J.in_short'), 0, .95), (w('R.love'), .95, 1.)), 1.7), H * .75, .46, 6, .28, 400, 4000), 2.4, .24, .4, 1.6)

@snd('Uudet Aseet Viha', 'New Weapons Hatred Is Foolish 4bar', 'loop', **T4)
def _(): return dub(sat(grv(q, ('J.new', 6, .9, -.3), ('J.weapons', 8, 1., -.3), ('J.weapons', 13, .45, .7, 0, 1.6), ('J.weapons', 15, .4, -.7, 0, 1.6), ('R.hatred', 24, 1., .25, -2), ('J.new', 38, .9, -.3), ('J.weapons', 40, 1., -.3), ('R.foolish', 50, 1., .25, -2), ('R.foolish', 56, .8, -.3, -5, 3.6), ('R.foolish', 60, .75, .3, -7, 3.6)), 2.2), Q * .75, .45, 5, .24, 1.5, .55)

@snd('Ihmisen Mieli', 'Human Mind Human Life on This Planet Breakdown 8bar Fm', 'loop', keyed=True, **H8)
def _():
    p = pad_('R.lovew', 53, ((53, 60, 63), (56, 60, 63), (49, 56, 65), (51, 55, 58)), 8 * H, 4200); y = mix((p, 0, .4), (w('G.intomind'), 8 * h, 1.), (pan(w('G.humanmind'), -.5), 24 * h, .4), (w('R.human'), 38 * h, 1.), (w('G.humanmind'), 72 * h, .95), (w('R.live'), 88 * h, 1.), (pan(w('R.livetog'), .5), 116 * h, .4)); return dub(sat(y, 1.5), H * .75, .42, 6, .24, 3.2, .4)

@snd('Strutsin Paljastus', 'Suddenly Boundaries Dissolving an Ostrich Story 8bar', 'loop', **H8)
def _(): return dub(sat(grv(h, ('L.notice', 8, 1., -.2), ('G.bounds', 24, 1., .25), ('G.dissolve', 32, .45, -.7, -3, 4), ('V.something', 44, .9, -.3), ('V.creepw', 54, .95, -.3), ('V.creepw', 58, .4, .7, -3, 2.6), ('T.weirdw', 72, .95, .3), ('L.isnt1', 84, .85, -.5, 0, 3.6), ('L.isnt2', 88, .85, .5, 0, 3.6), ('L.isnt', 92, .9, 0), ('V.itwas', 100, .95, 0), ('V.ostrich', 108, 1.1, 0), ('V.ostrichw', 114, .5, .6, -3, 3.6), ('V.ostrichw', 118, .45, -.6, -5, 3.6)), 1.8), H * .75, .52, 7, .32, 2.2, .5)

@snd('Yhdessa Sykkeessa', 'Live Together in the Beat 4bar', 'loop', **H4)
def _(): return out(grv(h, ('R.livetog', 8, 1., -.2), ('P.inthebeat', 20, 1., .25), ('P.beat', 23, .5, .7, 0, .95), ('P.beat', 24, .45, -.7, 0, .95), ('R.livetog', 40, 1., -.2), ('T.allinw', 50, .9, .25), ('P.the_', 55, .7), ('P.beatbig', 56, 1.1), ('T.yeah', 58, .8, 0, 0, 2.6), ('P.beat', 61, .6, .5, 3, .95), ('P.beat', 62, .6, -.5, 5, .95), ('P.beat', 63, .6, .5, 7, .9)))

# ---- with the singers of riffs.py
@snd('Kaukomielen Syke', 'Joik Hook Answers the Beat Fm 2bar', 'loop', keyed=True, **H2)
def _(): return sat(over(joik('Kaukomieli', 2, 8 * H), out(grv(h, ('P.beat1', 4, 1.), ('P.beat2', 12, .95), ('P.beatbig', 20, 1.), ('P.beat', 27, .7, .5, 0, .95), ('P.beat', 28, .8, -.5, 0, .95), ('P.beat', 30, .8, 0, 3, .95)), room=.6, wet=.14), 8 * H, .4, .7), 1.4)

@snd('Vaka Vanha Nakee', 'Vaka Vanha Vainamoinen Sounds May Be Seen Fm 4bar', 'loop', keyed=True, **H4)
def _(): return sat(over(joik('Vakavanha', 2, 16 * H), dub(sat(grv(h, ('G.seenw', 25, .7, -.5), ('G.seen', 29, .95, 0), ('G.heard', 58, 1., 0), ('G.heardw', 62, .5, .6, 0, 1.6)), 1.7), H * .75, .42, 4, .22, 1.2), 16 * H, .62, .4), 1.4)

@snd('Kullervon Kohtalo', 'Dark Drone Chant with Voices Fm 4bar', 'loop', keyed=True, **T4)
def _(): return sat(over(joik('Kullervo_Laulu', 2, 16 * Q), dub(sat(grv(q, ('P.evil', 14, 1., 0, -4), ('L.neverknow', 32, .9, -.3, -3), ('R.hatred', 50, 1., .3, -4), ('P.lost', 60, .8, 0, -5)), 2.1), Q * .75, .5, 6, .3, 2., .6), 16 * Q, .34, .7), 1.6)

@snd('Sammon Voima', 'Forge Chant Incredibly Potent Fm 4bar', 'loop', keyed=True, **T4)
def _(): return sat(over(joik('Sammon_Taonta', 4, 16 * Q), out(grv(q, ('G.potent', 12, 1., -.2, -2), ('G.potentw', 18, .5, .7, -2, 1.8), ('G.drasticw', 28, .95, .3, -3), ('G.potent', 44, 1., -.2, -2), ('R.factsw', 54, .9, .3, -4), ('G.potentw', 58, .7, -.5, -4, 1.8), ('G.potentw', 60, .7, .5, -5, 1.8), ('G.potentw', 62, .7, 0, -7, 1.8)), 135, drive=2.3, dark=.5), 16 * Q, .32, .7), 1.6)

@snd('Ilmattaren Ikuisuus', 'Air Maiden Arp Eternity in an Hour Fm 4bar', 'loop', keyed=True, **H4)
def _(): return sat(over(joik('Ilmatar', 4, 16 * H), dub(sat(grv(h, ('L.eternity', 6, 1.), ('L.eternw', 24, .5, .6, 0, 4), ('L.wonder', 38, .95), ('L.fasc', 46, .7, -.5), ('L.eternw', 54, .9, 0)), 1.7), H * .75, .5, 6, .3, 2.2, .35), 16 * H, .5, .45), 1.35)

@snd('Kyllikin Rahat', 'Flirty Hook Oh Money of Course Fm 2bar', 'loop', keyed=True, **H2)
def _(): return sat(over(joik('Kyllikki', 2, 8 * H), out(grv(h, ('A.money', 6, 1.), ('A.moneyw', 14, .7, -.5, 0, 1.8), ('T.yeah', 18, .8, .4, 0, 3), ('A.moneyw', 24, .9, 0, 0, 2.6), ('A.moneyw', 27, .8, .4, 3, 1.4), ('A.moneyw', 28.5, .8, -.4, 5, 1.4), ('A.moneyw', 30, .8, .4, 7, 1.4)), wet=.16), 8 * H, .55), 1.4)

@snd('Karjankutsu Saarelta', 'Cattle Call Shouting Across the Lake Fm 4bar', 'loop', keyed=True, **H4)
def _(): return sat(over(joik('Karjankutsu', 2, 16 * H), dub(sat(grv(h, ('L.shouting', 26, 1., -.3), ('L.shoutw', 40, .5, .7, 0, 3), ('T.hey', 48, .8, .3), ('L.shouting', 58, .9, .3)), 1.8), H * .75, .5, 6, .32, 2.4, .4), 16 * H, .58, .35), 1.35)

@snd('Louhen Tuomio', 'Witch Queen the Evil It Isnt Fm 4bar', 'loop', keyed=True, **T4)
def _(): return sat(over(joik('Louhen_Kutsu', 2, 16 * Q), dub(sat(grv(q, ('P.evil', 16, 1., 0, -4), ('P.evil', 26, .5, .6, -7, 2.6), ('L.isnt1', 42, .9, -.3, -4, 3), ('L.isnt2', 45, .9, .3, -4, 3), ('L.isnt', 48, 1., 0, -4), ('V.jungle', 58, .85, 0, -4)), 2.1), Q * .75, .5, 6, .3, 1.8, .6), 16 * Q, .55), 1.7)

@snd('Pohjan Neidon Vastaus', 'Bright Maiden Hook Love Is Wise Fm 4bar', 'loop', keyed=True, **H4)
def _(): return sat(over(joik('Pohjan_Neito', 2, 16 * H), out(grv(h, ('R.lovew', 14, .7, -.4), ('R.love', 28, 1., 0), ('R.lovew', 44, .7, .4), ('T.something', 56, .95, 0), ('T.abouther', 60, .5, .5, 0, 2.6)), wet=.24, room=1.4), 16 * H, .5), 1.35)

# ---- grooves, textures, moves
def pots(bars, s, techno):
    """A drum part made of mouths."""
    k, sn, t, c, m = talk.kit(); b = 4 * s; o = [(sat(norm(k), 3 if techno else 1.7), i * b, .95) for i in range(4 * bars)] + [(pan(sn, .1), (4 + 8 * i) * s, .35 if techno else .6) for i in range(2 * bars)] + [(pan(t, .35), (2 + 4 * i) * s, .42) for i in range(4 * bars)]
    o += [(pan(t, .5 * (-1) ** i), i * s, .16) for i in range(16 * bars)] + [(pan(crush(semis(c, -5), 6, 9000) if techno else c, .7 * np.sin(x)), (16 * i + x + (0 if techno else .1)) * s, .35) for i in range(bars) for x in ((3, 6, 11, 14) if techno else (3, 7, 10))]; return o

@snd('Kansanjuhla', 'Whole Village Mouth Groove with Joik Fm 4bar', 'loop', keyed=True, **H4)
def _():
    o = pots(4, h, False)
    for b, ch in enumerate(((53, 60, 63, 68), (49, 56, 60, 63), (44, 56, 60, 67), (51, 58, 63, 67))):
        for x in (3, 6, 11, 14): z = talkbox('G.heardw', (ch[2],), ch, .9, 1.); z = z[max(0, N(hitp(z) - .02)):]; o.append((fit(z, 1.2 * h), (16 * b + x) * h, .3))
    y = out(grv(h, ('G.turns', 24, 1.), ('P.beatbig', 32, .9), ('T.yeah', 40, .8, .3, 0, 3), ('R.love', 56, .95), ('P.beat', 62, .7, .4, 0, .9), ('P.beat', 63, .7, -.4, 0, .9)), wet=.14, room=.5); return sat(mix((over(joik('Kaukomieli', 4, 16 * H), y, 16 * H, .42, .6), 0, .8), *o), 1.8)

@snd('Hiiden Paja', 'Mouth Techno Machine with Forge Chant Fm 4bar', 'loop', keyed=True, **T4)
def _():
    y = out(grv(q, ('R.facts', 14, 1., 0, -3), ('L.isnt', 24, .7, .5, -4, 2.8), ('G.drasticw', 40, .95, 0, -4), ('G.mind', 56, .95, 0, -5), ('G.mind', 60, .6, -.5, -7, 1.8), ('G.mind', 62, .6, .5, -8, 1.8)), 135, .16, .6, .1, 2.4, .5); return sat(mix((over(joik('Sammon_Taonta', 4, 16 * Q), y, 16 * Q, .5, .6), 0, .75), *pots(4, q, True)), 2.3)

@snd('Vokaalirumpu', 'Uh Hey Yeah Oh Tuned Percussion Fm 2bar', 'loop', keyed=True, **H2)
def _():
    P = (('V.uh1', 53), ('T.hey', 60), ('V.er3', 56), ('T.yeah2', 63), ('V.uh2', 58), ('A.moneyw', 60), ('T.yes', 65)); o = []
    for t, i, g in ((0, 0, 1), (2, 1, .7), (3, 2, .8), (5, 3, .8), (6, 0, .9), (8, 4, .9), (10, 5, .8), (11, 1, .7), (13, 6, .9), (14, 2, .7), (16, 0, 1), (18, 3, .8), (19, 4, .8), (21, 5, .8), (22, 0, .9), (24, 6, 1), (25, 1, .6), (27, 3, .8), (28, 2, .8), (30, 4, .8), (31, 5, .7)):
        k, m = P[i]; x = tune(k, m); s = max(0, N(hitp(x) - .02)); o.append((pan(fit(x[s:], 1.35 * h, .012), .65 * np.sin(2.3 * t)), (t + (.12 if t % 2 else 0)) * h, g))
    return out(mix(*o), wet=.18, room=.7)

@snd('Kylan Huuto', 'Heard Shouted by a Whole Village')
def _(): return verb(sat(mix((crowd('V.heardw', 8, .05), 0), (crowd('G.heardw', 8, .05), .02, .9), (crowd('T.yeah', 5, .05), .02, .5)), 2.2), 2.6, .32, .45, 2.1)

@snd('Kymmenen Haamua', 'Ten Voices Frozen Chord Pad Long Fm', keyed=True)
def _():
    d = 10.; o = []
    for i, (k, m) in enumerate((('R.lovew', 53), ('G.mind', 60), ('L.eternw', 56), ('T.yeah', 63), ('A.moneyw', 67), ('P.evil', 48), ('V.jungle', 60), ('S.real', 72), ('J.deep', 41), ('G.heardw', 65))):
        x = tune(k, m, 1.2); f = freeze(x[N(hitp(x) + .03):][:N(.16)], d, .3); p = .9 * np.sin(2.4 * i); a = .06 * i; o.append((E(f, line(d, (0, 0), (a + .1, 1), (.45 + a * .6, .7), (1, 0)) ** 1.3) * np.array([1 - max(0, p), 1 + min(0, p)]), 0, .45))
    return verb(chorus(sat(mix(*o), 1.5), .25, .004, .012, .5), 5., .42, .35, 2.6)

@snd('Suuri Nousu', 'Every Voice Climbing Build 8bar', 'to', **T8)
def _(): return build_(ALL, 128, q, 12, 8, .25)

@snd('Suuri Nousu Lyhyt', 'Every Voice Climbing Build 2bar', 'to', **H2)
def _(): return build_(ALL[:8], 32, h, 9, 4)

@snd('Ulos Ulos', 'Out Out Out Stutter Build 1bar', 'to', **HB)
def _(): return build_(('G.out',), 16, h, 10, 2)

@snd('Romahdus', 'Words Falling Down the Rapids 2bar', 'from', **H2)
def _():
    d = 8 * H; o = [(pan(lp(semis(tight(k, .5, .02), -1.6 * i), 12000 * .85 ** i), .8 * np.sin(1.7 * i)), .22 * i * (1 + .035 * i), .92 ** i) for i, k in enumerate(ALL)]; u = np.linspace(0, 1, N(d)); z = E(svf(ns(d), 10000 * .025 ** u, 1.4, 'bp')[:N(d)], (1 - u) ** 1.7); return verb(sat(mix(*o, (norm(z), 0, .3)), 1.9), 2.2, .24, .5, 1.8)

def slam(k, s=-5):
    """One word as an impact: the word, its octave below, a sub drop and a big room."""
    x = w(k); t = hitp(x); b = sine(eline(2., (0, 130), (.06, 58), (1, hz(29)))) * dec(2., 1.7) * ar(N(2.), .002, .2); return verb(sat(mix((x, 0, 1.), (semis(x, -12), 0, .55), (semis(x, s), .004, .4), (b, t, .85), (hp(ns(.5), 1500) * dec(.5, .3)[:, None], t, .12)), 2.4), 3.4, .3, .55, 2.4)
for nm, de, k in (('Sykeisku', 'Beat Word Impact', 'P.beatbig'), ('Happoisku', 'Acid Word Impact', 'L.acidw'), ('Mieli-isku', 'Mind Word Impact', 'G.mind'), ('Rakkausisku', 'Love Word Impact', 'R.lovew')): snd(nm, de)(lambda k=k: slam(k))

def fill(s, seed, K, techno=False):
    """One bar of cut-up words that ends on the next downbeat."""
    r = np.random.default_rng(seed); o = []; t = 0
    while t < 16: g = r.choice([1, 1, 2, 2, 3]) if t < 12 else 1; g = min(g, 16 - t); k = K[int(r.integers(len(K)))]; o.append((k, t, .7 + .3 * (t % 4 == 0), .7 * np.sin(2.1 * t), float(r.choice([-5, -2, 0, 0, 3, 5]) - 2 * techno), g * .95)); t += g
    d = 16 * s; return cut(sat(verb(mix(*[(x, max(0, a), g) for x, a, g in line_(s, *[(tight(k, .4, .012), *z) for k, *z in o])]), .5, .1), 2.4 if techno else 2.), d)
snd('Taytto Yksi', 'Cut Up Words Fill House 1bar', 'to', **HB)(lambda: fill(h, 3, ('P.beat', 'A.moneyw', 'T.yeah', 'G.out', 'V.uh1', 'G.es')))
snd('Taytto Kaksi', 'Cut Up Trip Fill House 1bar', 'to', **HB)(lambda: fill(h, 11, ('G.trip', 'G.mind', 'L.acidw', 'G.delic', 'G.el', 'G.dee')))
snd('Taytto Kolme', 'Cut Up Facts Fill Techno 1bar', 'to', **T1)(lambda: fill(q, 5, ('R.factsw', 'G.drasticw', 'L.isnt', 'P.beat', 'S.must', 'G.potentw'), True))

# =============================================================== words to play
SET = 2
def go(x):
    """Start 25 ms before the word speaks up, so that it answers the key at once."""
    a = np.abs(x) if x.ndim == 1 else np.abs(x).max(1); x = x[max(0, int(np.argmax(a > .3 * a.max())) - N(.025)):]; e = ar(len(x), .008, .01); return x * (e if x.ndim == 1 else e[:, None])
def word(add, fi, en, k):
    """One word sung on F three ways: short, held, and as a chord."""
    def chop(): x = tune(k, 53); s = max(0, N(hitp(x) - .09)); return verb(sat(fit(x[s:], .42, .05), 1.8), .5, .08, .4)
    def held(): x = go(tune(k, 53, 2.6)); return verb(chorus(sat(mix((x, 0, 1.), (pan(go(tune(k, 53, 2.6, 1.05)), .6), .014, .35), (pan(go(tune(k, 41, 2.6, .95)), -.4), .008, .22)), 1.6), .4, .002, .009, .35), 1.8, .2, .35, 1.5)
    def stab(): return verb(echo(sat(fit(go(talkbox(k, (53,), (41, 53, 60, 63, 68), .82, 1.1)), .75, .12), 1.9), H * .75, .4, 4, .16, 450, 4500), 1.3, .16, .35)
    fi = 'Soiva ' + fi; add(fi, en + ' Chop F', root=53)(chop); add(fi + ' Pitka', en + ' Held F', root=53)(held); add(fi + ' Sointu', en + ' Chord Stab Fm', root=53)(stab)
for fi, en, k in (('Rakkaus', 'Love', 'R.lovew'), ('Raha', 'Money', 'A.moneyw'), ('Happo', 'Acid', 'L.acidw'), ('Syke', 'Beat', 'P.beatbig'), ('Mieli', 'Mind', 'G.mind'), ('Joo', 'Yeah', 'T.yeah'), ('Kuultu', 'Heard', 'G.heardw'), ('Tunnettu', 'Felt', 'G.feltw'), ('Ulos', 'Out', 'G.out'), ('Varit', 'Colors', 'G.colors'), ('Aistit', 'Senses', 'G.senses'), ('Psyke', 'Psychedelic', 'G.psych'),
                  ('Ikuinen', 'Eternity', 'L.eternw'), ('Ihme', 'Wonderful', 'L.wonder'), ('Paha', 'Evil', 'P.evil'), ('Viidakko', 'Jungle', 'V.jungle'), ('Hei', 'Hey', 'T.hey'), ('Viisas', 'Wise', 'R.wise'), ('Yhdessa', 'Together', 'R.livetog'), ('Musiikki', 'Music', 'G.musicw')): word(snd, fi, en, k)


SRC = {**talk2.SRC, 'G': (8, 6400)}
def prep(a):
    k, p, top = a; dsp.reseed(7); return k, chops.clean(p) if k == 'J' else deep(talk.load(p), top) if k == 'G' else talk.clean(talk.load(p), top)
def job(a):
    i, key, o = a; reg, sets = CTX['reg'], CTX['sets']; r = reg[i]; n = sum(1 for z in reg[:i + 1] if z['set'] == r['set']) + r.get('after', 0); dsp.KEY = 0 if key is None else key - 5; dsp.reseed(zlib.crc32(r['name'].encode()))
    try: y = finish(r['fn'](), r['kind'], r.get('beats'), r.get('bpm'))
    except Exception: import traceback; return 'FAIL ' + r['name'] + traceback.format_exc()[-700:]
    b = f" {r['bpm']}bpm" if 'bpm' in r else ''; k = KEYS[5 if key is None else key]; de = r['desc'].replace(' Fm', f' {k}m'); f = f"{o}/{sets[r['set']]}/{n:02d} {r['name']} - {de}{b}.wav" if key is None else f"{o}/{key + 1:02d} {k} minor/{r['name']} - {de}{b}.wav"
    os.makedirs(os.path.dirname(f), exist_ok=True); write24(f, y); tag(f, r['root'] if 'root' in r else 53 + dsp.KEY if r.get('keyed') else None, SimpleNamespace(r=r, beats=r.get('beats'))); m = y.mean(1); z = 'bpm' in r and len(y) != round(r['beats'] * 60 / r['bpm'] * OUT)
    return f"{r['set']}.{n:02d} {k:2s} {r['name'][:22]:22s} {len(y) / OUT:5.2f}s peak {20 * np.log10(np.abs(y).max()):5.1f} crest {20 * np.log10(np.abs(y).max() / np.sqrt((y ** 2).mean())):5.1f} mono {20 * np.log10(np.sqrt((m ** 2).mean() / (y ** 2).mean())):5.1f}" + (' LENGTH' if z else '') + ('' if np.isfinite(y).all() else ' NAN')


CTX = {}
def run(argv, reg, sets, src):
    """argv: one recording per entry of src plus JFK in place 3, the output folder, then names to limit it to."""
    CTX.update(reg=reg, sets=sets); A = [a for a in argv if a != '--keys']; ks = '--keys' in argv; m = len(src) + 1
    with Pool(4) as p: c = dict(p.imap_unordered(prep, [(k, A[i], t) for k, (i, t) in {**src, 'J': (3, 0)}.items()]))
    chops._c['x'] = c.pop('J'); talk._c.update(c)
    J = [(i, k, A[m]) for i in range(len(reg)) if not ks or reg[i].get('keyed') for k in (range(12) if ks else (None,)) if len(A) < m + 2 or reg[i]['name'] in A[m + 1:]]
    with Pool(4) as p:
        for l in p.imap_unordered(job, J): print(l, flush=True)


if __name__ == '__main__': run(sys.argv[1:], REG, SETS, SRC)
