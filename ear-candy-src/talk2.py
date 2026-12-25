"""python3 talk2.py PREACHER VOICE_LESSON SPOT JFK LSD TEENS LOOKS RUSSELL OUTDIR [--keys]
Second batch of chops: a 1950s LSD interview, a 1950s school film on popularity, a 1967 street poll on looks and Bertrand
Russell's message to the future, then all the voices together. The recordings are not in this repository. Times are seconds into
each file. Russell's words are not cut into anything he did not say. --keys renders the tuned ones in all twelve minor keys."""
import sys, os, zlib
import numpy as np
from multiprocessing import Pool
import dsp, chops, talk
from dsp import *
from nature import *
from build import write24
from recipes import cut, E, raw
from recipes2 import chord, ns, radio, comb, gate
from chops import hitp, retune, seqw
from talk import H, Q, h, q, w, line_, grv, tight, dub, tape, crowd, rng_

talk.W.update(
 L=dict(ifyou=(5.66, 7.95), neverknow=(6.77, 7.95), sorry=(10.74, 12.5), acid=(30.96, 32.42), acidw=(31.76, 32.42), think=(33.12, 34.62), thinkw=(33.95, 34.62), eternity=(39.5, 41.72), eternw=(39.55, 40.42), hour=(41.24, 41.72), almost=(43.93, 44.75), impossible=(44.15, 44.75),
        onlysay=(48.6, 50.98), isnt3=(49.42, 50.98), isnt1=(49.42, 49.87), isnt2=(49.87, 50.33), isnt=(50.33, 50.98), whatitis=(52.5, 54.47), neverknew=(65.97, 69.2), never=(66.1, 66.58), death=(76.75, 78.6), fun=(80.38, 82.37), funw=(80.92, 81.42),
        colors=(86.96, 88.6), colorsw=(87.06, 87.56), beauties=(88.03, 88.6), designs=(88.7, 89.4), fasc=(96.48, 97.18), inter=(97.18, 97.74), myst=(97.74, 98.6), wonder=(98.6, 99.18), allfour=(96.48, 99.18), beginning=(101.38, 102.32), beginw=(101.77, 102.32),
        suddenly=(107.6, 108.04), notice=(107.6, 108.62), separations=(109.58, 111.32), sepw=(110.56, 111.32), island=(113.55, 114.57), shouting=(114.54, 116.16), shoutw=(114.54, 115.02)),
 T=dict(heyjerry=(0., .82), hey=(0., .32), ohyes=(3.84, 4.52), yes=(4.08, 4.52), swell=(6.6, 7.55), notwell=(9.84, 10.62), wish=(11.06, 11.8), something=(15.55, 16.5), somew=(15.8, 16.16), abouther=(16.14, 16.5), weird=(23.14, 24.95), weirdw=(23.2, 24.22), weird1=(23.2, 23.78), place=(24.33, 24.95),
        key=(28.17, 29.36), popw=(28.56, 29.36), welcome=(47.4, 49.2), miss=(74.55, 76.65), yeah=(76.84, 77.72), yeah2=(77.93, 78.72), youknow=(102., 103.56), everyw=(102.67, 103.18), dontyou=(103.17, 103.56), allin=(113.83, 115.66), allinw=(113.98, 114.73), vote=(83.2, 84.62), scandal=(100.47, 101.58), scanw=(100.64, 101.06)),
 A=dict(lookfor=(0., 1.5), money=(1.74, 2.76), moneyw=(1.98, 2.3), veryimp=(4.18, 5.42), important=(4.76, 5.42), gotmoney=(5.38, 6.24), mostimp=(6.2, 7.72), teeth=(9.78, 11.52), cleanteeth=(10.64, 11.52), kindness=(12.76, 13.98), kindw=(12.76, 13.32), looksdo=(18.62, 19.42), himself=(42.02, 44.1),
        humour=(46.5, 47.76), personality=(48.5, 49.72), depends=(65.13, 66.42), sometimes=(64.36, 65.1), whatmoney=(66.58, 67.62), notimp=(68.28, 69.5), marry=(70.62, 72.26), uglyman=(71.55, 72.26), ive=(72.86, 74.18), physique=(60.18, 60.8)),
 R=dict(facts=(27.42, 28.95), factsw=(28.46, 28.95), truth=(29.66, 32.18), never=(32.94, 35.3), neverw=(32.94, 33.32), believe=(37.5, 38.12), look=(44.86, 47.6), solely=(46.62, 47.6), love=(60.7, 62.66), lovew=(60.7, 61.28), wise=(61.72, 62.66), hatred=(63.32, 65.32), hatew=(63.38, 63.9), foolish=(64.44, 65.32),
        world=(66.64, 67.92), more=(69.06, 71.86), closely=(69.9, 70.78), interc=(70.74, 71.86), tolerate=(74.19, 76.52), only=(84.5, 86.8), live=(90.2, 93.56), livetog=(90.94, 92.02), notdie=(92.2, 93.56), learn=(93.98, 94.86), charity=(94.86, 96.06), tolerance=(96.58, 98.02), human=(103.42, 105.12), life=(103.86, 104.24), planet=(104.62, 105.12), vital=(100.38, 101.06)))
REG = []; SETS = ['17 Happomatka - Acid Trip', '18 Suosittu - Popularity', '19 Kauneus - Looks', '20 Viisaus - Wisdom', '21 Kaikki Puhuu Taas - Cross Talk 2']
HB = dict(beats=4, bpm=126); H2 = dict(beats=8, bpm=126); H4 = dict(beats=16, bpm=126); T1 = dict(beats=4, bpm=135); T2 = dict(beats=8, bpm=135); T4 = dict(beats=16, bpm=135)


def snd(name, desc, kind='shot', **k):
    """keyed=True: the sound is in F minor and can be moved."""
    def d(fn): REG.append(dict(name=name, desc=desc, kind=kind, fn=fn, set=SET, **k)); return fn
    return d
def dry(*rows):
    for nm, de, k in rows: snd(nm, de + ' dry')(lambda k=k: w(k))
def key_(notes, up=0): return [n + up + dsp.KEY for n in notes]
def step(m, n):
    """n steps up the F minor scale from m, so that harmonies never leave the key."""
    s = [12 * o + 5 + i for o in range(1, 9) for i in (0, 2, 3, 5, 7, 8, 10)]; return s[s.index(m) + n]
def sung(k, notes, hold, harm):
    """Harmony parts are (scale steps, gain, pan); 7 steps is an octave."""
    lead = key_(notes); x = w(k); return mix((retune(x, lead, hold), 0), *[(pan(retune(x, [step(m, n) + a - m for m, a in zip(notes, lead)], hold, 1.03), p), .012, g) for n, g, p in harm])
