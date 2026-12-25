"""Words, chants and murmurs, performed with human.py."""
import numpy as np
import dsp
from dsp import *
from nature import *
from human import perform, mic
from recipes import snd, raw, cut, E, chop
from recipes2 import radio, atmos, chord, ns, scatter, H, Q, A


@snd('Lahemmas', 'Sultry Whispered Come Closer')
def _():
    """tule lähemmäs, yö on pitkä: low, slow and breathy, close to the ear"""
    k = dict(base=158, tune=(2, -.5, 5, 1, -2.5, 3.5, 0, 3, -2, -5), scale=.99, tilt=-1.6, speed=.82, vowel=1.15, last=1.8, glide=.038)
    v = perform('lahemmas', breath=.62, **k); dsp.reseed(5); w = perform('lahemmas', whisper=True, **k); n = min(len(v), len(w))
    return verb(mix((pan(v, 0), 0, .8), (pan(w, -.75), .013, .28), (pan(w, .75), .021, .28)), 1.7, .2, .4, 1.2, .03)

@snd('Kansa', 'Podium Speech in a Vast Hall')
def _():
    """me emme pelkää pimeää, me kuljemme sen läpi: an orator over a PA"""
    v = perform('kansa', base=148, tune=(-1, 6, 2, 8.5, 1, 6, 1, -1, -3, 0, 8, 4, 1, 6, -1, -5), scale=1.03, breath=.1, tilt=2.2, speed=.86, vowel=1.18, last=1.7, rough=.12)
    p = sat(bp(v, 260, 4600, 2) * 1.6, 1.8); return verb(echo(p, .235, .42, 4, .32, 350, 2600, False), 3.6, .32, .6, 2.6, .04)

@snd('Huuto', 'Frustrated Shout Overdriven')
def _():
    """minä en jaksa enää, antakaa minun olla"""
    v = perform('huuto', base=205, tune=(2, 0, 4, 7, 3, 8, 4, 6, 7.5, 5, 3, 5, 2, 3, -3), scale=1.06, breath=.2, tilt=3.4, speed=1.08, vowel=1.1, last=1.5, rough=.55, glide=.028)
    y = sat(bp(v, 230, 6500, 1) + .3 * v, 3); return verb(y, 1., .2, .4, 1.3, .012)

@snd('Noita', 'Witch Vox Chop')
def _():
    v = perform('noita', notes=(65, 68, 63, 65), scale=1.05, breath=.22, tilt=.8, speed=1.7, glide=.022, vib=.2, last=1.2); hi = perform('noita', notes=(77, 80, 75, 77), scale=1.12, breath=.4, speed=1.7, glide=.022, last=1.2)
    y = mix((v, 0), (pan(hi, .6), .012, .28), (pan(semis(v, -12)[:len(v)] * ar(len(v), .001, .05), -.4), 0, .3)); return verb(echo(sat(y, 1.6), H * .75, .5, 5, .35, 400, 4000), 1.8, .24, .4, 1.2)

@snd('Loitsu', 'Spell Whisper')
def _():
    """nouse routa, laula jää"""
    k = dict(base=170, whisper=True, tilt=1.2, speed=1.12); a = perform('loitsu', scale=1., **k); b = perform('loitsu', scale=.86, **k); c = perform('loitsu', scale=1.12, **k)
    return verb(mix((pan(a, 0), 0, .8), (pan(b, -.85), .03, .5), (pan(c, .85), .052, .45), (E(rev(cut(verb(a, 1.2, .7), 1.2)), np.linspace(0, 1, N(1.2)) ** 2), .35, .25)), 1.9, .28, .3, 1.4)

@snd('Joiku', 'Northern Chant F')
def _():
    """two singers an octave apart, over a body drone"""
    n = (53, 56, 60, 58, 56, 53, 51, 53); a = perform('joiku', notes=n, scale=.97, breath=.16, tilt=1.4, vowel=1.35, last=2.2, glide=.03, vib=.35); b = perform('joiku', notes=[m - 12 for m in n], scale=.9, breath=.25, tilt=1., vowel=1.35, last=2.2, glide=.035, vib=.2, rough=.2)
    d = len(a) / SR; dr = voice(hz(41), 'oa', d, .92, .1) * ar(N(d), .15, .4)[:N(d)]; return verb(sat(mix((pan(a, .15), 0, .8), (pan(b, -.3), .012, .6), (dr, 0, .28), (drum(hz(41), .5, .35, .4, .5), 0, .4)), 1.5), 2.2, .26, .5, 1.6)

