"""More sounds: builds, falls, impacts, transitions, long beds, voices and dub FX."""
import numpy as np
import dsp
from dsp import *
from nature import *
from recipes import snd, raw, cut, E, wood, seq, rnd, chop, REG

H, Q = 60 / 126, 60 / 135                    # one beat, house and techno


def u_(d): return np.linspace(0, 1, N(d))
def ns(d): return np.stack([noise(d), noise(d)], 1)
def gate(d, bpm, rates, depth=.6):
    """Tremolo locked to the beat: rates = [(fraction, pulses per beat), ...], stepping up as given."""
    u = u_(d); f = np.zeros(len(u))
    for a, r in rates: f[u >= a] = r
    p = np.cumsum(f * bpm / 60) / SR
    return lp(1 - depth * np.clip((p % 1) * 1.6 - .15, 0, 1), 60, 1)
def room(x, t=.8, m=.14): return verb(x, t, m, .5, 1.)
def comb(x, f, fb=.8):
    """Moving feedback comb: flanger at low f, tuned metal pipe at high f."""
    x = st(x); return np.stack([_comb(x[:, c].copy(), SR / (f * (1 + .004 * c)), fb) for c in (0, 1)], 1)
from numba import njit
@njit(cache=True)
def _comb(x, per, fb):
    y = np.zeros_like(x); l = 0.
    for i in range(len(x)):
        r = i - max(per[i], 4.); j = int(np.floor(r))
        v = 0. if j < 1 else y[j] * (1 - r + j) + y[j + 1] * (r - j)
        l += .45 * (v - l); y[i] = x[i] + fb * l
    return y
def chord(notes, d, det=.13, n=5): 
    o = 0
    for m in notes: o = o + supersaw(np.full(N(d), hz(m)), n, det)
    return norm(o)
def accel(d, n, p):
    """n onset times that crowd towards d."""
    return d * (np.arange(n) / n) ** p


# ===================================================================== RISERS
@snd('Kevattulva', 'Spring Flood Noise Rise 8bar', 'to', beats=32, bpm=126)
def _():
    d = 32 * H; u = u_(d); w = ns(d) * np.exp(.3 * wander(d, 14))[:, None]; f = eline(d, (0, 160), (.5, 900), (.85, 4200), (1, 11000))
    b = svf(w, f, 1.3) + .7 * svf(w, f * .8 * np.exp(.3 * wander(d, .8)), 7, 'bp'); dr = [(pan(bubble(np.exp(dsp.rng.uniform(5.8, 7.4)), dsp.rng.uniform(.03, .08), 2), dsp.rng.uniform(-1, 1)), t, .05 + .1 * t / d) for t in d * dsp.rng.random(170) ** .5 * .98]
    return hp(E(mix((norm(b), 0, .8), *dr), (.05 + .95 * u ** 1.7) * gate(d, 126, [(0, .25), (.5, 1), (.875, 2)], .45)), 60)

@snd('Revontulimyrsky', 'Aurora Chord Bloom Riser Fm 8bar', 'to', beats=32, bpm=126)
def _():
    d = 32 * H; u = u_(d); s = mix(*[(kantele(hz(m), 1.2, .8), 0, .5) for m in (53, 60, 65, 68, 72, 75)])[N(.03):N(.9)]
    y = mix((svf(freeze(s, d), eline(d, (0, 350), (1, 9000)), .9), 0, .7), (E(svf(freeze(semis(s, 12), d), eline(d, (0, 700), (1, 14000)), .9), u ** 1.5), 0, .6), (E(freeze(semis(s, 19), d), u ** 3), 0, .4))
    g = grains(semis(s, 12), d, 1500, (.05, .16), (0, 7, 12), dens=lambda v: .03 + v ** 2)[:N(d)]; sw = chord((53, 60, 65, 68), d); sw = svf(sw, eline(d, (0, 150), (.6, 700), (1, 6500)), 1.6)
    return hp(E(chorus(sat(mix((y, 0, .8), (norm(g), 0, .35), (E(sw, u ** 1.2), 0, .45)), 1.5), .3, .003, .01, .5), .03 + .97 * u ** 1.6), 90)

@snd('Kiihdytys', 'Wood Percussion Accelerator 4bar', 'to', beats=16, bpm=126)
def _():
    d = 16 * H; o = []; t = 0.
    for beat in range(16):
        k = 2 if beat < 4 else 3 if beat < 8 else 4 if beat < 12 else 6 if beat < 14 else 8
        for j in range(k):
            v = (beat + j / k) / 16; o.append((pan(wood(300 * 2 ** (v * 1.7) * dsp.rng.choice([1, 1.5]), .16, .05, .6 + v), .85 * np.sin(len(o) * 1.9)), (beat + j / k) * H, (.25 + .75 * v) * (1 if j == 0 else .6)))
    n = E(svf(ns(d), eline(d, (0, 500), (1, 8000)), 2, 'bp'), u_(d) ** 2.5); return cut(sat(mix((verb(mix(*o), .9, .22, .5), 0), (norm(n), 0, .22)), 1.6), d)

@snd('Yojuna', 'Night Train Accelerando 8bar', 'to', beats=32, bpm=135)
def _():
    d = 32 * Q; u = u_(d); o = []; r = eline(d, (0, 1.2), (1, 9)); p = np.cumsum(r) / SR; idx = np.where(np.diff(np.floor(p)) > 0)[0]
    for j, i in enumerate(idx):
        v = i / N(d); g = .3 + .7 * v
        for off, f, a in ((0, 145, 1), (.11 / r[i] * 1.2, 190, .7)): o.append((pan(sat(mix((drum(f * (1 + .4 * v), .16, .08, .6, .5), 0), (metal(620 * (1 + .5 * v), .16, .09, 12, 7, 3, .8), 0, .4)), 2).mean(1), .25 * (-1) ** j), i / SR + off, g * a))
    w = svf(ns(d), eline(d, (0, 350), (1, 5200)) * np.exp(.12 * wander(d, 3)), 3, 'bp'); h = sum(svf(ns(d), f * 2 ** (u * 1.0), 60, 'bp') for f in (hz(65), hz(68), hz(72)))
    return cut(hp(verb(mix(*o, (E(norm(w), u ** 1.8), 0, .5), (E(norm(h), u ** 2), 0, .4)), 1.2, .15, .5), 50), d)

@snd('Halytysnousu', 'Gated Supersaw Riser Fm 4bar', 'to', beats=16, bpm=135)
def _():
    d = 16 * Q; u = u_(d); f = 2 ** (12 * u ** 1.4 / 12); s = 0
    for m in (53, 60, 65, 68): s = s + supersaw(hz(m) * f, 7, .12 + .1)
    s = svf(norm(s), eline(d, (0, 260), (.7, 3000), (1, 12000)), 1.8 + u); n = svf(ns(d), eline(d, (0, 700), (1, 10000)), 1.5, 'bp')
    return hp(E(sat(mix((norm(s), 0, .8), (E(norm(n), u), 0, .3)), 2), (.06 + .94 * u ** 1.4) * gate(d, 135, [(0, 2), (.5, 4), (.875, 8)], .85)), 90)

@snd('Ukkosrintama', 'Dark Storm Front Riser 8bar', 'to', beats=32, bpm=135)
def _():
    d = 32 * Q; u = u_(d); r = ns(d) * np.exp(1.0 * wander(d, 7))[:, None]; f = eline(d, (0, 90), (.7, 600), (1, 3800)); y = svf(r, f, 1.1)
    g = freeze(raw('Ahtojaa')[N(.4):N(2.4)], d, .3); o = [(E(rev(cut(raw(n), 2.)), np.ones(N(2.)) if len(raw(n)) >= N(2.) else np.ones(len(raw(n)))), t * d, a) for n, t, a in (('Avanto', .25, .3), ('Ukkonen', .5, .35), ('Railo', .72, .4))]
    return cut(hp(E(sat(mix((norm(y), 0, .7), (E(svf(g, f * 3, 1.5), u), 0, .7), *o), 2.4), .02 + .98 * u ** 1.8), 45), d)

@snd('Suihkukone', 'Resonant Jet Flange Riser 4bar', 'to', beats=16, bpm=126)
def _():
    d = 16 * H; u = u_(d); x = svf(ns(d), eline(d, (0, 800), (1, 13000)), .8); y = comb(x * .3, eline(d, (0, 75), (.6, 380), (1, 1900)) * np.exp(.08 * wander(d, 2)), .93)
    return hp(E(sat(norm(y), 2.2), .03 + .97 * u ** 1.7), 100)