def talkbox(k, notes, *a, up=0, **b): return talk.talkbox(k, key_(notes, up), *a, **b)
def tune(k, note, hold=1., scale=1., up=0): return retune(w(k), key_([note], up), hold, scale)
def fit(x, d, r=.02): x = x[:N(d)]; e = ar(len(x), .002, r); return x * (e[:, None] if x.ndim == 2 else e)
def acid(steps, step, lo=260, hi=3200, qf=9.):
    """A squelching 303-style line: (note or None, accent, slide into the next) for every sixteenth."""
    n = N(step); f = np.zeros(n * len(steps)); a = np.zeros(len(f)); c = np.zeros(len(f)); last = 41.
    for i, (m, ac, sl) in enumerate(steps):
        m, v = (last, 0.) if m is None else (m, 1.); t = np.arange(n) / SR; f[i * n:(i + 1) * n] = hz(m); last = m; g = 1. if sl else np.clip((step * .62 - t) / .01, 0, 1); a[i * n:(i + 1) * n] = v * g * (.7 + .3 * ac); c[i * n:(i + 1) * n] = v * np.exp(-t / (.05 + .07 * ac)) * (.55 + .45 * ac)
    f = np.exp(lp(np.log(f) - np.log(f[0]), 28, 1)) * f[0]; return svf(saw(f), lo * (hi / lo) ** lp(c, 200, 1).clip(0, 1), qf) * lp(a, 120, 1)


# =============================================================== the acid trip
SET = 0
dry(('Ikuisuus', 'Eternity in an Hour', 'L.eternity'), ('Ei Se Ole', 'It Isnt It Isnt It Isnt', 'L.isnt3'), ('Voi Vain Sanoa', 'You Can Only Say It Isnt', 'L.onlysay'), ('Mita Se On', 'Trying to Tell People What It Is', 'L.whatitis'), ('Et Saa Tietaa', 'If You Cant See It Then Youll Just Never Know It', 'L.ifyou'), ('Saalin', 'I Feel Sorry for You', 'L.sorry'),
    ('Happo', 'Lysergic Acid', 'L.acid'), ('Mita Luulet', 'What Do You Think of It', 'L.think'), ('Melkein Mahdoton', 'Almost Impossible', 'L.almost'), ('Koko Elamassani', 'I Never Knew Anything Like That in the Whole of My Life', 'L.neverknew'), ('Kuin Kuolema', 'Thats What Death Is Going to Be Like', 'L.death'), ('Hauskaa Tulee', 'Oh What Fun It Will Be', 'L.fun'),
    ('Varit', 'The Colors and the Beauties', 'L.colors'), ('Kiehtova', 'Fascinating Interesting Mysterious Wonderful', 'L.allfour'), ('Vasta Alkua', 'Only the Beginning', 'L.beginning'), ('Yhtakkia Huomaat', 'Suddenly You Notice', 'L.notice'), ('Erillinen Saari', 'On a Separate Island', 'L.island'))

@snd('Ei Ei Ei', 'It Isnt Rolling Mantra 2bar', 'loop', **T2)
def _():
    K = ('L.isnt1', 'L.isnt2', 'L.isnt'); y = grv(q, *[(K[i % 3], 2 + 3 * i, 1. if i % 3 == 0 else .8, (0, -.55, .55)[i % 3], (-3, -3, -3, -5, -5, -3, 0, -3, -3, -5)[i], 2.7) for i in range(10)])
    return verb(echo(sat(mix((y, 0), (comb(y, hz(41) * np.ones(len(y)), .7), 0, .1)), 2.3), Q * .75, .38, 4, .18, 400, 3800), 1., .14, .55)

@snd('Ei Ole Nousu', 'It Isnt Build 4bar', 'to', **T4)
def _():
    K = [w(k) for k in ('L.isnt1', 'L.isnt2', 'L.isnt')]; o = []; d = 16 * Q; j = 0
    for bar, div in enumerate((4, 2, 1, .5)):
        for i in range(int(16 / div)):
            v = (bar * 16 + i * div) / 64; x = semis(K[j % 3], 12 * v ** 2 - 3); s = max(0, N(hitp(x) - .03)); o.append((pan(fit(x[s:], div * q * .95, .008), .75 * np.sin(j * 1.9) * v), (bar * 16 + i * div) * q, .3 + .7 * v)); j += 1
    y = mix(*o)[:N(d)]; L = len(y); u = np.linspace(0, 1, L); y = svf(y, 500 * 28 ** u, 1.2); z = E(svf(ns(L / SR), 400 * 25 ** u, 2., 'bp')[:L], u ** 2.4); return cut(sat(verb(mix((y, 0), (norm(z), 0, .22)), .9, .16), 2.2), d)

@snd('Happolinja', 'Lysergic Acid 303 Talkbox Fm 2bar', 'loop', keyed=True, **T2)
def _():
    p = [(41, 1, 0), (41, 0, 0), (53, 0, 1), (41, 0, 0), (None, 0, 0), (44, 1, 1), (41, 0, 0), (56, 0, 0), (41, 1, 0), (None, 0, 0), (51, 0, 1), (53, 1, 0), (41, 0, 0), (39, 0, 1), (41, 1, 0), (48, 0, 0)]; a = acid(p * 2, q)
    v = grv(q, ('L.acid', 6, 1.), ('L.acidw', 14, .9, 0, 0, 2), ('L.acid', 22, 1.), ('L.acidw', 28, .9, 0, 0, 1.5), ('L.acidw', 29.5, .9, 0, 0, 1.4), ('L.acidw', 31, .9, 0, 0, 1.)); L = len(a); v = st(pad(v, L / SR))[:L] + st(pad(v, 2 * L / SR))[L:2 * L]
    t = vocode(v.mean(1), sat(a, 3) + .05 * noise(L / SR), 30)[:L]; return verb(echo(sat(mix((norm(st(t)), 0, 1.), (st(a), 0, .2), (v, 0, .1)), 2.4), Q * .75, .4, 4, .16, 500, 4500), .8, .1, .45)

@snd('Mita Luulet Koukku', 'What Do You Think of It Vocoder Hook Fm 2bar', 'loop', keyed=True, **H2)
def _():
    a = talkbox('L.think', (53, 53, 56, 58, 60), (41, 53, 60, 63, 68), .72, 1.05); b = talkbox('L.thinkw', (60, 58), (44, 56, 60, 63, 67), .72, 1.); y = seqw(8 * H, (a, 8 * h, 1.), (b, 20 * h, .9), (pan(fit(b, 1.6 * h).mean(1), .6), 25 * h, .5), (pan(fit(b, 1.6 * h).mean(1), -.6), 28 * h, .45)); return verb(echo(sat(y, 1.8), H * .75, .42, 5, .22, 420, 4500), 1.2, .18, .4)

@snd('Ikuinen Tunti', 'Eternity Stretched to the Horizon')
def _():
    x = w('L.eternw'); s = stretch(x, 5.5, .22); s = E(chorus(mix((s, 0, .8), (semis(stretch(x, 11, .22), 12)[:N(5.5)], 0, .25), (semis(stretch(x, 2.8, .2), -12)[:N(5.5)], 0, .4)), .25, .004, .012, .5), line(5.5, (0, 0), (.1, 1), (.6, .7), (1, 0)) ** 1.3)
    return verb(sat(mix((x, 0, .95), (norm(s), .35, .6), (w('L.hour'), 5.2, .6)), 1.5), 4.5, .4, .4, 2.4)

@snd('Mika Riemu', 'Oh What Fun It Will Be Sung in Harmony Fm', keyed=True)
def _(): return verb(echo(sat(sung('L.fun', (60, 63, 65, 63, 60), 1.35, ((2, .45, -.7), (4, .45, .7), (-7, .4, 0))), 1.6), H * .75, .45, 5, .24, 450, 4500), 2.8, .32, .35, 1.7)

@snd('Tuonelan Kaiku', 'What Death Is Going to Be Like Dub Throw')
def _(): x = w('L.death'); return dub(sat(mix((semis(x, -3), 0), (semis(x, -15), .01, .4)), 2.), Q * .75, .66, 10, .5, 3.6, .65)