@snd('Peikko', 'Troll Mutter')
def _():
    """kuka kolkuttaa minun oveani"""
    v = perform('mutina', base=62, spread=5, scale=.76, breath=.35, tilt=1.8, speed=1.05, rough=.45); s = np.sin(np.pi * phase(np.full(len(v), 62.)))
    return verb(wide(sat(mix((v, 0), (semis(v, -5)[:len(v)] * ar(len(v), .001, .05), .01, .35), (v * s, 0, .3)), 2), 9, .5), 1.2, .18, .6, 1.3)

@snd('Menninkainen', 'Goblin Giggle')
def _():
    v = perform('hihi', base=330, tune=(6, 8, 4, 6, 2, 3), scale=1.32, breath=.45, tilt=1., speed=1.5, glide=.02, last=1.6); b = perform('hihi', base=250, tune=(5, 7, 3, 5, 1, -2), scale=1.18, breath=.5, speed=1.32, glide=.02)
    return verb(mix((pan(v, -.35), 0), (pan(b, .55), .16, .6)), 1.1, .2, .3, 1.1)

@snd('Keiju', 'Fairy Syllable Sprinkle')
def _():
    v = perform('keiju', notes=(77, 80, 84, 80, 87, 84, 77, 75, 72, 77), scale=1.24, breath=.5, speed=1.25, glide=.02, vib=.15); o = []; k = N(H / 4); m = len(v) // k
    for i in range(22): j = dsp.rng.integers(m); o.append((pan(v[j * k:j * k + k] * ar(k, .004, .03), dsp.rng.uniform(-1, 1)), i * H / 8 * dsp.rng.choice([1, 1, 1.5]), dsp.rng.uniform(.25, 1)))
    return verb(mix(*o), 2.4, .4, .2, 1.4)

@snd('Sisu', 'Word Sisu Dark Command')
def _():
    v = perform('sisu', base=88, tune=(2, -4), scale=.88, breath=.3, tilt=1.2, speed=.85, last=1.5, rough=.2); w = perform('sisu', base=88, whisper=True, scale=.95, speed=.85, last=1.5)
    y = sat(mix((v, 0), (pan(w, .7), .015, .3), (pan(w, -.7), .024, .3), (semis(v, -12)[:len(v)] * ar(len(v), .001, .1), 0, .35)), 1.8); return verb(echo(y, H * .75, .45, 5, .3, 350, 3500), 1.6, .2, .5, 1.3)

@snd('Syvemmalle', 'Word Deeper')
def _():
    v = perform('syvemmalle', base=92, tune=(3, 1, -1, -5), scale=.9, breath=.38, tilt=-.4, speed=.72, last=1.7, glide=.07); u = np.linspace(0, 1, len(v)); d = warp(v, np.interp(u, (0, .5, 1), (1, .97, .62)))
    return verb(echo(wide(mix((d, 0), (semis(v, -12), 0, .3)), 14, .4), H, .45, 4, .3, 200, 2600), 2.6, .26, .6, 1.8)

@snd('Hiljaa', 'Word Hush')
def _():
    a = perform('hiljaa', base=180, whisper=True, speed=.8, last=1.8, tilt=1.); b = perform('hiljaa', base=172, tune=(2, -3), breath=.75, speed=.8, last=1.8, tilt=-1.); return verb(mix((pan(a, -.3), 0), (pan(b, .2), .006, .4)), 2.6, .3, .3, 1.5)