@snd('Hurmos', 'Ecstatic Choir Riser Fm 8bar', 'to', beats=32, bpm=126)
def _():
    d = 32 * H; u = u_(d); o = []
    for j, (m, p) in enumerate(((53, 0), (60, -.5), (65, .5), (68, -.8), (72, .8))):
        o.append((pan(voice(hz(m) * 2 ** ((.05 * j - .1 + 2 * np.clip((u - .75) * 4, 0, 1) ** 2) / 12), 'uuoaai', d, 1.1 + .04 * j), p), 0, .5))
    y = norm(mix(*o)); return hp(E(svf(mix((y, 0, .7), (freeze(y[N(d * .4):N(d * .7)], d), 0, .5), (E(norm(svf(ns(d), eline(d, (0, 1200), (1, 9000)), 1.2, 'bp')), u ** 2), 0, .3)), eline(d, (0, 500), (.6, 2500), (1, 15000)), .8), .02 + .98 * u ** 1.6), 90)

@snd('Jaalautta', 'Ice Laser Barrage Riser 4bar', 'to', beats=16, bpm=135)
def _():
    d = 16 * Q; o = []
    for i, t in enumerate(accel(d, 34, .55)):
        v = t / d; x = np.zeros(N(.01)); x[3] = 1; y = norm(bp(disperse(x, 7 - 5.5 * v, .2, 12000), 300 + 700 * v, 9000)); o.append((pan(lp(y, 1500 + 5000 * v, 1), .9 * np.sin(i * 2.3)), t, .25 + .75 * v))
    n = E(svf(ns(d), eline(d, (0, 300), (1, 7500)), 5, 'bp'), u_(d) ** 2); return cut(sat(mix((verb(mix(*o), 1.4, .3, .4, 1.4), 0), (norm(n), 0, .3)), 1.7), d)

@snd('Raivo', 'Distorted Resonance Scream 4bar', 'to', beats=16, bpm=135)
def _():
    d = 16 * Q; u = u_(d); p = phase(135 / 60 * 4, d); s = saw(hz(41) * 2 ** (np.interp(u, (0, .5, 1), (0, 3, 12)) / 12)); a = np.exp(-(p % 1) * (3.2 - 3 * u))
    y = svf(s, eline(d, (0, 180), (.6, 1100), (1, 5200)) * (1 + 1.5 * a), 7 + 5 * u); y = sat(y * a, 5); y = hp(svf(y, 7500., .8), 120)
    return cut(E(verb(chorus(y, .4, .002, .006, .4), .9, .18, .4), np.concatenate([.12 + .88 * u ** 1.2, np.ones(N(.9 * 1.15) - 1)])), d)

@snd('Pitka_Yo', 'Endless Polar Night Build 16bar', 'to', beats=64, bpm=126)
def _():
    d = 64 * H; u = u_(d); s = mix(*[(bowed(hz(m), 1.2, .5), 0, .5) for m in (41, 53, 60, 65)]); a = freeze(s, d, .35); b = freeze(cymbal(2.), d, .2); c = freeze(raw('Hohde')[N(.9):], d, .3)
    y = mix((svf(a, eline(d, (0, 180), (.6, 900), (1, 7000)), 1.4), 0, .8), (E(svf(b, eline(d, (0, 900), (1, 15000)), .9), u ** 2), 0, .45), (E(c, u ** 1.4), 0, .5))
    t = [(pan(wood(420 * 2 ** (i / 64), .1, .03, 1.), .7 * (-1) ** i), i * H, .02 + .16 * (i / 64) ** 2) for i in range(64)]; e = verb(mix(*t), 1.5, .5, .4)[:N(d)]
    return hp(E(mix((sat(y, 1.6), 0), (e, 0)), (.05 + .95 * u ** 1.8) * (gate(d, 126, [(0, .25), (.5, .5), (.75, 1), (.9375, 4)], .5))), 60)

@snd('Terasmyrsky', 'Steel Storm Build 16bar', 'to', beats=64, bpm=135)
def _():
    d = 64 * Q; u = u_(d); m = freeze(metal(180, 1.5, 1.2, 40, 20, 9, .8), d, .3); y = comb(m * .3, eline(d, (0, 55), (.7, 165), (1, 700)), .88); w = svf(ns(d), eline(d, (0, 200), (1, 9000)), 2, 'bp')
    h = seq(135, [('Vasara', i * 4 if i < 32 else 128 + (i - 32) * 2 if i < 64 else 192 + (i - 64), .05 + .3 * i / 128, (i * 5) % 12 - 5, .7 * np.sin(i), .16) for i in range(128)])
    return cut(hp(E(sat(mix((norm(y), 0, .8), (E(norm(w), u ** 1.6), 0, .45), (h, 0, 1.)), 2), .03 + .97 * u ** 1.5), 60), d)

@snd('Kuplinta', 'Boiling Bubble Riser 4bar', 'to', beats=16, bpm=126)
def _():
    d = 16 * H; o = []
    for t in accel(d, 260, .5):
        v = t / d; f = 220 * 2 ** (v * 2.6 + dsp.rng.normal(0, .25)); o.append((pan(bubble(f, max(.018, 22 / f), dsp.rng.uniform(.6, 2)), dsp.rng.uniform(-1, 1) * (.3 + .7 * v)), t, (.1 + .9 * v ** 1.4) * dsp.rng.uniform(.3, 1)))
    s = E(steam(d, u_(d) ** 2.5, eline(d, (0, 1500), (1, 9000)), .8, 1), np.ones(N(d))); return cut(sat(mix((verb(norm(mix(*o)), .8, .16, .5), 0), (norm(s), 0, .35)), 2), d)

@snd('Hurtta', 'Tremolo Bow Gliss Riser 8bar', 'to', beats=32, bpm=126)
def _():
    d = 32 * H; u = u_(d); tr = .45 + .55 * np.abs(np.sin(np.pi * phase(eline(d, (0, 6), (1, 15)) * np.exp(.08 * wander(d, 6))))); o = []
    for i, (a, b, p) in enumerate(((41, 53, 0), (48, 65, -.6), (53, 65.4, .6), (56, 77, -.9), (60, 76.6, .9))): o.append((pan(bowed(hz(a) * 2 ** ((b - a) * u ** 1.8 / 12), d, .6, .05) * np.roll(tr, i * 1700), p), 0, .5))
    return hp(E(sat(svf(verb(mix(*o), 1.4, .25, .4)[:N(d)], eline(d, (0, 700), (1, 14000)), .8), 1.8), .02 + .98 * u ** 1.5), 70)

@snd('Hakkelus', 'Granular Click Swarm 4bar', 'to', beats=16, bpm=135)
def _():
    d = 16 * Q; s = mix((raw('Rele'), 0), (raw('Risu'), .3), (raw('Kovakuoriainen'), .6), (raw('Heinasirkka'), .8), (raw('Jaapuikko'), 1.5)); u = u_(d)
    a = grains(s, d, 2600, (.005, .03), (-5, 0, 7, 12), dens=lambda v: .02 + v ** 2)[:N(d)]; b = comb(a * .4, eline(d, (0, 110), (1, 880)), .85); return cut(sat(E(mix((norm(a), 0, .7), (norm(b), 0, .6)), .15 + .85 * u ** 1.3), 2), d)

# ===================================================================== DOWNLIFTERS
@snd('Lumivyory', 'Avalanche Fall 4bar', 'from', beats=16, bpm=126)
def _():
    d = 16 * H; r = ns(d) * np.exp(.7 * wander(d, 10))[:, None]; e = eline(d, (0, 1), (.12, .75), (.5, .2), (1, .004)); y = svf(r, eline(d, (0, 7500), (.25, 1600), (1, 95)), .9)
    c = cloud(d, 900, 400, 6000, .005, 30, env=e, heavy=1.1); t = [(raw('Kivi'), dsp.rng.random() ** 1.6 * d * .55, dsp.rng.uniform(.08, .22)) for _ in range(9)]
    return verb(E(sat(mix((norm(y), 0, .8), (norm(E(c, e)), 0, .5), *t), 2.2)[:N(d)], e), 1.5, .2, .6, 1.6)

@snd('Syoksy', 'Supersaw Nosedive 2bar', 'from', beats=8, bpm=135)
def _():
    d = 8 * Q; u = u_(d); f = hz(65) * 2 ** (-(36 * u ** .7) / 12); y = supersaw(f, 7, .3) + .7 * supersaw(f * 1.4983, 5, .2); y = svf(norm(y), eline(d, (0, 9000), (.4, 1500), (1, 120)), 1.5); n = svf(ns(d), eline(d, (0, 12000), (1, 300)), 1.4, 'bp')
    return E(sat(verb(mix((y, 0, .8), (norm(n), 0, .4)), 1., .25, .5)[:N(d)], 2.2), eline(d, (0, 1), (.5, .4), (1, .01)))