@snd('Varipyorre', 'Colors and Beauties Granular Kaleidoscope')
def _():
    x = np.concatenate([w('L.colors'), w('L.designs')]); d = 5.; g = grains(x, d, 700, (.03, .14), (0, 0, 7, 12, 12, 19), pos=lambda u: u, dens=lambda u: np.sin(np.pi * min(1, u * 1.1)) + .05, spread=1.); return verb(chorus(sat(mix((x, .1, .8), (norm(hp(g, 300)), .2, .55)), 1.6), .4, .004, .01, .4), 3.2, .36, .25, 1.9)

@snd('Nelja Ihmetta', 'Fascinating Interesting Mysterious Wonderful Climb 4bar', 'loop', **H4)
def _():
    y = grv(h, ('L.fasc', 4, .95, -.5, -3), ('L.fasc', 10, .45, .7, -3, 1.8), ('L.inter', 20, .95, .5, 0), ('L.inter', 26, .45, -.7, 0, 1.8), ('L.myst', 36, 1., -.3, 2), ('L.myst', 42, .45, .7, 2, 1.8), ('L.wonder', 52, 1.1, 0, 4), ('L.wonder', 56, .6, .6, 4, 1.8), ('L.wonder', 58, .5, -.6, 7, 1.8), ('L.wonder', 60, .5, .6, 9, 1.4), ('L.wonder', 61.5, .5, -.6, 12, 1.4), ('L.wonder', 63, .45, 0, 16, .9))
    return dub(sat(y, 1.8), H * .75, .52, 6, .3, 1.8, .4)

@snd('Alkusoitto', 'Only the Beginning Predrop 2bar', 'to', **H2)
def _():
    x = w('L.beginning'); s = tight('L.beginw', .12, .02); d = 8 * H; r = rev(verb(w('L.beginw'), 2.2, .85, .4, 2.))[-N(4 * H):]; o = [(x, 2 * h + .0, .95), (semis(x, -12), 2 * h, .3)] + [(pan(semis(s, i * .75), .7 * (-1) ** i), (16 + i if i < 8 else 24 + (i - 8) * .5) * h, .35 + .04 * i) for i in range(16)]
    y = mix(*o); y = st(pad(y, d))[:N(d)]; u = np.linspace(0, 1, N(d)); return cut(sat(verb(mix((y, 0), (E(r, np.linspace(0, 1, len(r)) ** 1.8), d - len(r) / SR, .6), (E(svf(ns(d), 250 * 40 ** u, 2, 'bp')[:N(d)], u ** 3), 0, .3)), .8, .1), 1.9), d)

@snd('Huuto Saarelta', 'Shouting Across to Somebody Else Far Echo')
def _(): x = w('L.shouting'); f = bp(x, 380, 3400, 2); return verb(sat(mix((x, 0, .9), *[(pan(lp(f, 3400 * .8 ** i), .85 * (-1) ** i), .62 * (i + 1) + .03 * i * i, .6 * .72 ** i) for i in range(6)]), 1.7), 4.2, .34, .5, 2.7, .05)

@snd('Eroavat Osat', 'Separations Pulled Apart')
def _():
    x = w('L.sepw'); n = 7; L = len(x) // n; o = [(w('L.separations')[:N(.98)], 0, .9)]; t = .98
    for r in range(4):
        for i in range(n): s = x[i * L:(i + 1) * L + N(.008)]; o.append((pan(semis(s * ar(len(s), .002, .008), -2 * r), (i / 3 - 1) * r / 3), t, .85 ** r)); t += L / SR * (1 + .55 * r)
    return verb(sat(mix(*o), 1.9), 2.2, .24, .45, 1.8)

# =============================================================== popularity
SET = 1
dry(('Hei Jerry', 'Hey Jerry', 'T.heyjerry'), ('Voi Kylla', 'Oh Yes', 'T.ohyes'), ('Mainio Tyyppi', 'Shes a Swell Kid', 'T.swell'), ('En Kovin Hyvin', 'Not Very Well', 'T.notwell'), ('Toivoisin', 'I Wish I Did', 'T.wish'), ('Jotain Hanessa', 'Theres Something About Her', 'T.something'), ('Kummajaiset', 'Weird Characters in This Place', 'T.weird'),
    ('Suosion Avain', 'The Key to Popularity', 'T.key'), ('Miss Suosio', 'Nothing Like Being Miss Popularity', 'T.miss'), ('Joo', 'Yeah', 'T.yeah'), ('Joo Joo', 'Yeah Second', 'T.yeah2'), ('Tunnet Kaikki', 'I Guess You Know Everybody Dont You', 'T.youknow'), ('Kaikki Mukana', 'Were All in on It One Way or Another', 'T.allin'), ('Ei Skandaalia', 'No Scandal About Her', 'T.scandal'), ('Tervetullut', 'Is She Welcome to Join This Group', 'T.welcome'))

@snd('Avainkoukku', 'The Key to Popularity House Hook 2bar', 'loop', **H2)
def _():
    y = grv(h, ('T.key', 6, 1.), ('T.popw', 12, .5, .7, 0, 1.6), ('T.popw', 14, .5, -.7, 0, 1.6), ('T.key', 22, 1.), ('T.popw', 26, .7, -.5, 3, 1.4), ('T.popw', 27.5, .7, .5, 3, 1.4), ('T.popw', 29, .7, -.5, 5, 1.4), ('T.popw', 30.5, .7, .5, 7, 1.4)); return verb(echo(sat(y, 1.9), H * .75, .38, 4, .18, 450, 4200), .8, .12, .4)

@snd('Joo Riffi', 'Yeah Sung Chop Riff Fm 2bar', 'loop', keyed=True, **H2)
def _():
    P = ((0, 60, 3, 1), (3, 63, 3, .9), (6, 65, 2, 1), (10, 63, 2, .85), (12, 60, 3, .95), (15, 58, 1, .7), (16, 60, 3, 1), (19, 63, 3, .9), (22, 67, 2, 1), (24, 65, 2, .9), (26, 63, 2, .9), (28, 60, 4, .95)); o = []
    for i, (t, m, l, g) in enumerate(P):
        k = 'T.yeah' if i % 3 else 'T.yeah2'; x = tune(k, m - 12, 1., 1.06); s = max(0, N(hitp(x) - .04)); o += [(pan(fit(x[s:], l * h * 1.02), .3 * (-1) ** i), t * h - 0, g), (pan(fit(tune(k, m - 5, 1., 1.1)[s:], l * h), -.7 * (-1) ** i), t * h + .008, g * .35)]
    return verb(echo(sat(mix(*o), 1.8), H * .75, .42, 5, .24, 450, 4500), 1.2, .2, .35)

@snd('Joo Huuto', 'Yeah Gym Hall Crowd')
def _(): return verb(sat(mix((crowd('T.yeah', 9, .06), 0), (crowd('T.yeah2', 9, .06), .01, .8)), 2.2), 2., .3, .45, 1.9)