@snd('Tanssi', 'Word Dance House Vocal Fm')
def _():
    """lead with stacked harmonies, then the vocoder underneath"""
    o = [(pan(perform('tanssi', notes=n, scale=s, breath=b, tilt=1.4, vowel=1.2, last=2.2, glide=.03, vib=.3), p), t, g) for n, s, b, p, t, g in (((65, 68), 1., .2, 0, 0, 1), ((72, 72), 1.03, .4, -.7, .012, .42), ((60, 63), .97, .4, .7, .017, .42), ((77, 80), 1.06, .6, .3, .009, .2))]
    y = mix(*o); c = vocode(o[0][0].mean(1), chord((53, 60, 65, 68), len(y) / SR + .01, .14) + .1 * ns(len(y) / SR + .01), 26); return verb(echo(sat(mix((y, 0), (c, 0, .28)), 1.5), H * .75, .4, 5, .25, 450, 5000), 1.8, .22, .35, 1.3)

@snd('Valo', 'Word Light Stutter Halo Fm')
def _():
    k = dict(scale=1.02, breath=.4, vowel=1.2, last=2.6, glide=.03, vib=.35); y = mix(*[(pan(perform('valo', notes=n, **k), p), t, g) for n, p, t, g in (((68, 72), 0, 0, 1), ((72, 77), -.7, .01, .5), ((65, 68), .7, .016, .5), ((80, 84), .3, .02, .25))])
    s = H / 4; c = cut(y, s * .9, .001, .01); f = freeze(y[N(.3):N(.7)], 2.4, .3) * (np.hanning(N(2.4)) ** .8)[:, None]; return verb(echo(mix((c, 0, .6), (c, s, .75), (c, 2 * s, .9), (y, 3 * s), (f, 3 * s + .1, .3)), H * .75, .45, 5, .28, 500, 5000), 2.8, .32, .2, 1.6)

@snd('Yo_', 'Word Night Reversed Bloom')
def _():
    v = perform('yo', base=150, tune=(1, -3), breath=.5, scale=.98, speed=.6, last=1.5, tilt=-.5); y = verb(v, 2., .6, .4, 1.4); return mix((E(rev(y), np.linspace(0, 1, len(y)) ** 1.6), 0, .7), (verb(sat(v, 1.5), 2.8, .34, .5), len(y) / SR))

@snd('Pohjoinen', 'Radio Chatter Northern Station')
def _(): return verb(sat(radio(perform('radio', base=112, spread=5, breath=.12, tilt=1.5, speed=1.12), .7), 1.6), .5, .07, .5, .7)

@snd('Yhteys_Katkesi', 'Radio Chatter Connection Lost')
def _():
    y = st(radio(perform('loppu', base=126, spread=6, breath=.15, tilt=2., speed=1.08), 1.)); s = N(1.3); f = y[s:s + N(.07)]; o = [(y[:s] * ar(s, .001, .003)[:, None], 0)] + [(f * ar(len(f), .001, .003)[:, None], 1.3 + i * .07, .9 ** i) for i in range(9)]
    return verb(mix(*o, (raw('Hairio'), 1.93, .4)), .9, .14, .5, 1.)

@atmos('Vakijoukko', 'Crowd Murmur')
def _():
    d = A; r = dsp.rng; pool = []
    for nm, bs in (('lahemmas', 205), ('kansa', 118), ('huuto', 128), ('loitsu', 215), ('mutina', 105), ('radio', 122), ('loppu', 132), ('keiju', 225)):
        for _ in range(4): pool.append(perform(nm, base=bs * r.uniform(.85, 1.15), spread=r.uniform(3, 7), scale=r.uniform(.93, 1.08), breath=.2, tilt=r.uniform(-1, 1.5), speed=r.uniform(1., 1.35)))
    y = np.zeros((N(d + 6), 2))
    for _ in range(46):                      # talkers: place, distance, and a run of lines with pauses
        p = r.uniform(-1, 1); far = r.random(); t = r.random() * 2; b = r.integers(8) * 4
        while t < d:
            x = pool[r.integers(len(pool))] if r.random() < .3 else pool[b + r.integers(4)]; a = r.integers(0, len(x) // 2); x = x[a:]; x = x * ar(len(x), .03, .06); s = N(t); y[s:s + len(x)] += pan(lp(x, 6500 - 4800 * far, 1), p) * (1 - .8 * far); t += len(x) / SR + r.exponential(.5)
    return verb(norm(y), 1.8, .5, .5, 1.9)