@snd('Vajoaminen', 'Sinking Drone Fall 4bar', 'from', beats=16, bpm=126)
def _():
    d = 16 * H; u = u_(d); s = freeze(mix((raw('Tuonela')[:N(.35)], 0), (raw('Sumutorvi')[N(.1):N(.9)], 0, .7)), d * 1.05, .25); y = warp(s, 2 ** (-(17 * u ** 1.3) / 12))
    return E(chorus(sat(svf(y[:N(d)], eline(d, (0, 7000), (.3, 1300), (1, 130)), 1.2), 2), .5, .003, .01, .5), eline(d, (0, 1), (.6, .35), (1, .01)))

@snd('Hautaus', 'Slowed Choir Descent 4bar', 'from', beats=16, bpm=135)
def _():
    d = 16 * Q; u = u_(d); v = mix(*[(pan(voice(hz(m), 'aaoouu', d, 1.05), p), 0, .5) for m, p in ((65, 0), (68, -.7), (72, .7), (77, .2))]); y = warp(v, np.interp(u, (0, .15, 1), (1, .95, .33)))
    return verb(E(lp(sat(norm(y), 1.7), 7000), eline(d, (0, 1), (.6, .5), (1, .01)))[:N(d)], 2.4, .4, .5, 1.6)

@snd('Jarrutus', 'Train Brake Grind 2bar', 'from', beats=8, bpm=126)
def _():
    d = 8 * H; f = eline(d, (0, 1), (.7, .62), (1, .3)); o = []
    for c, p, g in ((2380, -.5, 1), (3160, .6, .7), (1190, .1, .8), (4720, -.2, .35)): o.append((pan(svf(noise(d), c * f * np.exp(.02 * wander(d, 30)), 90, 'bp') * np.exp(.8 * wander(d, 14)), p), 0, g))
    k = np.zeros((N(d), 2)); p = phase(eline(d, (0, 15), (1, 2.5))); i = np.where(np.diff(np.floor(p)) > 0)[0]; c = [(raw('Kettinki')[N(.5):N(.6)], j / SR, .3) for j in i]
    return verb(E(sat(mix((norm(mix(*o)), 0, .7), (norm(svf(ns(d), 1500 * f, .8, 'bp')), 0, .35), *c), 2)[:N(d)], eline(d, (0, 1), (.7, .5), (1, .02))), 1.6, .25, .5, 1.5)

@snd('Haihtuminen', 'Evaporating Steam Fall 2bar', 'from', beats=8, bpm=126)
def _():
    d = 8 * H; e = eline(d, (0, 1), (.08, .55), (1, .006)); y = steam(d, e, eline(d, (0, 10500), (.3, 5200), (1, 900)), .9, 1.2); z = E(freeze(raw('Halla'), d, .2), eline(d, (0, .8), (1, .01)))
    return verb(mix((norm(y), 0), (z, 0, .35), (raw('Loyly')[:N(.6)], 0, .3)), 1.4, .25, .3)