@snd('Jotain Hanessa Filtteri', 'Something About Her Filter House 4bar Fm', 'loop', keyed=True, **H4)
def _():
    a = talkbox('T.something', (56, 58, 60, 63, 60), (53, 60, 63, 67, 72), .55, 1.); b = talkbox('T.something', (55, 56, 58, 60, 58), (49, 56, 60, 63, 68), .55, 1.); c = talkbox('T.abouther', (63, 60), (51, 58, 63, 67), .5, 1.1)
    y = seqw(16 * H, (a, 7 * h, 1.), (c, 13 * h, .6), (b, 23 * h, 1.), (c, 29 * h, .6), (a, 39 * h, 1.), (c, 44 * h, .7), (c, 47 * h, .5), (b, 55 * h, 1.), *[(pan(fit(c, 1.5 * h).mean(1), .6 * (-1) ** i), (58 + 1.5 * i) * h, .6) for i in range(4)]); L = N(16 * H); y = pad(y, 32 * H); y = y[:L] + y[L:2 * L]
    u = np.arange(L) / L; return verb(echo(svf(sat(y, 1.9), 900 * 9 ** (.5 - .5 * np.cos(2 * np.pi * u)) + 500, 1.6), H * .75, .4, 4, .2, 420, 5000), 1., .15, .4)

@snd('Kummajaisten Paikka', 'Weird Characters Warped Techno 2bar', 'loop', **T2)
def _():
    x = w('T.weirdw'); u = np.arange(len(x)) / SR; z = warp(pad(x, len(x) / SR * 1.05), 1 + .16 * np.sin(2 * np.pi * u * 3.1)); y = grv(q, ('T.weird1', 2, 1., 0, -5), (z, 6, 1., -.2), ('T.weird1', 13, .5, .8, -5, 1.4), ('T.weird1', 14.5, .45, -.8, -7, 1.4), ('T.weird1', 18, 1., 0, -5), ('T.place', 24, 1., .2, -3), ('T.place', 27, .5, -.7, -3, 1.4), ('T.place', 28.5, .45, .7, -5, 1.4), ('T.place', 30, .4, -.7, -7, 1.4)); return dub(sat(y, 2.3), Q * .75, .5, 6, .28, 1.6, .55)

@snd('Tunnetko Kaikki', 'You Know Everybody Dont You Bounce 4bar', 'loop', **H4)
def _():
    y = grv(h, ('T.youknow', 8, 1., -.2), ('T.dontyou', 16, .55, .7, 0, 1.8), ('T.dontyou', 18, .5, -.7, 0, 1.8), ('T.dontyou', 22, .5, .5, 3, 1.8), ('T.youknow', 40, 1., .2), ('T.everyw', 48, .8, -.4), ('T.everyw', 52, .8, .4), *[('T.everyw', 56 + 1.5 * i, .7, .6 * (-1) ** i, 2 * i, 1.4) for i in range(5)]); return verb(echo(sat(y, 1.8), H * .75, .42, 4, .22, 450, 4200), 1., .14, .4)

@snd('Skandaalin Nousu', 'Scandal Stutter Build 1bar', 'to', **HB)
def _():
    b = tight('T.scanw', .3, .02); t = [0, 3, 6] + [8 + i for i in range(4)] + [12 + i / 2 for i in range(8)]; o = [(pan(semis(b, 9 * (x / 16) ** 2)[:N(h * (2.7 if x < 8 else .95 if x < 12 else .48))], .7 * (-1) ** i), x * h, .35 + .65 * x / 16) for i, x in enumerate(t)]; y = pad(mix(*o), 4 * H)[:N(4 * H)]; L = len(y); u = np.linspace(0, 1, L); return cut(sat(verb(svf(y, 900 * 14 ** u, 1.1), .5, .1), 2.3), 4 * H)

@snd('Hei Hei', 'Hey Dub Throw')
def _(): return dub(sat(w('T.hey'), 2.), H * .75, .7, 11, .55, 2.6, .5)

@snd('Kaikki Mukana Luuppi', 'All in on It Rolling Call 2bar', 'loop', **T2)
def _():
    y = grv(q, ('T.allinw', 4, 1., 0, -2), ('T.allinw', 10, .75, -.6, -2, 3), ('T.allinw', 13, .7, .6, -2, 3), ('T.allin', 22, 1., 0, -2)); return verb(echo(sat(mix((y, 0), (semis(y.mean(1), -12)[:len(y)], 0, .25)), 2.3), Q * .75, .42, 5, .24, 400, 3800), 1.1, .16, .5)

@snd('Suosion Loppu', 'Miss Popularity Tape Stop')
def _(): return verb(sat(tape(w('T.miss'), .6, 2.9), 2.), 1.4, .18, .5)

# =============================================================== looks
SET = 2
dry(('Mita Etsit', 'What Do You Look for in a Man', 'A.lookfor'), ('Rahaa Tietysti', 'Oh Money of Course', 'A.money'), ('Hyvin Tarkeaa', 'Its Very Important', 'A.veryimp'), ('Kunhan On Rahaa', 'As Long as Hes Got Money', 'A.gotmoney'), ('Tarkein Asia', 'Thats the Most Important Thing There Is', 'A.mostimp'), ('Puhtaat Hampaat', 'As Long as He Has Clean Teeth', 'A.teeth'), ('Ystavallisyys', 'Kindness and Sincerity', 'A.kindness'),
    ('Ulkonako Auttaa', 'Looks Do Help', 'A.looksdo'), ('Itseensa Kaariytynyt', 'The Man Is Too Wrapped up in Himself', 'A.himself'), ('Huumorintaju', 'Good Sense of Humour', 'A.humour'), ('Luonne', 'Personality', 'A.personality'), ('Riippuu Miehesta', 'It All Depends on the Man', 'A.depends'), ('Joskus', 'Sometimes', 'A.sometimes'), ('Enta Raha', 'What About Money', 'A.whatmoney'), ('Ei Tarkeaa', 'Moneys Not Important', 'A.notimp'), ('Ruma Mies', 'Would You Marry an Ugly Man', 'A.marry'), ('Nain Yhden', 'Ive Married One', 'A.ive'))

@snd('Rahakoukku', 'Oh Money of Course House Hook 2bar', 'loop', **H2)
def _():
    y = grv(h, ('A.money', 4, 1.), ('A.moneyw', 10, .7, -.6, 0, 2), ('A.moneyw', 12, .8, .6, 0, 2), ('A.moneyw', 14, .7, -.6, 0, 2), ('A.moneyw', 18, .9, .3, 0, 3), ('A.moneyw', 21, .9, -.3, 0, 3), ('A.moneyw', 24, 1., 0, 3, 3), ('A.moneyw', 27, .8, .5, 3, 1.4), ('A.moneyw', 28.5, .8, -.5, 5, 1.4), ('A.moneyw', 30, .8, .5, 7, 1.8)); return verb(echo(sat(y, 2.), H * .75, .36, 4, .17, 450, 4500), .7, .12, .4)

@snd('Rahariffi', 'Money Talkbox Riff Fm 2bar', 'loop', keyed=True, **H2)
def _():
    o = [(pan(talkbox('A.moneyw', (m, m + s), (m - 12, m, m + 7, m + 12), .8, 1.1).mean(1), .3 * (-1) ** i), t * h, g) for i, (t, m, s, g) in enumerate(((0, 53, 0, 1), (3, 53, 3, .9), (6, 58, -2, 1), (10, 56, 0, .8), (12, 53, -2, .9), (16, 53, 0, 1), (19, 56, 2, .9), (22, 60, 0, 1), (24, 58, -2, .9), (27, 56, -3, .85), (30, 51, 2, .85)))]; return verb(echo(sat(seqw(8 * H, *o), 1.9), H * .75, .4, 5, .22, 450, 4800), 1.1, .16, .35)

@snd('Hampaiden Kiilto', 'Clean Teeth Sparkle')
def _():
    x = w('A.cleanteeth'); s = hp(x, 3000); z = mix(*[(pan(disperse(s[N(.05 * i):N(.05 * i) + N(.05)], 3 + .8 * i, .4), rng_(-.9, .9)), .62 + .07 * i, .8 ** i) for i in range(9)]); return verb(echo(sat(mix((x, 0), (norm(z), 0, .4), (raw('Tahti'), .62, .35)), 1.6), H * .5, .5, 5, .2, 900, 9000), 2.4, .3, .12, 1.7)

@snd('Ruma Mies Vastaa', 'Marry an Ugly Man Ive Married One 4bar', 'loop', **H4)
def _():
    y = grv(h, ('A.marry', 10, 1., -.35), ('A.uglyman', 18, .5, .7, 0, 3), ('A.uglyman', 22, .45, -.7, -2, 3), ('A.uglyman', 26, .4, .7, -4, 3), ('A.ive', 38, 1.1, .35), ('A.ive', 54, .9, .35), ('A.uglyman', 60, .6, -.5, 0, 1.8), ('A.uglyman', 62, .6, .5, 3, 1.8)); return verb(echo(sat(y, 1.8), H * .75, .42, 5, .24, 420, 4000), 1.1, .15, .45)

@snd('Mita Etsit Koukku', 'What Do You Look for in a Man Vocoder Fm 4bar', 'loop', keyed=True, **H4)
def _():
    a = talkbox('A.lookfor', (53, 56, 58, 60, 58), (53, 60, 63, 68), .68, 1.05); b = talkbox('A.lookfor', (53, 56, 58, 63, 60), (49, 56, 60, 63), .68, 1.05); c = talkbox('A.moneyw', (60, 58), (51, 58, 63, 67), .65, 1.3); y = seqw(16 * H, (a, 4 * h, 1.), (c, 20 * h, .9), (c, 23 * h, .6), (c, 26 * h, .7), (b, 36 * h, 1.), (c, 52 * h, .9), (c, 55 * h, .6), (c, 58 * h, .8), (c, 61 * h, .6)); return dub(sat(y, 1.8), H * .75, .45, 5, .24, 1.4, .4)

@snd('Kiertynyt Mies', 'Wrapped up in Himself Spiral')
def _():
    x = w('A.himself'); y = mix((x, 0)); d = 5.; o = [(pan(semis(x[N(.9):], -1.6 * i), .9 * np.sin(1.4 * i)), .9 + .42 * i, .8 ** i) for i in range(1, 8)]; z = mix((y, 0), *o); z = z + .3 * comb(z, 180 * 2 ** np.linspace(1.5, -2, len(z)), .82); return verb(sat(z, 1.9), 2., .24, .5, 1.7)

@snd('Riippuu Kaiku', 'It All Depends Dub Throw')
def _(): return dub(sat(w('A.depends'), 1.9), H * .75, .62, 9, .45, 2.4)

@snd('Rahan Nousu', 'Money Build 2bar', 'to', **H2)
def _():
    b = tight('A.moneyw', .3, .02); o = []; t = 0.; i = 0
    while t < 31.9: g = 4 if t < 8 else 2 if t < 16 else 1 if t < 24 else .5; v = t / 32; o.append((pan(semis(b, 12 * v ** 1.8)[:N(h * g * .95)], .7 * (-1) ** i * v), t * h, .35 + .65 * v)); t += g; i += 1
    y = pad(mix(*o), 8 * H)[:N(8 * H)]; u = np.linspace(0, 1, len(y)); z = E(svf(ns(8 * H), 500 * 18 ** u, 1.8, 'bp')[:len(y)], u ** 2.5); return cut(sat(verb(mix((svf(y, 700 * 20 ** u, 1.1), 0), (norm(z), 0, .2)), .7, .13), 2.2), 8 * H)

@snd('Tarkeaa Ei Tarkeaa', 'Very Important Not Important Techno 2bar', 'loop', **T2)
def _():
    y = grv(q, ('A.veryimp', 6, 1., -.4, -2), ('A.important', 12, .5, .7, -2, 1.8), ('A.important', 14, .45, -.7, -4, 1.8), ('A.notimp', 24, 1., .4, -2), ('A.important', 29, .5, -.7, -5, 1.4), ('A.important', 30.5, .45, .7, -7, 1.4)); return verb(echo(sat(y, 2.3), Q * .75, .42, 5, .24, 400, 3600), 1., .15, .5)

@snd('Luonteen Lauseke', 'Personality Robot Chant Fm', keyed=True)
def _(): return verb(echo(sat(talkbox('A.personality', (53, 56, 58, 60, 53), (41, 53, 56, 60, 63), .88, 1.15), 2.), H * .75, .48, 5, .26, 420, 4500), 1.8, .22, .4)

# =============================================================== wisdom
SET = 3
dry(('Rakkaus On Viisas', 'Love Is Wise', 'R.love'), ('Viha On Typeraa', 'Hatred Is Foolish', 'R.hatred'), ('Tosiasiat', 'What Are the Facts', 'R.facts'), ('Totuus', 'What Is the Truth That the Facts Bear Out', 'R.truth'), ('Ala Harhaudu', 'Never Let Yourself Be Diverted', 'R.never'), ('Katso Vain', 'But Look Only and Solely', 'R.look'), ('Tassa Maailmassa', 'In This World', 'R.world'), ('Yha Lahempana', 'More and More Closely Interconnected', 'R.more'),
    ('Sietakaa Toisianne', 'Learn to Tolerate Each Other', 'R.tolerate'), ('Yhdessa', 'If We Are to Live Together and Not Die Together', 'R.live'), ('Armeliaisuus', 'A Kind of Charity', 'R.charity'), ('Suvaitsevaisuus', 'A Kind of Tolerance', 'R.tolerance'), ('Ihmiselama', 'Human Life on This Planet', 'R.human'), ('Rakkaus', 'Love word', 'R.lovew'), ('Uskoa', 'Believe word', 'R.believe'))

@snd('Rakkauden Laulu', 'Love Is Wise Sung in Harmony Fm', keyed=True)
def _(): return verb(echo(sat(sung('R.love', (56, 60, 58, 53), 1.45, ((2, .4, -.7), (4, .45, .7), (7, .25, .2), (-7, .35, 0))), 1.6), H * .75, .45, 5, .25, 450, 5000), 3., .34, .3, 1.8)

@snd('Rakkaus Koukku', 'Love Is Wise Hatred Is Foolish Vocoder House 4bar Fm', 'loop', keyed=True, **H4)
def _():
    a = talkbox('R.love', (56, 60, 58, 60), (41, 53, 60, 63, 68), .6, 1.); b = talkbox('R.hatred', (60, 58, 56, 53), (44, 51, 56, 60, 67), .6, 1.); l = talkbox('R.lovew', (60,), (53, 60, 63, 68), .6, 1.); y = seqw(16 * H, (a, 4 * h, 1.), *[(pan(fit(l, 2.6 * h).mean(1), p), t * h, .5) for t, p in ((20, .6), (23, -.6), (26, .6))], (b, 36 * h, 1.), (l, 54 * h, .8), (l, 58 * h, .7)); return dub(sat(y, 1.7), H * .75, .45, 5, .24, 1.6, .38)