@snd('Helmisade', 'Falling Glass Beads 2bar', 'from', beats=8, bpm=135)
def _():
    d = 8 * Q; o = []; sc = (0, 3, 5, 7, 10)
    for i in range(48):
        v = i / 48; m = 101 - 36 * v; k = 53 + 12 * int((m - 53) // 12) + min(sc, key=lambda q: abs(q - (m - 53) % 12)); o.append((pan(bell(hz(k), .7, .5, 'glass', 2).mean(1), .9 * np.sin(i * 2.4)), v ** .85 * d * .9 + dsp.rng.uniform(0, .01), (1 - .6 * v) * dsp.rng.uniform(.4, 1)))
    return verb(E(mix(*o), np.ones(len(mix(*o)))), 2., .35, .3, 1.4)

@snd('Kaukana', 'Dissolving Breakdown Tail Fm 8bar', 'from', beats=32, bpm=126)
def _():
    d = 32 * H; h = mix((raw('Vainamoinen'), 0), (cymbal(3.), 0, .35), (raw('Ukkonen'), 0, .4)); y = freeze(raw('Vainamoinen')[N(.05):N(1.2)], d, .4); w = svf(ns(d), eline(d, (0, 9000), (.2, 2500), (1, 200)), 1, 'lp')
    e = eline(d, (0, .9), (.1, .55), (.6, .12), (1, .004)); return mix((verb(h, 3.4, .5, .4, 2.), 0, .9), (E(svf(chorus(y, .2, .004, .012, .6), eline(d, (0, 7000), (1, 350)), .9), e), 0, .8), (E(norm(w), e ** 1.4), 0, .3))

@snd('Laskeuma', 'Flanged Fallout 4bar', 'from', beats=16, bpm=135)
def _():
    d = 16 * Q; x = svf(ns(d), eline(d, (0, 14000), (1, 500)), .8); y = comb(x * .3, eline(d, (0, 2600), (.3, 700), (1, 48)), .93); return E(sat(norm(y), 2), eline(d, (0, 1), (.35, .5), (1, .006)))

@snd('Syvyys', 'Sub Dive with Debris 2bar', 'from', beats=8, bpm=126)
def _():
    d = 8 * H; s = sine(eline(d, (0, 240), (.12, 88), (.5, 48), (1, 27))); s = sat(s * eline(d, (0, 1), (.6, .55), (1, .01)), 2.4); e = eline(d, (0, 1), (.3, .2), (1, .003))
    return mix((s, 0, .8), (E(norm(cloud(d, 420, 500, 7000, .004, 24, env=e)), e), 0, .4), (verb(raw('Kivi'), 2.5, .5, .6, 1.8), 0, .5), (E(norm(svf(ns(d), eline(d, (0, 6000), (1, 200)), 1)), e), 0, .3))

@snd('Metallisade', 'Shattered Metal Fall 4bar', 'from', beats=16, bpm=135)
def _():
    d = 16 * Q; s = mix((raw('Kettinki'), 0), (raw('Vasara'), .2), (raw('Sahalaitos'), .9)); o = []
    for k in range(6): o.append((semis(grains(s, d / 6 * 1.3, 90, (.03, .16), (0, 5), dens=lambda v: 1.), 7 - 5 * k), k * d / 6 * .85, .85 ** k))
    return verb(E(mix(*o, (raw('Jaanmurtaja'), 0, .5)), np.ones(len(mix(*o, (raw('Jaanmurtaja'), 0, .5))))), 2.2, .35, .5, 1.5)

# ===================================================================== IMPACTS
def boom(d, f0, f1, t60, g=2.2, a=.001): return sat(sine(eline(d, (0, f0), (.05, f1 * 1.35), (.25, f1), (1, f1 * .96))) * dec(d, t60) * ar(N(d), a), g)

@snd('Karhu', 'Distorted Bear Slam F')
def _():
    d = 1.6; g = voice(eline(d, (0, 95), (1, 48)), 'aou', d, .62, .5) * dec(d, 1.); y = mix((boom(d, 190, hz(29), 1.2, 4), 0), (sat(g, 5), .012, .45), (hit(12, 100, 7000), 0, .8)); y = sat(norm(y), 5); return verb(svf(y, eline(len(y) / SR, (0, 9000), (.3, 2200), (1, 400)) if N(len(y) / SR) == len(y) else 5000., .8), 2., .22, .6, 1.5)

@snd('Kumu', 'Dull Felt Thud')
def _(): return verb(lp(sat(mix((drum(64, .6, .34, .6, .2), 0), (norm(lp(noise(.25) * dec(.25, .2), 420)), .002, .5)), 1.8), 1600, 1), 1.3, .3, .8, 1.6)

@snd('Kivi', 'Boulder Drop')
def _():
    o = [(drum(78, .4, .2, .9, .6), 0, 1), (wood(233, .2, .06, 1.), 0, .6)]
    for i in range(16): o.append((pan(wood(dsp.rng.uniform(350, 1700), .08, .025, 1.3), dsp.rng.uniform(-.8, .8)), .05 + dsp.rng.exponential(.16), .3 * dsp.rng.random()))
    return verb(sat(mix(*o, (norm(cloud(.5, 500, 400, 4500, .004, env=eline(.5, (0, 1), (1, .02)))), .01, .3)), 2.2), 1.5, .2, .65, 1.6)

@snd('Luola', 'Cave Boom Long Tail F')
def _():
    b = mix((boom(2.2, 120, hz(29), 1.8), 0), (raw('Kelo'), 0, .5), (raw('Kirves'), 0, .4)); return verb(b, 5.5, .6, .65, 3., .02)

@snd('Kilpi', 'Bronze Shield Clang no low')
def _():
    a = metal(530, 2.4, 2., 30, 9, 41, .8); b = metal(797, 2., 1.5, 22, 8, 42, .8); y = sat(mix((a, 0), (b, .003, .6), (cymbal(2., 1.6, 5), 0, .22), (hit(1.5, 1500, 14000), 0, .5)), 2); return verb(hp(y, 260, 3), 2.2, .25, .4, 1.5, locut=350)

@snd('Halkeama', 'Splitting Crack no low')
def _():
    c = mix(*[(pan(hit(dsp.rng.uniform(.6, 4), 700, 15000), dsp.rng.uniform(-.7, .7)), t, g) for t, g in ((0, 1), (.007, .7), (.019, .85), (.034, .5), (.062, .4), (.11, .25))]); y = mix((norm(c), 0), (raw('Risu'), .01, .4), (norm(cloud(.4, 500, 1500, 12000, .002, env=eline(.4, (0, 1), (1, .02)))), .01, .3))
    return verb(hp(sat(y, 2.5), 300, 3), 2.6, .34, .45, 2., locut=400)

@snd('Pato', 'Dam Burst')
def _():
    d = 2.6; w = svf(ns(d) * np.exp(.5 * wander(d, 18))[:, None], eline(d, (0, 9000), (.1, 2600), (1, 250)), .9); e = eline(d, (0, 1), (.1, .55), (1, .005)); return verb(mix((boom(1.3, 150, 46, 1.), 0, .8), (sat(E(norm(w), e), 2.2), 0, .7), (raw('Halkeama'), 0, .5), (raw('Kylma_Vesi'), .05, .3)), 2.2, .22, .55, 1.6)

@snd('Rautaovi', 'Iron Door Slam')
def _():
    m = metal(118, 2., 1.1, 44, 22, 61, .85); return verb(sat(mix((m, 0), (drum(72, .4, .25, 1., .6), 0, .9), (metal(410, .5, .25, 20, 9, 62, .8), .046, .5), (raw('Kettinki')[:N(.25)], .05, .18)), 2.6), 3.4, .32, .6, 2.2, .02)

@snd('Teurastamo', 'Clipped Industrial Hit')
def _():
    y = mix((boom(.5, 260, 55, .3, 5), 0), (metal(260, .5, .22, 30, 16, 71, .9), 0, .9), (hit(18, 200, 12000), 0, .8)); y = np.clip(norm(y) * 5, -1, 1); y = lp(y, 9500); g = cut(verb(y, 1.2, .5, .5, 1.4), .42, .0005, .03); return g   # gated room

# ===================================================================== REVERSES
@snd('Taputus', 'Reverse Clap Suck 1beat', 'to', beats=1, bpm=126)
def _():
    c = mix(*[(pan(bp(noise(.05), 750, 5200, 1) * dec(.05, .035 if i < 3 else .05), p), t, g) for i, (t, g, p) in enumerate(((0, .7, -.3), (.011, .8, .4), (.022, .7, -.5), (.031, 1, 0)))]); return rev(cut(verb(norm(c), .9, .6, .3, 1.1), H))

@snd('Symbaali', 'Reverse Cymbal 1bar', 'to', beats=4, bpm=126)
def _(): d = 4 * H; return E(rev(cut(cymbal(d, 2.2, 11), d)), .15 + .85 * u_(d) ** 1.2)

@snd('Pitka_Symbaali', 'Dark Reverse Cymbal 2bar', 'to', beats=8, bpm=135)
def _():
    d = 8 * Q; c = mix((cymbal(d, 4, 21, .4), 0), (semis(cymbal(d, 3, 22, .4), -9)[:N(d)], 0, .8)); return E(svf(rev(cut(c, d)), eline(d, (0, 700), (1, 12000)), .8), u_(d) ** 1.4)

@snd('Takaisin', 'Reverse Dub Stab 2beat Fm', 'to', beats=2, bpm=126)
def _():
    d = 2 * H; s = E(svf(chord((53, 60, 63, 67, 72), .4), eline(.4, (0, 4200), (1, 400)), 1.5), dec(.4, .35)); return rev(cut(verb(chorus(sat(s, 2), .6), 1.1, .6, .4, 1.3), d))

@snd('Kellonsoitto', 'Reverse Bell Halo 1bar F', 'to', beats=4, bpm=126)
def _(): return rev(cut(verb(mix((bell(hz(65), 2.4, 2., 'tube', 1.5), 0), (bell(hz(72), 2.4, 1.8, 'glass', 2), 0, .5), (bell(hz(80), 2, 1.4, 'glass', 2), 0, .3)), 2.2, .5, .3, 1.5), 4 * H))

@snd('Nielu', 'Vacuum Gulp 1beat', 'to', beats=1, bpm=135)
def _():
    d = Q; u = u_(d); x = ns(d); y = svf(x, eline(d, (0, 7000), (.8, 900), (1, 260)), 5, 'bp') + .6 * svf(x, eline(d, (0, 2600), (1, 180)), 8, 'bp'); return E(sat(norm(y), 2.5), u ** 2.2)

@snd('Teraspyorre', 'Reverse Steel Vortex 2bar', 'to', beats=8, bpm=135)
def _():
    d = 8 * Q; m = verb(mix((raw('Rautaovi'), 0), (raw('Kilpi'), 0, .7)), 2.5, .5, .4); m = np.concatenate([m, np.zeros((max(0, N(d) - len(m)), 2))]); y = rev(m[:N(d)]); a = np.sin(2 * np.pi * phase(eline(d, (0, .8), (1, 9)))) * .75; return y * np.stack([1 - np.maximum(a, 0), 1 + np.minimum(a, 0)], 1)

# ===================================================================== TRANSITIONS
def whoosh(d, pk, lo, hi, q=1.6, p0=-1., p1=1., pw=2.):
    v = u_(d); e = np.where(v < pk, (v / pk) ** pw, np.maximum(0, 1 - (v - pk) / (1 - pk)) ** pw); f = lo * (hi / lo) ** (np.where(v < pk, v / pk, (1 - (v - pk) / (1 - pk)) ** .8))
    n = noise(d) * np.exp(.25 * wander(d, 25)); y = norm(svf(n, f, q, 'bp') + .5 * svf(n, f * 2.1, q * 3, 'bp')) * e; return wide(pan(y, p0 + (p1 - p0) * v), 8, .4)

@snd('Viuhu', 'Fast Air Slice')
def _(): return room(mix((whoosh(.26, .6, 500, 8500, 1.8, -.9, .9, 2.5), 0), (whoosh(.18, .5, 1500, 14000, 3, .6, -.6), .07, .35)), .5, .14)

@snd('Suihkaus', 'Double Whoosh Left Right')
def _(): return room(sat(mix((whoosh(.34, .55, 300, 5200, 2, -1, .3), 0), (whoosh(.38, .5, 450, 8200, 2.4, 1, -.4), .2, .9)), 1.5), .9, .18)

@snd('Levyjarru', 'Drum Loop Tape Stop 2beat', 'from', beats=2, bpm=126)
def _():
    l = seq(126, [('Kirves', 0, 1, 0, 0, 0), ('Pakkanen', 2, .5, 0, .3, .2), ('Jaapuikko', 3, .5, 0, -.3, 0), ('Kelo', 4, .9, 0, 0, 0), ('Jaapuikko', 6, .5, 3, .3, 0), ('Kanto', 7, .8, 0, 0, 0), ('Kelo', 8, .8, 0, 0, 0)]); d = 2 * H; v = u_(d); return E(sat(warp(l, np.where(v < .2, 1, np.clip(1 - (v - .2) / .75, 0, 1) ** .8)), 2.2), np.clip((1 - v) / .1, 0, 1))

@snd('Siirtyma', 'Stepped Filter Noise Fill 1bar', 'to', beats=4, bpm=135)
def _():
    d = 4 * Q; p = phase(135 / 60 * 4, d); i = np.minimum(p.astype(int), 15); f = 300 * 2 ** (np.array([0, 2, 1, 3, 0, 2.5, 1.5, 3.5, .5, 3, 2, 4, 1, 3.5, 4, 4.7])[i]); g = np.array([1, .5, .8, .6, 1, .4, .9, .6, 1, .6, .8, .7, 1, .9, 1, 1])[i]
    y = svf(ns(d) + .5 * st(saw(np.full(N(d), hz(41)))), lp(f, 90, 1) + 60, 6, 'bp'); y = E(norm(y), g * np.exp(-(p % 1) * 2.4) * (.5 + .5 * u_(d))); return cut(verb(sat(y, 3), .6, .2, .4), d)

@snd('Rumpusatula', 'Shaman Tom Fill 1bar Fm', 'to', beats=4, bpm=126)
def _():
    o = [(pan(drum(hz(m), .5, .3, .5, .4), p), t * H / 4, g) for t, m, g, p in ((0, 53, .8, -.5), (1.5, 53, .5, -.5), (3, 48, .8, 0), (4, 51, .7, .5), (6, 46, .9, .2), (7, 46, .5, .2), (8, 53, .8, -.5), (9, 53, .4, -.5), (10, 48, .9, 0), (11, 48, .5, 0), (12, 44, 1, .4), (13, 44, .5, .4), (14, 41, 1, 0), (15, 41, .7, 0))]
    return cut(sat(verb(mix(*o), .8, .2, .6, 1.2), 1.8), 4 * H)

@snd('Haamu', 'Ghost Vox Fill 2beat', 'to', beats=2, bpm=126)
def _(): return cut(verb(chop(raw('Noita'), [(0, 1, 0, 0, -.5), (1, .5, 3, 0, .6), (1, .5, 3, 1, -.6), (0, 1, -5, 0, .3), (2, 1, 0, 1, 0), (0, .5, 7, 0, -.8), (0, .5, 7, 0, .8), (0, 1, 12, 1, 0), (0, 2, 0, 0, 0)], H / 4), .7, .2, .3), 2 * H)

@snd('Oikosulku', 'Short Circuit Burst 1beat', 'from', beats=1, bpm=135)
def _():
    m = raw('Muuntaja'); y = mix((chop(m, [(0, 1, 12, 0, -.7), (2, .5, 0, 0, .7), (5, 1, 7, 1, 0), (1, .5, 19, 0, -.5), (7, 1.5, -12, 0, .4)], .055), 0), (hit(4, 600, 14000), 0, .6)); return verb(sat(y, 3), .4, .14, .3)

@snd('Kelaus', 'Tape Rewind 1bar', 'to', beats=4, bpm=126)
def _():
    d = 4 * H; v = u_(d); s = rev(mix((raw('Vainamoinen'), 0, .6), (raw('Metsatyo'), 0, .8), (raw('Henkikulkue'), 1., .8), (raw('Kaiku'), 2.2, .6), (raw('Suotanssi'), 3.4, .8), (raw('Konehalli'), 5., .7)))
    y = warp(s, np.interp(v, (0, .12, .8, 1), (.6, 3.4, 5.2, 1.2)) * (1 + .03 * np.sin(2 * np.pi * 11 * T(d)))); y = bp(y[:N(d)], 220, 7500, 1); return cut(sat(norm(y) + hp(ns(d), 3000) * .02, 2.4), d, .01, .01)

@snd('Hyppy', 'Tension Leap 1beat', 'to', beats=1, bpm=126)
def _():
    d = H; u = u_(d); s = supersaw(hz(53) * 2 ** (24 * u ** 1.6 / 12), 7, .3); n = whoosh(d, .97, 500, 11000, 2, -.5, .5, 1.7); return cut(sat(mix((E(svf(norm(s), eline(d, (0, 400), (1, 11000)), 2), u ** 1.5), 0, .7), (n, 0, .5)), 2.2), d)

# ===================================================================== MORE ONE-SHOTS
def lpg(x, t60):
    """Low-pass gate: level and brightness fall together, as in west-coast modulars."""
    n = len(x); e = 10 ** (-3 * np.arange(n) / SR / t60) * ar(n, .0012, .01); return svf(x, 120 + 9000 * e ** 1.4, .9) * e ** .6

@snd('Terva', 'Woody Modular Pluck F')
def _():
    f = hz(65); e = dec(.7, .25); x = np.sin(2 * np.pi * phase(f * (1 + .02 * e), .7) if np.isscalar(f) and False else 2 * np.pi * phase(f * (1 + .02 * e)) + 3.2 * e * np.sin(2 * np.pi * phase(f * 1.414 * np.ones(N(.7))))); y = lpg(fold(x, 1 + 2.2 * e), .5)
    return verb(echo(mix((y, 0), (hit(.8, 400, 6000), 0, .1)), H * .75, .45, 5, .3, 300, 3500), 1.6, .24, .5, 1.3)

@snd('Marja', 'Modular Bongo Bleep Run')
def _():
    o = []
    for i, m in enumerate((72, 75, 65, 80, 77, 68)):
        e = dec(.3, .16); o.append((pan(lpg(fold(np.sin(2 * np.pi * phase(hz(m) * (1 + .25 * e ** 4)) + (1 + .4 * i) * e * np.sin(2 * np.pi * phase(np.full(N(.3), hz(m) * 2.76)))), 1.6), .22), .8 * np.sin(i * 2)), i * H / 6 * (1 + .05 * np.sin(i * 3)), .6 + .4 * (i % 2)))
    return verb(sat(mix(*o), 1.5), 1.1, .2, .4, 1.1)

@snd('Tahti', 'FM Starlight Ping C')
def _():
    d = 1.8; f = hz(84); o = []
    for s, p in ((-1, -.6), (1, .6)): o.append((pan(np.sin(2 * np.pi * phase(f * (1 + s * .0011), d) + 2.6 * dec(d, .22) * np.sin(2 * np.pi * phase(f * 3.53, d)) + 1.1 * dec(d, .7) * np.sin(2 * np.pi * phase(f * 1.0014, d))) * dec(d, 1.3), p), 0, .6))
    return verb(mix(*o, (hit(.4, 4000, 15000), 0, .12)), 2.4, .32, .25, 1.4)

@snd('Tulikarpanen', 'Laser Zap Ricochet')
def _():
    o = []
    for i, (t, p, g) in enumerate(((0, 0, 1), (.09, .7, .5), (.155, -.7, .35), (.2, .4, .2))):
        d = .16; f = 90 + (5200 - 700 * i) * np.exp(-T(d) / .017); y = np.sin(2 * np.pi * phase(f) + 1.4 * np.sin(2 * np.pi * phase(f * .5))) * dec(d, .13); o.append((pan(mix((norm(sat(y, 2)), 0), (hp(noise(.02), 3000) * dec(.02, .01), 0, .15)).mean(1), p), t, g))
    return verb(mix(*o), .9, .2, .3, 1)

@snd('Sahkokala', 'Electric Eel Zap')
def _():
    d = .3; f = eline(d, (0, 2400), (.3, 260), (1, 75)); y = pulse(f, .3) * (1 + .8 * np.sign(np.sin(2 * np.pi * phase(eline(d, (0, 190), (1, 45)))))); y = svf(y, f * 5 + 300, 5) * dec(d, .3); n = raw('Muuntaja')[:N(.12)]
    return room(wide(sat(mix((norm(y), 0), (n, 0, .25)), 3), 5, .6), .5, .14)

# ===================================================================== MORE LOOPS
@snd('Viive', 'Delayed Bleep Conversation 4bar', 'loop', beats=16, bpm=126)
def _():
    y = seq(126, [('Marja', 3, .5, 0, -.3, .24), ('Terva', 14, .6, 0, .2, .2), ('Terva', 27, .5, 7, -.4, .2), ('Tahti', 38, .22, 0, .4, .4), ('Marja', 46, .4, -5, .3, .16), ('Tulikarpanen', 55, .3, 0, 0, .12)]); return verb(echo(y, H * .75, .62, 9, .5, 350, 4200, True, 1.4, .001), 1.8, .2, .45, 1.3)

@snd('Tikitys', 'Hard Panned Clockwork 2bar', 'loop', beats=8, bpm=126)
def _():
    h = [('Kovakuoriainen', t, .55 if t % 4 == 2 else .28, (t * 7) % 5, .95 * (-1) ** (t // 3), .1) for t in (1, 2, 5, 6, 7, 10, 13, 14, 17, 18, 21, 23, 26, 29, 30, 31)]; return verb(seq(126, h + [('Rele', 11, .5, 0, -.8, 0), ('Rele', 27, .5, 4, .8, 0), ('Jaapuikko', 22, .3, 7, .9, 0)]), .5, .08, .3, .7)

@snd('Morse', 'Lost Signal Morse 4bar', 'loop', beats=16, bpm=135)
def _():
    o = []; s = Q / 4; t = 0      # K A A M O S
    for c in ('-.-', '.-', '.-', '--', '---', '...'):
        for k in c:
            L = (1 if k == '.' else 2) * s * .85; x = sine(np.full(N(L), 742.)) * ar(N(L), .003, .006); x = mix((sat(x + .15 * noise(L), 2.5), 0), (crush(x, 4, 5200), 0, .4)); o.append((bp(x, 450, 3200), t * s, .7)); t += 2 if k == '.' else 3
        t += 2
    y = mix(*o); d = 16 * Q; h = bed(bp(ns(d + 1), 500, 3500) * np.exp(1.2 * wander(d + 1, 5))[:, None], d); return mix((echo(y, Q * .75, .5, 6, .3, 500, 3000), 0, .8), (norm(h), 0, .1))

@snd('Katko', 'Stuttered Fragments 4bar', 'loop', beats=16, bpm=126)
def _():
    o = []; r = dsp.rng; src = [raw(n) for n in ('Noita', 'Vainamoinen', 'Tuonela', 'Muuntaja', 'Loitsu', 'Louhi')]
    for t, k, n, p in ((2, 0, 4, 0), (7, 1, 3, 0), (13, 3, 6, 5), (20, 4, 4, 0), (26, 2, 5, 0), (34, 0, 6, 3), (40, 5, 3, 0), (47, 1, 8, 7), (54, 4, 3, -5), (60, 0, 8, 12)):
        g = H / 4 / r.choice([2, 2, 3, 4]); x = cut(semis(src[k], p), g * .92, .001, .006)
        for i in range(n): o.append((x * np.array([1, .35] if i % 2 else [.35, 1]), t * H / 4 + i * g, .65 * (.55 + .45 * i / n)))
    return verb(sat(mix(*o), 1.6), .8, .12, .4)

@snd('Modulaari', 'Low Pass Gate Melody Fm 4bar', 'loop', beats=16, bpm=126)
def _():
    o = []; n = (53, 65, 60, 68, 63, 72, 65, 56, 75, 60, 68, 77)
    for i in range(64):
        if (i * 5) % 16 < 6:                 # euclidean-ish 6 in 16, melody of 12 drifting against it
            m = n[(i * 5 // 3) % 12]; a = .4 + .6 * abs(np.sin(i * 1.3)); e = dec(.4, .2); x = fold(np.sin(2 * np.pi * phase(np.full(N(.4), hz(m))) + 2 * a * e * np.sin(2 * np.pi * phase(np.full(N(.4), hz(m) * 1.5)))), 1 + 1.5 * a); o.append((pan(lpg(x, .18 + .3 * a), .7 * np.sin(i * .7)), (i + .1 * (i % 2)) * H / 4, a))
    return verb(echo(sat(mix(*o), 1.4), H * .75, .45, 5, .25, 300, 4000), 1.6, .18, .45, 1.2)

@snd('Polyrytmi', 'Metal Polyrhythm 5 7 11 8bar', 'loop', beats=32, bpm=135)
def _():
    h = []
    for n, k, off, p, pn, g, m in (('Vasara', 5, 2, 7, .7, .3, .14), ('Kauha', 7, 3, 0, -.7, .4, .2), ('Porokello', 11, 6, 0, .3, .28, .2), ('Kelo', 9, 4, 5, -.2, .5, .3)): h += [(n, t, g * (1 if (t // k) % 2 else .65), p, pn, m) for t in range(off, 128, k)]
    return verb(seq(135, h), 1.2, .16, .5, 1.3)

@snd('Lasihelmi', 'Glass Bead Drift Fm 8bar', 'loop', beats=32, bpm=126)
def _():
    o = [(pan(bell(hz(m), 1.6, 1.2, 'glass', 2).mean(1), p), t * H / 4, g) for t, m, p, g in ((0, 77, -.5, .8), (7, 84, .6, .5), (18, 80, .1, .6), (29, 87, -.8, .4), (38, 75, .7, .7), (47, 84, -.3, .4), (59, 72, .3, .7), (70, 77, -.6, .6), (77, 89, .8, .35), (90, 80, 0, .6), (101, 84, -.7, .5), (110, 75, .5, .6), (123, 92, -.2, .3))]
    return verb(echo(mix(*o), H * 1.5, .5, 5, .35, 500, 5000), 3., .35, .3, 1.7)

@snd('Varjo', 'Sparse Shadow FX 8bar', 'loop', beats=32, bpm=135)
def _():
    y = seq(135, [('Railo', 6, .5, 0, .4, 0), ('Peikko', 22, .35, 0, -.4, .35), ('Rihma', 35, .4, 0, 0, 0), ('Suokaasu', 51, .3, 0, .5, 0), ('Raitiovaunu', 62, .14, 0, -.5, 0), ('Tikka', 79, .35, 0, .6, 0), ('Magneetti', 86, .3, 0, 0, 0), ('Loitsu', 105, .35, 0, -.3, 0), ('Jaapuikko', 116, .4, 5, .7, 0), ('Hairio', 123, .35, 0, 0, 0)]); return verb(y, 2.2, .2, .55, 1.6)

# ===================================================================== ATMOSPHERES (30+ seconds, seamless)
A = 64 * H; AT = 64 * 60 / 135

def atmos(name, desc, bpm=126, beats=64): return snd(name, desc, 'loop', beats=beats, bpm=bpm)
def scatter(d, n, fn, g=(.1, 1)): return [(fn(), dsp.rng.random() * d, dsp.rng.uniform(*g)) for _ in range(n)]

@atmos('Tehdassali', 'Empty Factory Hall')
def _():
    d = A; e = d + 1.5; hum = sum(svf(ns(e), f, 70, 'bp') * a for f, a in ((49, 1), (98, 1), (147, .5), (196, .4), (392, .16))); air = svf(ns(e), 420 * np.exp(.4 * wander(e, .4)), .6, 'bp')
    b = bed(mix((norm(hum), 0, .45), (norm(air), 0, .5)), d); names = ('Rautaovi', 'Kettinki', 'Vasara', 'Rele', 'Kilpi'); ev = [(lp(semis(raw(dsp.rng.choice(names)), dsp.rng.choice([-7, -3, 0])), 2200) * np.array([dsp.rng.uniform(.3, 1), dsp.rng.uniform(.3, 1)]), t, dsp.rng.uniform(.08, .3)) for t in d * (np.arange(11) + dsp.rng.random(11)) / 11]
    return mix((b, 0), (verb(mix(*ev), 5, .8, .6, 3.), 0, .9))

@atmos('Pimea', 'Dark Drone F')
def _():
    d = A; e = d + 2; s = mix((bowed(hz(41), 1.5, .5), 0), (bowed(hz(48), 1.5, .5), 0, .5), (metal(hz(29), 1.5, 2, 30, 14, 5), 0, .7)); a = freeze(s, e, .5); t = T(e)
    sub = sine(np.full(N(e), hz(29))) * (.7 + .3 * wander(e, .3)); y = svf(a, 420 * np.exp(1. * wander(e, .35)), 1.8); z = svf(freeze(raw('Ahtojaa')[N(.3):N(2.4)], e, .4), 900 * np.exp(.7 * wander(e, .3)), 3, 'bp')
    return bed(sat(mix((norm(y), 0, .8), (st(sub), 0, .35), (E(norm(z), .5 + .5 * wander(e, .4)), 0, .3)), 1.7), d)

@atmos('Vinyyli', 'Worn Vinyl Surface')
def _():
    d = A; T_ = 1.8; e = d + 1; n = bp(ns(e), 90, 6000, 1); r = lp(ns(e), 70) ; o = [(norm(cloud(d, 34, 900, 9000, .0018, 40, heavy=1.05)), 0, .8), (norm(cloud(d, 260, 2500, 14000, .0007, 40, heavy=1.8)), 0, .22)]
    c = norm(cloud(.05, 80, 500, 4000, .004, 6)); per = d / round(d / T_); o += [(c, k * per + .3, .35 + .15 * np.sin(k)) for k in range(round(d / T_))]    # one scratch, once per revolution
    return mix((bed(mix((norm(n), 0, .07), (norm(r), 0, .12)), d), 0), *o)

@atmos('C_Kasetti', 'Wobbly Tape Hiss with Ghost Chord Fm')
def _():
    d = A; e = d + 2; h = hp(ns(e), 1800, 1) * (1 + .15 * wander(e, 3))[:, None]; s = freeze(raw('Vainamoinen')[N(.1):N(1.2)], e * 1.02, .3); w = warp(s, 1 + .006 * np.sin(2 * np.pi * .9 * T(e)) + .003 * wander(e, 6)); w = lp(hp(w, 250), 2200) * (.6 + .4 * wander(e, .5))[:, None]
    drop = 1 - .5 * np.clip(wander(e, 2.5) * 3 - 2, 0, 1); return bed(E(sat(mix((norm(h), 0, .14), (norm(w), 0, .55)), 1.8), drop), d)

@atmos('Vakijoukko', 'Crowd Murmur')
def _():
    d = A; o = []; r = dsp.rng; vs = 'aeiouyo'
    for k in range(64):                      # 64 talkers, each with pitch, tract size, rhythm and distance of their own
        p = r.choice([1, 1.75]); b = r.uniform(95, 135) * p; t = r.random() * 3; tr = np.zeros(N(d + 4))
        while t < d:
            L = r.uniform(.9, 2.8); v = voice(b * 2 ** ((wander(L, 4) * 3 + np.linspace(2, -2, N(L))) / 12), ''.join(r.choice(list(vs), int(L * 5) + 2)), L, r.uniform(.9, 1.05) * (1.15 if p > 1 else 1), .15); a = lp(np.clip(.5 + wander(L, 5) * 1.3, 0, 1), 25, 1) * ar(N(L), .05, .2); s = N(t); tr[s:s + N(L)] += v * a; t += L + r.exponential(1.2)
        o.append((pan(lp(tr[:N(d) + N(3.5)], r.uniform(900, 4200), 1), r.uniform(-1, 1)), 0, r.uniform(.2, 1) ** 1.5))
    y = np.zeros_like(o[0][0]); 
    for x, _, g in o: y += x * g
    return verb(norm(y), 1.7, .5, .5, 1.8)

@atmos('Sade', 'Rain on Tin Roof')
def _():
    d = A; e = d + 1; base = bed(mix((norm(bp(ns(e), 900, 9000, 1) * np.exp(.12 * wander(e, 3))[:, None]), 0, .3), (norm(bp(ns(e), 200, 900)), 0, .1)), d); dr = norm(cloud(d, 330, 900, 6500, .006, 48, heavy=1.9)); tin = norm(cloud(d, 40, 500, 2400, .02, 40, heavy=1.6))
    b = [(pan(bubble(np.exp(dsp.rng.uniform(6.2, 7.6)), .03, 1.5), dsp.rng.uniform(-1, 1)), dsp.rng.random() * d, dsp.rng.uniform(.03, .12)) for _ in range(90)]; return verb(mix((base, 0), (dr, 0, .6), (tin, 0, .4), *b), .6, .12, .5)

@atmos('Ratapiha', 'Slow Rail Yard Machinery', 135, 80)
def _():
    d = 80 * Q; e = d + 1.5; p = phase(135 / 60, d); g = .6 + .4 * np.exp(-(p % 2) * 2.2); m = bed(freeze(metal(98, 1.5, 1., 40, 18, 31, .7), e, .35), d); w = bed(svf(ns(e), 240 * np.exp(.3 * wander(e, .6)), 1.2), d); o = []
    for b in range(0, 80, 2): o.append((raw('Pajavasara')[:N(.09)] if b % 8 == 0 else raw('Rele'), b * Q, .3 if b % 8 == 0 else .12))
    for b, n, gg in ((13, 'Raitiovaunu', .1), (29, 'Kettinki', .2), (43, 'Hoyry', .13), (55, 'Raitiovaunu', .08), (66, 'Rautaovi', .22)): o.append((raw(n), b * Q, gg))
    return mix((E(sat(mix((m, 0, .6), (norm(w), 0, .5)), 2), g), 0, .7), (verb(mix(*o), 3., .5, .6, 2.2), 0, 1.))

@atmos('Meri', 'Baltic Night Sea')
def _():
    d = A; o = []; k = 7
    for i in range(k):
        L = dsp.rng.uniform(6, 8); v = u_(L); ev = np.where(v < .38, (v / .38) ** 2.2, np.exp(-(v - .38) * 5.5)) * ar(N(L), .2, .8); w = np.stack([svf(noise(L) * np.exp(.3 * wander(L, 14)), 250 + 4200 * ev ** 1.2, .7) for _ in (0, 1)], 1); f = steam(L, ev ** 2, 5200, .5, 2); pp = dsp.rng.uniform(-.5, .5)
        o.append((mix((norm(E(w, ev)), 0), (norm(f), 0, .3)) * np.array([1 - max(0, pp), 1 + min(0, pp)]), i * d / k + dsp.rng.uniform(-.6, .6) + .7, dsp.rng.uniform(.6, 1)))
    b = bed(lp(ns(d + 1), 350) * np.exp(.3 * wander(d + 1, 1))[:, None], d); return verb(mix((norm(b), 0, .22), *o), 1.5, .12, .5, 1.8)

@atmos('Suon_Yo', 'Swamp at Night')
def _():
    d = A; e = d + 1; b = bed(mix((norm(svf(ns(e), 380 * np.exp(.4 * wander(e, .5)), .8)), 0, .2), (E(norm(svf(ns(e), 5200., 9, 'bp')), .5 + .5 * np.sin(2 * np.pi * phase(np.full(N(e), 17.)))), 0, .08)), d); o = []
    for n, k, g, ps in (('Heinasirkka', 26, .2, (0, 0, 2, 4)), ('Sammakko', 15, .22, (-3, 0, 4)), ('Suokaasu', 9, .35, (-5, 0, 3)), ('Lumme', 10, .3, (-3, 0, 5)), ('Kuikka', 2, .16, (0,)), ('Sudenkorento', 4, .15, (0, 3))):
        for t in d * (np.arange(k) + dsp.rng.random(k)) / k: q = dsp.rng.uniform(-.9, .9); o.append((semis(raw(n), int(dsp.rng.choice(ps))) * np.array([1 - max(0, q), 1 + min(0, q)]), t, g * dsp.rng.uniform(.25, 1)))
    return verb(mix((b, 0), *o), 2., .25, .5, 2.)

@atmos('Taivaankansi', 'Aurora Drone Fm')
def _():
    d = A; e = d + 3; o = []
    for i, (m, p) in enumerate(((53, 0), (60, -.5), (65, .5), (68, -.8), (72, .8), (79, .2), (84, -.3))): x = freeze(mix((kantele(hz(m), 1.2, .7), 0), (bell(hz(m), 1.2, 2, 'glass', 1), 0, .3))[N(.04):N(1.)], e, .45); o.append((E(x, np.clip(.5 + .8 * wander(e, .28), .05, 1)) * np.array([1 - max(0, p), 1 + min(0, p)]), 0, .5))
    w = svf(ns(e), 2600 * np.exp(.8 * wander(e, .4)), 6, 'bp'); return bed(chorus(mix(*o, (E(norm(w), .5 + .5 * wander(e, .6)), 0, .07)), .13, .004, .012, .5), d)

@atmos('Luolasto', 'Cave Drips')
def _():
    d = A; e = d + 2; b = bed(svf(ns(e), 130 * np.exp(.5 * wander(e, .4)), 2.5), d); o = []
    for t in d * (np.arange(30) + dsp.rng.random(30)) / 30: f = np.exp(dsp.rng.uniform(6.3, 7.9)); o.append((pan(mix((bubble(f, 45 / f + .02, dsp.rng.uniform(.3, 1.2)), 0), (hit(.4, 2000, 12000), 0, .12)).mean(1), dsp.rng.uniform(-1, 1)), t, dsp.rng.uniform(.15, 1) ** 1.6))
    return mix((verb(mix(*o), 4.6, .55, .45, 3., .03), 0), (norm(b), 0, .1))

@atmos('Voimala', 'Power Station Hum', 135, 80)
def _():
    d = 80 * Q; e = d + 1.5; t = T(e); o = np.zeros((N(e), 2))
    for k, a in ((1, .8), (2, 1), (3, .5), (4, .6), (6, .4), (8, .2), (12, .14), (18, .07)):
        for c in (0, 1): o[:, c] += a * np.sin(2 * np.pi * 50 * k * (1 + .0006 * k * (c - .5)) * t + dsp.rng.random() * 6) * (1 + .4 * wander(e, .7))
    z = ns(e) * (np.abs(np.sin(2 * np.pi * 50 * t)) ** 10)[:, None]; z = svf(z, 3200 * np.exp(.4 * wander(e, .5)), 1.5, 'bp'); w = comb(ns(e) * .1, np.full(N(e), 100.), .93)
    return bed(sat(mix((norm(o), 0, .7), (E(norm(z), np.clip(.4 + wander(e, .8), 0, 1)), 0, .22), (norm(w), 0, .3)), 1.8), d)

# ===================================================================== VOICES
@snd('Sisu', 'Word Sisu Dark Robot F')
def _():
    w = spoken('sisu'); d = len(w) / SR; f = np.full(len(w), hz(41)); c = supersaw(f, 7, .15) + .5 * supersaw(f * 2, 5, .1) + .25 * np.stack([dsp.rng.standard_normal(len(w))] * 2, 1); y = vocode(w, c); return verb(echo(sat(y, 2.4), H * .75, .45, 5, .3, 350, 3500), 1.5, .2, .5, 1.3)

@snd('Syvemmalle', 'Word Deeper Pitched Down')
def _():
    w = spoken('syvemmalle'); y = semis(w, -5); y = mix((y, 0), (semis(w, -12), 0, .5)); y = wide(sat(lp(norm(y), 4200, 1), 2.5), 14, .6); return verb(echo(y, H, .4, 4, .25, 200, 2200), 2.2, .26, .6, 1.6)

@snd('Hiljaa', 'Word Hush Whispered')
def _():
    w = spoken('hiljaa'); y = vocode(w, ns(len(w) / SR + .01), 28, 200, 13000, .01); return verb(tilt_(y), 2.4, .34, .3, 1.4)
def tilt_(y): return y + .5 * hp(y, 5000, 1)

@snd('Tanssi', 'Word Dance Chord Vocoder Fm')
def _():
    w = spoken('tanssi'); c = chord((53, 60, 63, 68, 72), len(w) / SR + .01, .14) + .12 * ns(len(w) / SR + .01); y = vocode(w, c, 26); return verb(chorus(sat(y, 2), .6, .002, .008, .5), 1.8, .24, .35, 1.3)

@snd('Valo', 'Word Light Stutter Halo')
def _():
    w = spoken('valo'); y = vocode(w, chord((65, 68, 72, 77), len(w) / SR + .01), 26); s = H / 4; k = cut(y, s * .9, .001, .01); return verb(echo(mix((k, 0, .6), (k, s, .75), (k, 2 * s, .9), (y, 3 * s)), H * .75, .5, 6, .35, 500, 5000), 3., .4, .2, 1.6)

@snd('Yo_', 'Word Night Reversed Bloom')
def _():
    w = spoken('yo'); y = verb(semis(w, -3), 2., .6, .4, 1.4); return mix((E(rev(y), np.linspace(0, 1, len(y)) ** 1.2), 0, .8), (verb(sat(semis(w, -3), 2), 2.6, .35, .5), len(y) / SR - .02))

def radio(x, bad=.5):
    d = len(x) / SR + .5; x = pad(x, .5)[:N(d)]; y = bp(x, 420, 2700, 3); g = 1 - bad * np.clip(wander(d, 9) * 3 - .6, 0, 1); y = sat(norm(y) * g, 5) + .3 * crush(norm(y), 5, 6500) * g; h = bp(noise(d), 500, 3200) * (.05 + .16 * (1 - g)); q = sine(np.full(N(.07), 1050.)) * ar(N(.07), .002, .004)
    return mix((bp(noise(.05), 500, 5000) * dec(.05, .04), 0, .3), (bp(y + h, 350, 3300), .04, .8), (q, d - .1, .3), (bp(noise(.09), 500, 5000) * dec(.09, .08), d - .02, .4))

@snd('Pohjoinen', 'Radio Chatter Northern Station')
def _(): return verb(sat(radio(spoken('radio'), .7), 1.6), .5, .08, .5, .7)

@snd('Yhteys_Katkesi', 'Radio Chatter Connection Lost')
def _():
    x = radio(semis(spoken('loppu'), -2), 1.); y = st(x); s = N(1.35); f = y[s:s + N(.07)]; o = [(y[:s], 0)] + [(f * ar(len(f), .001, .003)[:, None], 1.35 + i * .07, .9 ** i) for i in range(9)]; return verb(mix(*o, (raw('Hairio'), 1.98, .4)), .9, .14, .5, 1.)

@snd('Sisaanhengitys', 'Sharp Breath In')
def _():
    d = .55; u = u_(d); x = noise(d) * np.exp(.25 * wander(d, 35)); y = formant(x, 'eiy', d, 1.15, 4.) + .3 * bp(x, 3500, 12000, 1); return verb(wide(norm(y) * u ** 1.1 * ar(N(d), .03, .025), 9, .7), .8, .14, .35, .8)

# ===================================================================== DUB AND STAB FX
def stab(notes, d, f0, f1, q=1.5, dr=2.4, n=5):
    y = svf(chord(notes, d, .14, n), eline(d, (0, f0), (.25, (f0 * f1) ** .5), (1, f1)), q); return sat(E(norm(y), dec(d, d * .9)), dr)

@snd('Talvi', 'Icy Minor Stab Throw Fm')
def _(): return verb(echo(mix((stab((65, 68, 72, 75), .35, 6500, 700), 0), (raw('Halla'), 0, .2)), H * .75, .6, 8, .5, 500, 5200, True, 1.3), 2.4, .32, .25, 1.5)

@snd('Syksy', 'Warm Seventh Stab Dotted Delay Ab')
def _(): return verb(chorus(echo(stab((56, 60, 63, 67, 70), .42, 3200, 420), H * .75, .55, 7, .42, 280, 2800, True, 1.4), .35, .003, .011, .6), 1.8, .24, .5, 1.4)

@snd('Satama', 'Deep Harbour Dub Chord Fm')
def _():
    y = mix((stab((41, 53, 60, 63, 68), .7, 1500, 180, 2.2, 3), 0), (raw('Kumu'), 0, .4)); return verb(echo(y, H * 1.5, .66, 6, .5, 180, 1500, True, 1.8, .002), 3.4, .34, .7, 2.)

@snd('Yovuoro', 'Detroit Night Shift Stab Eb')
def _():
    y = stab((51, 58, 63, 65, 70), .28, 5200, 900, 1.2, 2.2, 7); y = mix((y, 0), (E(fm(hz(75), 2., 1.6, .25), dec(.25, .15)), 0, .25)); return verb(y, 1.1, .3, .4, 1.2)

@snd('Halytys', 'Siren Hit Echo')
def _():
    d = .55; f = eline(d, (0, 430), (.45, 980), (1, 560)); y = E(sat(svf(norm(pulse(f, .5) + .5 * saw(f * .5)), 2400, 2.2), 2.5), ar(N(d), .004, .08)); return verb(echo(y, Q * .75, .66, 9, .5, 350, 2600, True, 2.2, .001), 2., .28, .55, 1.6)

@snd('Jousikaiku', 'Spring Reverb Crash')
def _():
    x = mix((hit(6, 150, 5000), 0), (metal(190, .3, .12, 14, 9, 81, .6), 0, .6), (raw('Kettinki')[:N(.12)], .06, .3)); y = sat(spring(norm(x), 3., .037, .95), 2.2); return verb(y, 1.2, .12, .6, 1.2)

@snd('Rautalanka', 'Spring Snare Splash')
def _():
    s = mix((drum(196, .16, .1, .5, .5), 0), (E(bp(ns(.2), 1200, 9000, 1), dec(.2, .15)), 0, .5)); return spring(sat(norm(s), 2.2), 2.4, .046, .7)

@snd('Kierto', 'Feedback Howl Swell F')
def _():
    d = 3.; u = u_(d); x = ns(d) * .02 + st(sine(hz(53), d)) * .03; y = comb(x, hz(53) * 2 ** ((.25 * wander(d, 3) + .1 * np.sin(2 * np.pi * .7 * T(d))) / 12), .995); y = sat(E(norm(y), .3 + 4 * u ** 2), 2); z = comb(y * .3, np.full(N(d), hz(60)), .95)
    return verb(E(svf(mix((norm(y), 0), (norm(z), 0, .6)), eline(d, (0, 500), (.8, 4200), (1, 1200)), 2), line(d, (0, 0), (.75, 1), (.85, .9), (1, 0)) ** 1.5), 2.6, .34, .5, 1.6)

@snd('Lokki', 'Seagull Dub Siren')
def _():
    o = []
    for i in range(4): d = .17; f = eline(d, (0, 1150), (.3, 1850), (1, 880)) * (1 - .05 * i); y = fm(f, .5, 1.8) * np.hanning(N(d)) ** .6; o.append((sat(y + .1 * noise(d) * np.hanning(N(d)), 2), i * H / 2 * .75, .9 - .15 * i))
    return verb(echo(mix(*o), H * .75, .6, 8, .45, 600, 3200, True, 1.8, .001), 2.4, .3, .5, 1.6)

@snd('Kumina', 'Reverse Stab into Throw Fm')
def _():
    s = stab((53, 60, 65, 68, 72), .4, 4200, 420); r = rev(cut(verb(s, 1.2, .7, .4), H * 2)); return mix((E(r, np.linspace(0, 1, len(r)) ** 1.2), 0, .7), (verb(echo(s, H * .75, .62, 8, .5, 300, 3200, True, 1.6), 2., .28, .5, 1.5), H * 2))

@snd('Savu', 'Smoky Rhodes Stab Spring Fm')
def _():
    d = 1.2; o = 0
    for i, m in enumerate((53, 63, 67, 72)): f = hz(m); o = o + pan(np.sin(2 * np.pi * phase(f, d) + 1.3 * dec(d, .5) * np.sin(2 * np.pi * phase(f, d)) + .35 * dec(d, .08) * np.sin(2 * np.pi * phase(f * 14, d))) * dec(d, 1.1), .25 * (i - 1.5))
    y = sat(norm(o) * (1 + .2 * np.sin(2 * np.pi * 5.5 * T(d)))[:, None], 2.4); return spring(echo(y, H * .75, .5, 5, .3, 250, 2400, True, 1.5), 2.2, .05, .3)