@snd('Rakkausriffi', 'Love Soul Chop Riff Fm 2bar', 'loop', keyed=True, **H2)
def _():
    o = []
    for i, (t, m, l, g) in enumerate(((0, 60, 3, 1), (3, 60, 3, .85), (6, 63, 4, 1), (11, 58, 2, .8), (13, 56, 3, .9), (16, 60, 3, 1), (19, 63, 3, .9), (22, 65, 4, 1), (26, 63, 2, .85), (28, 58, 4, .9))): x = tune('R.lovew', m, 1.1, 1.12, 12 if i % 5 == 2 else 0); o.append((pan(fit(x, l * h * 1.05), .25 * (-1) ** i), t * h, g))
    return verb(echo(sat(mix(*o), 1.8), H * .75, .45, 5, .27, 450, 5000), 1.4, .22, .3)

@snd('Faktakone', 'What Are the Facts Techno Interrogation 2bar', 'loop', **T2)
def _():
    y = grv(q, ('R.facts', 8, 1., 0, -2), ('R.factsw', 14, .55, .7, -2, 1.8), ('R.factsw', 18, .9, 0, -2, 3), ('R.factsw', 21, .9, 0, -2, 3), ('R.factsw', 24, 1., 0, -5, 3), ('R.factsw', 27, .7, -.6, -5, 1.4), ('R.factsw', 28.5, .7, .6, -5, 1.4), ('R.factsw', 30, .7, -.6, -7, 1.8)); return verb(echo(sat(mix((y, 0), (comb(y, hz(53) * np.ones(len(y)), .75), 0, .12)), 2.5), Q * .75, .4, 4, .2, 400, 3600), .9, .14, .55)

@snd('Faktanousu', 'Facts Stutter Build 1bar', 'to', **T1)
def _():
    b = tight('R.factsw', .3, .02); t = [0, 3, 6, 8, 9, 10, 11] + [12 + i / 2 for i in range(4)] + [14 + i / 4 for i in range(8)]; o = [(pan(semis(b, 10 * (x / 16) ** 2 - 2)[:N(q * (2.8 if x < 8 else .95 if x < 12 else .48 if x < 14 else .24))], .7 * (-1) ** i), x * q, .35 + .65 * x / 16) for i, x in enumerate(t)]; y = pad(mix(*o), 4 * Q)[:N(4 * Q)]; u = np.linspace(0, 1, len(y)); return cut(sat(verb(svf(y, 800 * 15 ** u, 1.1), .5, .1), 2.5), 4 * Q)

@snd('Yhdessa Elaen', 'Live Together Breakdown over Choir 8bar Fm', 'loop', keyed=True, beats=32, bpm=126)
def _():
    D = 32 * H; x = tune('R.livetog', 53, 1.4); i = N(hitp(x) + .05); s = x[i:i + N(.2)]; pd = []
    for b, ch in enumerate(((0, 7, 15), (-4, 8, 15), (3, 7, 15), (-2, 5, 14))):
        for n, m in enumerate(ch): f = freeze(semis(s, m), 8 * H + 1., .3); pd.append((E(f, line(8 * H + 1., (0, 0), (.14, 1), (.86, 1), (1, 0))) * np.array([1 - .35 * n, .3 + .35 * n]), b * 8 * H, .4))
    p = chorus(mix(*pd), .25, .004, .012, .5); p = lp(p, 5200); y = mix((norm(p), 0, .42), (w('R.world'), 6 * h, .9), (w('R.learn'), 32 * h, .9), (w('R.charity'), 40 * h, .9), (w('R.tolerance'), 56 * h, .9), (w('R.live'), 76 * h, 1.), (w('R.livetog'), 112 * h, .45)); return dub(sat(y, 1.5), H * .75, .4, 5, .2, 3., .4)

@snd('Planeetan Viesti', 'Human Life on This Planet Lost Transmission')
def _(): x = w('R.human'); r = radio(x, .6); return verb(sat(mix((r, 0, .9), (pan(lp(st(r).mean(1), 2200), .7), 1.9, .4), (pan(lp(st(r).mean(1), 1300), -.7), 2.6, .28), (st(raw('Usva')), 1.3, .22)), 1.6), 4., .32, .45, 2.4)

@snd('Suvaitsevaisuuden Kuoro', 'Tolerance Frozen Choir Fm', keyed=True)
def _():
    x = tune('R.tolerance', 53, 1.2); d = 5.; o = [(E(stretch(semis(x, m), d, .22), line(d, (0, 0), (.08, 1), (.6, .8), (1, 0))) * np.array([1 - max(0, p), 1 + min(0, p)]), .1, g) for m, p, g in ((0, 0, .8), (7, -.7, .55), (12, .7, .5), (15, -.3, .35), (19, .4, .25))]; return verb(chorus(sat(mix(*[(st(a), t, g) for a, t, g in o], (w('R.tolerance'), 0, 1.1)), 1.5), .3, .004, .012, .45), 4., .4, .35, 2.2)

@snd('Kudelma', 'More and More Interconnected Weave 4bar', 'loop', **T4)
def _():
    y = grv(q, ('R.more', 12, 1.), *[('R.interc', 24 + 6 * i, .55 + .05 * i, .75 * (-1) ** i, (0, -5, 0, 3)[i % 4], 5) for i in range(3)], *[('R.closely', 42 + 3 * i, .7, .75 * (-1) ** i, (0, 3)[i % 2], 2.8) for i in range(4)], *[(('R.interc', 'R.closely')[i % 2], 54 + 1.5 * i, .75, .8 * (-1) ** i, 2 * i - 3, 1.4) for i in range(6)]); return verb(echo(sat(y, 2.2), Q * .75, .45, 5, .26, 400, 4000), 1.3, .18, .5)

@snd('Vihan Murto', 'Hatred Is Foolish Shattering')
def _():
    x = w('R.hatred'); f = w('R.foolish'); s = sat(semis(x[:N(1.05)], -5) * 3, 3); r = dsp.rng; y = [(s, 0, .9), (f, 1.05, .9)] + [(pan(crush(semis(tight(f[N(r.uniform(.05, .5)):], .05, .02), r.uniform(-9, 9)), 5, 8000), r.uniform(-1, 1)), 1.45 + .045 * i * 1.06 ** i, .6 * .92 ** i) for i in range(22)]; return verb(sat(mix(*y), 2.), 2.2, .24, .4, 1.8)

@snd('Ala Koskaan', 'Never Dub Throw')
def _(): return dub(sat(w('R.neverw'), 1.9), Q * .75, .7, 11, .5, 3., .6)

# =============================================================== everybody
SET = 4
@snd('Nelja Sanaa', 'Love Money Acid Beat Chant 2bar', 'loop', **H2)
def _():
    y = grv(h, ('R.lovew', 0, 1., 0), ('A.moneyw', 4, 1., 0), ('L.acidw', 8, 1., 0, 0, 3.8), ('P.beatbig', 12, 1.1, 0), ('P.beat', 14, .5, .7, 0, 1), ('P.beat', 15, .5, -.7, 0, 1), ('R.lovew', 16, 1., -.3), ('R.lovew', 18, .6, .5, 0, 1.8), ('A.moneyw', 20, 1., .3), ('A.moneyw', 22, .6, -.5, 0, 1.8), ('L.acidw', 24, 1., 0, 0, 3), ('P.beatbig', 27, .9, .4), ('P.beatbig', 28, 1.1, 0), ('P.beat', 29.5, .6, -.6, 3, 1), ('P.beat', 30.5, .6, .6, 5, 1)); return verb(echo(sat(y, 2.), H * .75, .34, 4, .15, 450, 4200), .7, .12, .4)

@snd('Nelja Sanaa Pimea', 'Love Money Acid Beat Dark Techno 2bar', 'loop', **T2)
def _():
    y = grv(q, ('R.lovew', 2, 1., 0, -4), ('A.moneyw', 6, 1., 0, -7), ('L.acidw', 10, 1., 0, -4, 3.5), ('P.beatbig', 14, 1.1, 0, -4), ('R.lovew', 18, 1., 0, -4), ('A.moneyw', 21, .8, -.5, -7, 1.5), ('A.moneyw', 22.5, .8, .5, -7, 1.5), ('L.acidw', 26, 1., 0, -4, 1.5), ('L.acidw', 27.5, .7, .6, -4, 1.5), ('P.beatbig', 30, 1.1, 0, -5)); return dub(sat(mix((y, 0), (comb(y, hz(41) * np.ones(len(y)), .8), 0, .12)), 2.7), Q * .75, .5, 6, .26, 1.6, .6)

@snd('Nelja Sanaa Sointu', 'Love Money Acid Beat Talkbox Progression Fm 4bar', 'loop', keyed=True, **H4)
def _():
    o = []
    for b, (r_, ch) in enumerate(((0, (41, 53, 60, 63, 68)), (3, (37, 53, 56, 60, 68)), (-2, (44, 51, 56, 60, 67)), (2, (39, 51, 58, 63, 67)))):
        for i, k in enumerate(('R.lovew', 'A.moneyw', 'L.acidw', 'P.beatbig')): m = (60, 63, 58, 56)[i] if b % 2 == 0 else (60, 58, 56, 53)[i]; m = m if b < 3 else (58, 63, 58, 55)[i]; o.append((pan(fit(talkbox(k, (m,), ch, .72, 1.1), 3.9 * h).mean(1), (-.3, .3, 0, 0)[i]), (16 * b + 4 * i) * h, 1.))
        o.append((pan(fit(talkbox('P.beatbig', (60,), ch, .72, 1.), 1.5 * h).mean(1), .6), (16 * b + 14.5) * h, .55))
    return verb(echo(sat(seqw(16 * H, *o), 1.8), H * .75, .42, 5, .2, 450, 4800), 1.3, .18, .35)

@snd('Faktat Eivat Ole', 'What Are the Facts It Isnt It Isnt 4bar', 'loop', **T4)
def _():
    y = grv(q, ('R.facts', 8, 1., -.35, -2), ('L.isnt1', 16, .95, .35, -2, 4), ('L.isnt2', 20, .95, .35, -2, 4), ('L.isnt', 24, .95, .35, -2, 5), ('L.isnt', 29, .4, -.7, -2, 1.5), ('L.isnt', 30.5, .35, .7, -2, 1.5), ('R.facts', 40, 1., -.35, -2), *[(('L.isnt1', 'L.isnt2', 'L.isnt')[i % 3], 48 + 3 * i if i < 4 else 60 + 1.5 * (i - 4), .85, .5 * (-1) ** i, -2 - i, 2.7 if i < 4 else 1.4) for i in range(6)]); return dub(sat(y, 2.3), Q * .75, .46, 5, .24, 1.5, .55)

@snd('Rakkaus Sykkii', 'Love Is Wise the Beat the Beat 4bar', 'loop', **H4)
def _():
    B = lambda s: (('P.the1', s - 2, .7), ('P.beat1', s, 1.), ('P.the2', s + 3, .7), ('P.beat2', s + 4, 1.), ('P.the_', s + 7, .7), ('P.beat', s + 8, 1.)); y = grv(h, ('R.love', 4, 1., -.25), *B(16), ('P.beat', 27, .5, .7, 0, .9), ('P.beat', 28, .5, -.7, 0, .9), ('R.love', 36, 1., .25), *B(48), *[('P.beat', 58 + .75 * i, .5 + .05 * i, .6 * (-1) ** i, i, .7) for i in range(8)]); return verb(echo(sat(y, 1.8), H * .75, .4, 4, .2, 420, 4200), 1.1, .15, .4)

@snd('Ikuinen Syke', 'Eternity in an Hour in the Beat 4bar', 'loop', **H4)
def _():
    y = grv(h, ('L.eternity', 4, 1., -.3), ('P.inthebeat', 24, 1., .3), ('P.beat', 27, .5, .7, 0, 1), ('P.beat', 28, .45, -.7, 0, 1), ('L.eternw', 36, 1., -.3), ('L.eternw', 42, .5, .7, 3, 4), ('L.hour', 46, .8, 0), ('P.inthebeat', 52, .9, .3), ('P.inthebeat', 56, 1., .3), *[('P.beat', 58.5 + 1.5 * i, .6, .6 * (-1) ** i, 2 * i, 1.2) for i in range(4)]); return dub(sat(y, 1.8), H * .75, .45, 5, .25, 1.7, .4)

@snd('Mita Etsit Strutsi', 'What Do You Look for in a Man an Ostrich')
def _(): return verb(sat(mix((w('A.lookfor'), 0, .95), (tape(w('V.ostrich'), .62, 1.5), 1.75, 1.), (semis(w('V.ostrichw'), -12), 1.95, .35)), 1.8), 1.8, .2, .5, 1.6)

@snd('Mita Etsit Happo', 'What Do You Look for in a Man Lysergic Acid')
def _():
    x = w('L.acid'); return verb(mix((sat(w('A.lookfor'), 1.7), 0, .85), (dub(sat(mix((x, 0), (semis(x, -12), 0, .35)), 2.2), H * .75, .62, 9, .45, 2.4, .5), 1.72, 1.)), 1., .08, .4)

@snd('Mita Luulet Joo', 'What Do You Think of It Yeah Yeah 2bar', 'loop', **H2)
def _():
    y = grv(h, ('L.think', 8, 1., -.3), ('T.yeah', 14, .9, .3, 0, 3), ('T.yeah2', 17, .9, -.3, 0, 3), ('T.yeah', 20, 1., .3, 3, 3.5), ('A.veryimp', 27, .9, 0), ('T.yeah', 30, .6, .6, 5, 1.6)); return verb(echo(sat(y, 1.9), H * .75, .4, 4, .2, 420, 4200), 1., .14, .4)

@snd('Outojen Paikka', 'Suddenly Weird Only the Beginning Dark Story 8bar', 'loop', beats=32, bpm=135)
def _():
    y = grv(q, ('L.suddenly', 4, 1., 0, -3), ('L.suddenly', 10, .4, .7, -5, 3), ('T.weird', 22, .95, -.3, -4), ('T.place', 30, .4, .7, -6, 3), ('V.creepw', 42, .95, .3, -3), ('P.evil', 52, 1., 0, -4), ('L.isnt1', 66, .9, -.5, -4, 3.8), ('L.isnt2', 70, .9, .5, -4, 3.8), ('L.isnt', 74, .95, 0, -4), ('V.jungle', 86, .8, .4, -4), ('L.death', 100, .95, 0, -4), ('L.beginning', 118, 1.05, 0, -3), ('L.beginw', 123, .45, -.7, -5, 2), ('L.beginw', 125, .4, .7, -7, 2)); return dub(sat(y, 2.), Q * .75, .58, 8, .38, 2.6, .62)

@snd('Suusoitto', 'Uh Yeah Beat Mouth Riff Fm 1bar', 'loop', keyed=True, **HB)
def _():
    o = []
    for i, (k, t, l, m, g) in enumerate((('V.uh1', 0, 2, 53, 1), ('T.yeah', 2, 2, 60, .9), ('P.beat', 4, 1, 53, .9), ('V.er3', 5, 1, 56, .7), ('T.yeah2', 6, 2, 63, 1), ('V.uh2', 8, 2, 53, 1), ('A.moneyw', 10, 2, 58, .9), ('P.beat', 12, 1, 56, .9), ('T.yeah', 13, 2, 60, .9), ('V.uh4', 15, 1, 51, .7))): x = tune(k, m, 1., 1.); s = max(0, N(hitp(x) - .03)); o.append((pan(fit(x[s:], l * h * 1.02, .012), .55 * np.sin(2.1 * i)), t * h, g))
    return verb(echo(sat(mix(*o), 2.), H * .75, .36, 4, .18, 500, 4800), .8, .14, .4)

@snd('Suubileet', 'Whole Room Mouth Groove with Hook Fm 4bar', 'loop', keyed=True, **H4)
def _():
    k, s, t, c, m = talk.kit(); o = [(sat(norm(k), 1.7), i * H, .95) for i in range(16)] + [(pan(s, .1), (4 + 8 * i) * h, .6) for i in range(8)] + [(pan(t, .35), (2 + 4 * i) * h, .42) for i in range(16)] + [(pan(t, -.5), (2 * i + 1.12) * h, .16) for i in range(32)] + [(pan(c, .7 * np.sin(x)), (x + .1) * h, .35) for b in range(4) for x in (16 * b + 3, 16 * b + 7, 16 * b + 10)]
    for b, ch in enumerate(((53, 60, 63, 67), (49, 56, 60, 63), (51, 58, 60, 67), (51, 55, 58, 65))):
        for j, x in enumerate((2, 5, 10, 13)): z = talkbox('T.yeah', (ch[1],), ch, .92, 1.); z = z[max(0, N(hitp(z) - .02)):]; o.append((fit(z, 1.3 * h), (16 * b + x) * h, .34))
    H_ = line_(h, ('R.lovew', 0, .8), ('A.moneyw', 4, .8), ('L.acidw', 8, .8, 0, 0, 3.8), ('P.beatbig', 12, .85), ('T.key', 38, .8), ('P.beat1', 48, .8), ('P.beat2', 52, .8), ('P.beat', 56, .8), ('T.yeah', 60, .75, 0, 0, 3.5)); y = seqw(16 * H, *H_); return verb(sat(mix(*o, (echo(y, H * .75, .35, 3, .15, 450, 4000), 0, 1.)), 1.9), .7, .1, .4)

@snd('Joukkonousu', 'Everybody Talks Up Build 4bar', 'to', **H4)
def _():
    K = ('R.lovew', 'A.moneyw', 'L.acidw', 'T.yeah', 'L.isnt', 'P.beatbig', 'R.factsw', 'T.popw'); o = []; t = 0.; i = 0
    while t < 63.9: g = 4 if t < 16 else 2 if t < 36 else 1 if t < 52 else .5; v = t / 64; o.append((pan(semis(tight(K[i % 8], h * g * .95 + .001, .025), 10 * v ** 2), .75 * np.sin(1.7 * i) * v), t * h, .35 + .65 * v)); t += g; i += 1
    d = 16 * H; y = pad(mix(*o), d)[:N(d)]; u = np.linspace(0, 1, len(y)); z = E(svf(ns(d), 350 * 28 ** u, 1.8, 'bp')[:len(y)], u ** 2.5); return cut(sat(verb(mix((svf(y, 600 * 24 ** u, 1.1), 0), (norm(z), 0, .22)), .9, .15), 2.2), d)

@snd('Aaveiden Kuoro', 'Five Voices Frozen Chord Pad Fm', keyed=True)
def _():
    d = 6.; o = []
    for k, m, p in (('R.lovew', 53, -.5), ('L.eternw', 60, .5), ('T.yeah', 63, -.8), ('A.moneyw', 67, .8), ('P.evil', 48, 0)): x = tune(k, m, 1.2); o.append((E(freeze(x[N(hitp(x) + .03):][:N(.16)], d, .3), line(d, (0, 0), (.22, 1), (.6, .7), (1, 0)) ** 1.3) * np.array([1 - max(0, p), 1 + min(0, p)]), 0, .55))
    return verb(chorus(sat(mix(*o), 1.5), .3, .004, .012, .5), 4., .4, .35, 2.2)


KEYS = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']
SRC = dict(P=(0, 7200), V=(1, 5600), S=(2, 7600), L=(4, 6500), T=(5, 7000), A=(6, 6200), R=(7, 6000))
def prep(a): k, p, top = a; dsp.reseed(7); return k, talk.clean(talk.load(p), top)
def job(a):
    i, key, out = a; r = REG[i]; n = sum(1 for z in REG[:i + 1] if z['set'] == r['set']); dsp.KEY = 0 if key is None else key - 5; dsp.reseed(zlib.crc32(r['name'].encode()))
    try: y = finish(r['fn'](), r['kind'], r.get('beats'), r.get('bpm'))
    except Exception: import traceback; return 'FAIL ' + r['name'] + traceback.format_exc()[-600:]
    b = f" {r['bpm']}bpm" if 'bpm' in r else ''; k = KEYS[5 if key is None else key]; de = r['desc'].replace(' Fm', f' {k}m'); f = f"{out}/{SETS[r['set']]}/{n:02d} {r['name']} - {de}{b}.wav" if key is None else f"{out}/{key + 1:02d} {k} minor/{r['name']} - {de}{b}.wav"
    os.makedirs(os.path.dirname(f), exist_ok=True); write24(f, y); m = y.mean(1); z = 'bpm' in r and len(y) != round(r['beats'] * 60 / r['bpm'] * OUT)
    return f"{r['set']}.{n:02d} {k:2s} {r['name'][:20]:20s} {len(y) / OUT:5.2f}s peak {20 * np.log10(np.abs(y).max()):5.1f} crest {20 * np.log10(np.abs(y).max() / np.sqrt((y ** 2).mean())):5.1f} mono {20 * np.log10(np.sqrt((m ** 2).mean() / (y ** 2).mean())):5.1f} end {20 * np.log10(np.abs(y[-20:]).max() + 1e-9):6.1f}" + (' LENGTH' if z else '') + ('' if np.isfinite(y).all() else ' NAN')


if __name__ == '__main__':
    A = [a for a in sys.argv[1:] if a != '--keys']
    with Pool(4) as p: talk._c.update(p.imap_unordered(prep, [(k, A[i], t) for k, (i, t) in SRC.items()]))
    J = [(i, k, A[8]) for i in range(len(REG)) if '--keys' not in sys.argv or REG[i].get('keyed') for k in (range(12) if '--keys' in sys.argv else (None,)) if len(A) < 10 or REG[i]['name'] in A[9:]]
    with Pool(4) as p:
        for l in p.imap_unordered(job, J): print(l, flush=True)
