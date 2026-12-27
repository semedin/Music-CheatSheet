"""Eramaa: techno and house FX made of wood, rock, water, air and fire. Recipes, part 1: the tools, the tension and the hits.
Tuned sounds are written as if in F minor (MIDI 29 = F1); the builder moves each to its home key, E, F, G or A minor."""
import zlib
import numpy as np
import dsp
from dsp import *
from elements import *
from recipes import cut, tilt
from recipes2 import u_, gate, comb, accel, whoosh, boom, lpg

REG = []; CACHE = {}
H, Q = 60 / 126, 60 / 135; h, q = H / 4, Q / 4
FM = (53, 60, 63, 68); DB = (49, 56, 60, 65); EB = (51, 58, 63, 67); F5 = (41, 53, 60, 65); F9 = (53, 60, 63, 67, 72)
CAT = None


def snd(name, desc, kind='shot', **k):
    def d(fn): REG.append(dict(name=name, desc=desc, kind=kind, fn=fn, cat=CAT, seed=zlib.crc32(name.encode()), tuned='{k}' in desc, **k)); return fn
    return d
def to(name, desc, lens, bpm=126): return snd(name, desc, 'to', beats=lens[-1], lens=lens, bpm=bpm)
def fro(name, desc, lens, bpm=126): return snd(name, desc, 'from', beats=lens[-1], lens=lens, bpm=bpm)
def loop(name, desc, beats, bpm): return snd(name, desc, 'loop', beats=beats, bpm=bpm)
def raw(name):
    k = name, dsp.KEY
    if k not in CACHE:
        r = next(r for r in REG if r['name'] == name); keep = dsp.rng, dsp.LEN, dsp.DUR; dsp.LEN = dsp.DUR = None
        dsp.reseed(r['seed']); CACHE[k] = norm(st(r['fn']())); dsp.rng, dsp.LEN, dsp.DUR = keep
    return CACHE[k].copy()


# ------------------------------------------------------------------ studio tools
def glue(x, g=1.8): return sat(norm(x), g)
def pump(n, beat, depth=.85, back=.55):
    """The sidechain curve of a kick on every beat."""
    k = int(round(beat * SR)); p = (np.arange(-k, n) / SR / beat) % 1; return lp(1 - depth * np.clip(1 - p / back, 0, 1) ** 1.5, 90, 1)[k:]   # one beat of run-in, so loops close
def ducked(x, beat, depth=.85, back=.55): return E(x, pump(len(x), beat, depth, back))
def pat(d, step, p, soft=.004, hold=.8):
    """Gate from a pattern of characters: x full, o half, . closed, one per step."""
    g = np.zeros(N(d)); s = N(step)
    for i in range(int(np.ceil(len(g) / s))): c = p[i % len(p)]; g[i * s:i * s + int(s * hold)] = {'x': 1., 'o': .5}.get(c, 0.)
    return lp(np.concatenate([g, g]), .35 / soft, 1)[len(g):]                       # filtered as a circle, so loops close
def sing(x, notes, fb=.97, hold=1.):
    """Make any noise ring in a chord: one tuned comb per note, corrected for the delay of its own filter."""
    x = st(x); o = 0
    for i, m in enumerate(notes):
        f = np.full(len(x), SR / (SR / hz(m) - 1.22)); o = o + norm(comb(x, f, fb ** hold)) * np.array([1 + .35 * np.sin(i * 2.4), 1 - .35 * np.sin(i * 2.4)])
    return norm(hp(o, 60))
def sub(m, d, t60, drop=1.6, g=1.6, tau=.011):
    """Tuned sub with a short fall into the note and enough harmonics to be heard on small speakers."""
    t = T(d); f = hz(m) * (1 + drop * np.exp(-t / tau)); return sat(sine(f) + .12 * sine(f * 2), g) * dec(d, t60) * ar(len(t), .0015, .02)
def roll(d, fn, rates, lo=.15, power=1.4, pn=.5):
    """A hit repeated faster and faster on the grid. fn(v) gives the hit at progress v; rates = [(progress, step seconds), ...]."""
    o = []; t = 0.; i = 0
    while t < d - .012:
        v = t / d; s = [r for a, r in rates if v >= a][-1]; o.append((pan(x, pn * np.sin(i * 2.1)) if (x := fn(v)).ndim == 1 else x, t, lo + (1 - lo) * v ** power)); t += s; i += 1
    return mix(*o)
def suck(x, d): return cut(rev(cut(verb(x, 1.6, .7, .4, 1.5), d, .0005, .2)), d, .02, .003)
def bits(d, n, fn, p=.6, spread=.9): return mix(*[(pan(x, rn(-spread, spread)) if (x := fn()).ndim == 1 else x, t, rn(.25, 1)) for t in d * np.sort(dsp.rng.random(n)) ** p])
def noisebed(d, f, qf=1.2): return norm(svf(ns(d), f, qf, 'bp'))
def grid(step, *rows):
    """rows: (sound, 'x..o' pattern, gain, pan) or with a fifth item: longest length in steps."""
    o = []
    for r in rows:
        x, p, g, pn = r[:4]; x = raw(x) if isinstance(x, str) else st(x); L = r[4] if len(r) > 4 else None; x = cut(x, L * step, .0003, L * step * .3) if L else x
        for i, c in enumerate(p):
            if c != '.': o.append((x * np.array([1 - max(0, pn), 1 + min(0, pn)]), i * step, g * {'x': 1., 'o': .55, '-': .28}[c] * rn(.92, 1.)))
    return mix(*o)
def add(a, b, g=1.):
    n = max(len(a), len(b)); y = np.zeros((n,) + a.shape[1:]); y[:len(a)] += a; y[:len(b)] += b * g; return y
def room(x, t=.7, m=.14, dark=.45, size=1.): return verb(x, t, m, dark, size)
def dub(x, t, fb=.5, n=6, m=.32, rt=1.6, rm=.2): return verb(echo(x, t, fb, n, m, 320, 3600), rt, rm, .5, 1.4)
def fence(x, d): return cut(pad(st(x), max(0, d - len(x) / SR)), d)


# =============================================================== 01 RISERS
CAT = '01 Risers'
@to('Myrskytuuli', 'Air Storm Wind Riser {k}m', (4, 8, 16))
def _():
    d = bt(16) * H; u = u_(d); w = wind(d, .15 + 1.3 * u ** 1.4, 120, 900, .2); s = sing(w, F9, .985); s = svf(s, eline(d, (0, 300), (1, 9000)), 1.1)
    return E(glue(mix((w, 0, .5), (norm(s), 0, .8), (noisebed(d, eline(d, (0, 500), (1, 11000)), 2.2), 0, .3)), 1.6), u ** 1.5 * (1 - .5 * (1 - pump(len(u), H / 2, .8)) * (u > .5)))

@to('Kulo', 'Fire Wildfire Riser', (4, 8, 16), 135)
def _():
    d = bt(16) * Q; u = u_(d); f = fire(d, .05 + .95 * u ** 1.5, 150, 1., .5); g = np.where(u < .5, pat(d, q * 2, 'xoxo', .008), pat(d, q, 'xoxx', .004)); roar = svf(norm(flames(d)), eline(d, (0, 120), (1, 3800)), 2.2)
    return E(sat(mix((f, 0, .7), (E(norm(roar), .3 + .7 * g), 0, .7), (E(noisebed(d, eline(d, (0, 700), (1, 9000)), 3), g), 0, .4)), 2.6), .04 + .96 * u ** 1.4)

@to('Koski', 'Water Rapids Riser {k}m', (4, 8, 16))
def _():
    d = bt(16) * H; u = u_(d); s = stream(d, .2 + .8 * u, 5200); y = svf(norm(s), eline(d, (0, 260), (.6, 2400), (1, 13000)), 1.8); t = sing(s, (53, 60, 65, 68), .98)
    return E(glue(mix((norm(y), 0, .8), (E(norm(svf(t, eline(d, (0, 250), (1, 6000)), 1.5)), gate(d, 126, [(0, 1), (.5, 2), (.75, 4)], .7)), 0, .6)), 1.8), .03 + .97 * u ** 1.5)

@to('Kivivyory', 'Rock Rockslide Riser', (4, 8, 16), 135)
def _():
    d = bt(16) * Q; u = u_(d); e = u ** 1.6; r = rubble(d, np.linspace(.05, 1, 64) ** 1.5, many(26, 16)); k = roll(d, lambda v: stone(500 * 2 ** (v * 2.2), 1.2, hard=.8, d=.09), [(0, Q), (.25, Q / 2), (.5, Q / 4), (.8, Q / 8)] if bt(16) > 4 else [(0, Q / 2), (.5, Q / 4), (.75, Q / 8)])
    return E(sat(mix((norm(r), 0, .7), (norm(k), 0, .8), (noisebed(d, eline(d, (0, 90), (1, 5200)), 1.6), 0, .45)), 2.6)[:N(d)], .05 + .95 * e)

@to('Rungonmurto', 'Wood Splintering Trunk Riser', (4, 8, 16), 135)
def _():
    d = bt(16) * Q; u = u_(d); c = creak(d, eline(d, (0, 7), (.6, 26), (1, 150)), jit=.3); s = splinter(d, many(420, 16), np.linspace(.02, 1, 64) ** 2.2, bodies=many(26, 16, 5))
    return E(sat(mix((c, 0, .75), (norm(s)[:N(d)], 0, .8), (roll(d, lambda v: timber(190 * 2 ** (1.6 * v), 12, ms=.7, hard=.9), [(0, Q), (.5, Q / 2), (.75, Q / 4)]), 0, .55), (noisebed(d, eline(d, (0, 300), (1, 7000)), 2), 0, .22)), 2.4)[:N(d)], .06 + .94 * u ** 1.3)

@to('Juuri', 'Wood Creak Turning into a Note Riser {k}', (4, 8, 16))
def _():
    d = bt(16) * H; u = u_(d); f = hz(29) * 2 ** (np.clip(u ** .8, 0, 1) * 6 - 3.); c = creak(d, 9 + 60 * u ** 2, jit=.3); o = sum(supersaw(f * r, 5, .16) for r in (1, 2, 3)) + 1.5 * norm(st(noise(d))); y = svf(norm(c) + .5 * norm(st(o)) * (.15 + 1.2 * u ** 1.3)[:, None], eline(d, (0, 700), (1, 9000)), 1.6)
    return E(verb(sat(norm(y), 2.8), .5, .12)[:N(d)], .08 + .92 * u ** 1.2)

@to('Tuulenpyorre', 'Air Whirlwind Spinning Riser', (4, 8, 16))
def _():
    d = bt(16) * H; u = u_(d); w = noise(d) * np.exp(.3 * wander(d, 12)); f = eline(d, (0, 240), (1, 6800)); y = sum(norm(svf(w, np.minimum(f * r, 17000), a, 'bp')) * g for r, a, g in ((1, 4, 1), (1.51, 14, .6), (2.32, 20, .4)))
    p = np.sin(2 * np.pi * np.cumsum(eline(d, (0, .5 / H), (1, 4 / H)) / 2) / SR); return E(sat(pan(norm(y) * (.65 + .35 * np.cos(2 * np.pi * np.cumsum(eline(d, (0, .5 / H), (1, 4 / H)) / 2) / SR)), p * .95), 1.7), .02 + .98 * u ** 1.6)

@to('Kuplat', 'Water Bubble Swarm Riser', (4, 8, 16), 135)
def _():
    d = bt(16) * Q; u = u_(d); e = np.linspace(.08, 1, 64) ** 1.3; b = bubbles(d, 260, .0012, .009, e, 1.1, .35, size=np.geomspace(1.6, .28, 64)); g = pat(d, q, 'xoxxoxxo', .003); fz = E(noisebed(d, eline(d, (0, 900), (1, 12000)), 2.5), g)
    return E(sat(mix((norm(b), 0, 1.), (E(norm(b), g), 0, .6), (fz, 0, .35)), 2.2), .1 + .9 * u ** 1.3)

@to('Hehku', 'Fire Glowing Ember Chord Riser {k}m', (4, 8, 16))
def _():
    d = bt(16) * H; u = u_(d); s = sum(supersaw(np.full(N(d), hz(m)), 5, .16) for m in (53, 56, 60, 63, 67)); f = fire(d, None, 160, 1., .4); v = vocode(norm(f).mean(1) + .02 * noise(d), norm(s), 20, 160, 9000, .03); s = svf(norm(s), eline(d, (0, 200), (.7, 1500), (1, 7500)), 1.4)
    return E(verb(sat(mix((v, 0, .8), (norm(s), 0, .6 ), (norm(crackle(d, 60, env=u + .05)), 0, .3)), 1.9), 1.2, .22)[:N(d)], .03 + .97 * u ** 1.5)

@to('Louhos', 'Rock Quarry Drill Riser', (4, 8, 16), 135)
def _():
    d = bt(16) * Q; u = u_(d); s = [stone(420, 1.5, hard=1., d=.1) for _ in range(4)]; k = [0]
    def one(v): k[0] += 1; return semis(s[k[0] % 4], 19 * v)
    r = roll(d, one, [(0, Q / 2), (.375, Q / 4), (.75, Q / 8)], .2); r = sat(svf(norm(fence(r, d)), eline(d, (0, 1200), (1, 14000)), 1.), 3.5); return E(sat(mix((r, 0, .85), (grind(d, .2 + u), 0, .4), (noisebed(d, eline(d, (0, 150), (1, 3000)), 1.5), 0, .35)), 2.2)[:N(d)], .1 + .9 * u ** 1.2)

@to('Vuoksi', 'Water Tidal Swell Pumped Riser {k}m', (8, 16, 32))
def _():
    d = bt(32) * H; u = u_(d); s = stream(d, .3 + .7 * u, 4200); c = sum(supersaw(np.full(N(d), hz(m)), 7, .14) for m in (41, 53, 60, 63, 70)); y = mix((norm(svf(c, eline(d, (0, 160), (.7, 1300), (1, 6500)), 1.6)), 0, .75), (norm(svf(s, eline(d, (0, 500), (1, 12000)), 1.2)), 0, .55))
    return E(ducked(sat(y, 1.9), H, .8), .04 + .96 * u ** 1.35)

@to('Haavikko', 'Air Aspen Leaves Gated Riser', (4, 8, 16), 135)
def _():
    d = bt(16) * Q; u = u_(d); l = leaves(d, None, 1500, 1800, 9000); w = wind(d, .3 + u, 200, 1500, .1); g = np.where(u < .5, pat(d, q * 2, 'xo', .006), np.where(u < .8, pat(d, q, 'xoxo', .004), pat(d, q / 2, 'xo', .002)))
    return E(sat(E(mix((svf(l, eline(d, (0, 1500), (1, 15000)), .9), 0, .9), (w, 0, .5), (noisebed(d, eline(d, (0, 400), (1, 6000)), 5), 0, .3)), .25 + .75 * g), 2.), .03 + .97 * u ** 1.4)

@to('Salamointi', 'Storm Static Charge Riser {k}', (4, 8, 16), 135)
def _():
    d = bt(16) * Q; u = u_(d); a = saw(np.full(N(d), hz(29))) * (dsp.rng.random(N(d)) < .4 + .5 * u); z = svf(st(norm(a)) + .4 * ns(d) * (np.sin(2 * np.pi * hz(29) * 2 * T(d)) > .4)[:, None], eline(d, (0, 200), (1, 7000)), 3.5); c = crackle(d, 400, 1500, 14000, u ** 2 + .02, 1.3, .3)
    return E(sat(mix((norm(z), 0, .8), (norm(c), 0, .6), (E(noisebed(d, eline(d, (0, 1000), (1, 9000)), 8), gate(d, 135, [(0, 2), (.5, 4), (.75, 8)], .8)), 0, .4)), 2.8), .04 + .96 * u ** 1.5)

@to('Tervahauta', 'Fire Tar Pit Sub Riser {k}', (4, 8, 16), 135)
def _():
    d = bt(16) * Q; u = u_(d); f = hz(29) * 2 ** (-.0 + 1. * u ** 2.2); s = sat(sine(f) + .5 * svf(saw(f), eline(d, (0, 80), (1, 1400)), 3), 2.2); b = bubbles(d, 26, .008, .022, np.linspace(.2, 1, 64), 1., .5); return E(sat(mix((E(s, pump(N(d), Q / 2, .5)), 0, .8), (norm(b), 0, .5), (norm(flames(d, None, 1.6)), 0, .4), (norm(crackle(d, 40, 500, 5000, u + .05)), 0, .25)), 2.), .12 + .88 * u ** 1.1)

@to('Honkametsa', 'Air Endless Pine Forest Riser {k}', (8, 16, 32))
def _():
    d = bt(32) * H; u = u_(d); w = norm(wind(d, .5 + .6 * u, 150, 700, .1)) + .6 * norm(leaves(d, .3 + .7 * u, 1200)); o = []
    for k in range(6):
        z = (u * 1.6 + k) % 6; f = hz(29) * 2 ** z; o.append((norm(comb(w, SR / (SR / f - 1.22), .955)) * np.exp(-((z - 3.1 - .6 * u) / 1.35) ** 2)[:, None] * np.array([1 - .5 * np.sin(k * 2), 1 + .5 * np.sin(k * 2)]), 0, .6))
    return E(sat(norm(mix(*o, (w, 0, .8))), 2.2), .04 + .96 * u ** 1.4)

# =============================================================== 02 BUILDUPS
CAT = '02 Buildups'
def built(d, beat, body, hits, gap=0., last=None):
    """Body plus roll, high-passed on the way up, then a hole before the drop."""
    u = u_(d); y = glue(mix((fence(body, d), 0, .75), (fence(hits, d), 0, .8)), 1.9)[:N(d)]; y = svf(y, eline(d, (0, 25), (.5, 60), (.97, 420), (1, 420)), .8, 'hp')
    y = E(y, .18 + .82 * u ** 1.15)
    if gap: n = N(d) - N(gap); y = verb(E(y, np.where(np.arange(N(d)) < n, 1., 0.)), .9, .25)[:N(d)]; y[n:] *= .35; y = y if last is None else mix((y, 0), (last, d - len(last) / SR, .8))[:N(d)]
    return y

@to('Honka', 'Wood Log Drum Buildup {k}m', (16, 32))
def _():
    d = bt(32) * H; u = u_(d); L = [timber(hz(m), 30, ms=1.5, hollow=hz(m), hard=.6) for m in (41, 41, 44, 48)]; k = [0]
    def one(v): k[0] += 1; return semis(L[k[0] % 4], 0 if v < .75 else 12 * (v - .75) * 4)
    hits = roll(d, one, [(0, H), (.25, H / 2), (.5, H / 4), (.875, H / 8)], .3); body = mix((E(sing(wind(d, .4 + u), FM, .985), .3 + .7 * u), 0, .8), (norm(splinter(d, 200, u ** 2 + .02, bodies=8)), 0, .4)); return built(d, H, body, hits, H, suck(raw('Kelonkolo'), H))

@to('Kallio', 'Rock Stone Clap Buildup', (16, 32), 135)
def _():
    d = bt(32) * Q; u = u_(d); C = [raw('Kivikko')[:, 0], raw('Liuske')[:, 0]]; k = [0]
    def one(v): k[0] += 1; return cut(pan(C[k[0] % 2], 0), .18)
    hits = roll(d, one, [(0, Q), (.5, Q / 2), (.75, Q / 4), (.9375, Q / 8)], .35); body = mix((norm(rubble(d, np.linspace(.05, 1, 64) ** 2, 24))[:N(d)], 0, .5), (noisebed(d, eline(d, (0, 200), (1, 9000)), 2.2), 0, .6), (sat(sine(hz(29) * 2 ** (2 * u ** 2)), 2) * u, 0, .35)); return built(d, Q, body, hits, Q / 2)

@to('Tulva', 'Water Flood Buildup {k}m', (16, 32))
def _():
    d = bt(32) * H; u = u_(d); s = stream(d, .1 + .9 * u ** 1.3, 5200); c = E(sing(s, (53, 56, 60, 63), .988), gate(d, 126, [(0, 1), (.25, 2), (.5, 4), (.875, 8)], .85)); D = [raw('Lampi'), raw('Suihku')]; k = [0]
    def one(v): k[0] += 1; return cut(semis(D[k[0] % 2], 12 * v), .16)
    return built(d, H, mix((norm(svf(s, eline(d, (0, 300), (1, 14000)), 1.2)), 0, .7), (svf(c, eline(d, (0, 300), (1, 8000)), 1.4), 0, .8)), roll(d, one, [(0, H / 2), (.5, H / 4), (.875, H / 8)], .15), H, suck(raw('Molskahdus'), H))

@to('Kokko', 'Fire Midsummer Bonfire Buildup {k}m', (16, 32))
def _():
    d = bt(32) * H; u = u_(d); s = sum(supersaw(np.full(N(d), hz(m)), 5, .15) for m in FM); g = np.where(u < .5, pat(d, h, 'x..x..x.', .005), np.where(u < .875, pat(d, h, 'x.xx.xx.', .004), pat(d, h, 'x', .003))); s = E(norm(svf(s, eline(d, (0, 260), (1, 8000)), 1.8)), g); f = fire(d, .1 + .9 * u ** 1.5, 180, 1.1, .5); T_ = cut(raw('Kipuna'), .15)
    return built(d, H, mix((s, 0, .75), (f, 0, .7)), roll(d, lambda v: T_, [(0, H), (.25, H / 2), (.5, H / 4), (.9, H / 8)], .3), H / 2)

@to('Ukonilma', 'Storm Thunderstorm Buildup', (16, 32), 135)
def _():
    d = bt(32) * Q; u = u_(d); t = [(thunder(3.5, .5 + 2 * v, .5 + v)[:N(3.5)], v * d, .35 + .6 * v) for v in (0., .25, .5, .75)]; r = bp(ns(d), 1500, 11000, 1) * np.exp(.3 * wander(d, 9))[:, None]; D = cut(raw('Rumpukivi'), .2)
    return built(d, Q, mix((fence(mix(*t), d), 0, .8), (E(norm(r), .1 + .9 * u ** 2), 0, .5), (E(wind(d, .3 + u, 150, 1200, .3), u), 0, .6)), roll(d, lambda v: D, [(0, Q), (.5, Q / 2), (.75, Q / 4), (.9375, Q / 8)], .25), Q, suck(raw('Tyrskykivi'), Q))

@to('Vaara', 'Air Hilltop Snare Wind Buildup', (16, 32), 135)
def _():
    d = bt(32) * Q; u = u_(d); L = cut(mix((leaves(.16, np.exp(-np.linspace(0, 6, 64)), 2600), 0, 1.), (pan(timber(210, 9, ms=2, hard=1.), 0), 0, .7)), .16); return built(d, Q, mix((wind(d, .2 + 1.2 * u, 130, 1300, .35), 0, .9), (noisebed(d, eline(d, (0, 300), (1, 10000)), 4), 0, .4)), roll(d, lambda v: semis(L, 7 * v), [(0, Q), (.25, Q / 2), (.5, Q / 4), (.875, Q / 8)], .25), Q / 2)

# =============================================================== 03 DROPS
CAT = '03 Drops'
def drop(m, d, layers, t60=None, g=2.2, rt=2.6, rm=.2, size=2.): return verb(sat(mix((sub(m, d, t60 or d * .8), 0, .85), *layers), g), rt, rm, .6, size)
@snd('Peruskallio', 'Rock Bedrock Sub Drop {k}')
def _(): return drop(29, 3.4, [(stone(260, 3, hard=.9, d=.5), 0, .5), (rubble(1.6, np.exp(-np.linspace(0, 5, 64)), 6), .02, .5), (hit(6, 80, 9000), 0, .7)])
@snd('Siirtolohkare', 'Rock Giant Boulder Drop {k}')
def _():
    b = [(pan(mix((thud(58 + 9 * i, .4), 0, 1), (stone(420 + 90 * i, 2, d=.2), 0, .5))[:, 0], .3 * (-1) ** i), t, .75 ** i) for i, t in enumerate((0, .33, .55, .7, .8))]; return drop(29, 2.8, [(mix(*b), 0, .8), (norm(grind(1.2, np.linspace(1, .1, N(1.2)))) * dec(1.2, 1.)[:, None], .8, .2)], 1.6, 2.6)
@snd('Kelohonka', 'Wood Falling Dead Pine Drop {k}')
def _():
    c = E(creak(.62, eline(.62, (0, 14), (1, 70)), jit=.35), np.linspace(.2, 1, N(.62))); return mix((sat(mix((c, 0, .7), (splinter(.62, 60, np.linspace(.05, 1, 64) ** 2), 0, .7)), 2), 0, .55), (drop(29, 2.6, [(raw('Halko'), 0, .8), (splinter(.5, 60, np.exp(-np.linspace(0, 5, 64))), 0, .7), (leaves(1.4, np.exp(-np.linspace(0, 4, 64)), 1600), .03, .35)], 1.8), .62, 1.))
@snd('Kongas', 'Water Waterfall Drop {k}')
def _():
    s = splash(2.4, 1.8); w = stream(2.8, np.exp(-np.linspace(0, 5, N(2.8)))); return drop(29, 2.8, [(s, 0, .9), (norm(svf(w, eline(2.8, (0, 12000), (1, 500)), 1.)), .02, .5)], 1.9)
@snd('Roihu', 'Fire Fireball Drop {k}')
def _():
    d = 2.6; e = eline(d, (0, .4), (.04, 1), (.3, .35), (1, .004)); f = svf(ns(d) * np.exp(.8 * wander(d, 16))[:, None], eline(d, (0, 7500), (.12, 1500), (1, 120)), 1.); return drop(29, d, [(E(norm(sat(norm(f), 3)), e), 0, .9), (fire(d, e, 160), .03, .4), (hit(8, 100, 6000), 0, .7)], 1.7, 2.8)
@snd('Jyrina', 'Storm Thunder Crack Drop {k}')
def _(): return drop(29, 3.6, [(sat(thunder(3.6, 2.2, 1.6), 2.5), 0, 1.), (hit(3, 400, 14000), 0, .8)], 2.2, 2.2, 3.4, .22, 2.6)
@snd('Kuilu', 'Rock Falling into the Chasm Drop {k}')
def _():
    d = 3.; f = hz(29) * 2 ** (3.2 * np.clip(1 - u_(d) / .55, 0, 1) ** 2.4); s = sat(sine(f) + .25 * sine(f * 2.01), 2.4) * eline(d, (0, 1), (.7, .6), (1, .004)); o = [(pan(stone(1800 * .86 ** i, 1., d=.12), .7 * (-1) ** i), .05 + .13 * i ** 1.25, .5 * .9 ** i) for i in range(11)]; return verb(mix((s, 0, .9), *o, (hit(5, 80, 7000), 0, .7)), 3.4, .3, .55, 2.6)
@snd('Hiidenkirnu', 'Rock Distorted Pothole Drop {k}')
def _():
    d = 2.; g = sat(svf(saw(np.full(N(d), hz(29))) + .6 * noise(d) * dec(d, .5), eline(d, (0, 4200), (.25, 500), (1, 120)), 3.5), 5) * dec(d, 1.4); return drop(29, d, [(pan(g, 0), 0, .7), (raw('Halkio'), 0, .7)], 1.3, 3.2, 1.8, .16)
@snd('Routa', 'Rock Frost Quake Double Drop {k}')
def _(): a = drop(29, .7, [(raw('Halkio'), 0, .8)], .4, 2.8, .7, .1); b = drop(29, 2.6, [(raw('Halkio'), 0, .5), (disperse(hit(2, 100, 9000), 5, .5), .01, .4)], 1.8, 2.4, 2.6, .24); return mix((a, 0, .8), (b, Q * .75, 1.))
@snd('Tukkilautta', 'Wood Log Raft Slam Drop {k}m')
def _(): return drop(29, 2.2, [(pan(timber(hz(m), 34, hollow=hz(m), ms=2.), p), t, .6) for m, p, t in ((41, 0, 0), (48, -.6, .012), (53, .6, .02), (56, -.3, .031), (60, .4, .045))] + [(splash(1.6, 1.4), .02, .35)], 1.4, 2.4, 2., .2)

# =============================================================== 04 DOWNLIFTERS
CAT = '04 Downlifters'
@fro('Laine', 'Water Wave Rolling Out Downlifter', (4, 8, 16))
def _(): d = bt(16) * H; u = u_(d); s = stream(d, (1 - u) ** 1.5 + .01); return E(glue(mix((norm(svf(s, eline(d, (0, 13000), (.4, 1800), (1, 160)), 1.3)), 0, .8), (norm(bubbles(d, 60, .003, .012, np.linspace(1, 0, 64) ** 2 + .01, 1., .3)), 0, .4), (noisebed(d, eline(d, (0, 9000), (1, 140)), 1.5), 0, .4)), 1.7), eline(d, (0, 1), (.4, .4), (1, .006)))
@fro('Sammuva', 'Fire Dying Flames Downlifter', (4, 8, 16), 135)
def _(): d = bt(16) * Q; u = u_(d); f = fire(d, (1 - u) ** 1.6 + .01, 170, 1., .5); g = np.where(u < .5, pat(d, q, 'xoxx', .004), pat(d, q * 2, 'xo', .01)); return E(sat(mix((f, 0, .8), (E(norm(svf(flames(d), eline(d, (0, 6000), (1, 90)), 2.)), .35 + .65 * g), 0, .8)), 2.3), eline(d, (0, 1), (.5, .4), (1, .008)))
@fro('Romahtava', 'Rock Collapse Downlifter {k}', (4, 8, 16), 135)
def _(): d = bt(16) * Q; u = u_(d); r = rubble(d, np.exp(-np.linspace(0, 4.5, 64)), many(22, 16)); s = sat(sine(hz(29) * 2 ** (3 * (1 - u) ** 3)), 2.); return E(verb(sat(mix((norm(r)[:N(d)], 0, .9), (s, 0, .5), (noisebed(d, eline(d, (0, 7000), (1, 90)), 1.4), 0, .45)), 2.4), 1.4, .18)[:N(d)], eline(d, (0, 1), (.4, .5), (1, .008)))
@fro('Lehtisade', 'Air Falling Leaves Downlifter', (4, 8, 16))
def _():
    d = bt(16) * H; u = u_(d); l = leaves(d, np.linspace(1, .02, 64) ** 1.5, 1400, 1500, 9000); p = np.sin(2 * np.pi * np.cumsum(eline(d, (0, 2 / H), (1, .25 / H))) / SR); w = svf(noise(d), eline(d, (0, 7000), (1, 200)), 3, 'bp'); return E(sat(mix((l, 0, .9), (pan(norm(w), p * .9), 0, .6)), 1.7), eline(d, (0, 1), (.5, .35), (1, .006)))
@fro('Kaatuva', 'Wood Falling Tree Downlifter', (4, 8), 135)
def _(): d = bt(8) * Q; u = u_(d); c = creak(d, eline(d, (0, 60), (.4, 24), (1, 5)), jit=.45); return E(sat(mix((c, 0, .9), (splinter(d, 120, np.linspace(1, .02, 64) ** 2, bodies=8), 0, .7), (noisebed(d, eline(d, (0, 5000), (1, 130)), 1.8), 0, .5)), 2.3)[:N(d)], eline(d, (0, 1), (.6, .4), (1, .01)))
@fro('Uppoava', 'Water Sinking Under Downlifter {k}m', (4, 8, 16))
def _():
    d = bt(16) * H; u = u_(d); c = sum(supersaw(hz(m) * 2 ** (-1.2 * u ** 1.6), 7, .16) for m in F9); y = svf(norm(c), eline(d, (0, 9000), (.25, 1100), (1, 90)), 2.); b = bubbles(d, 45, .004, .014, np.concatenate([np.linspace(.2, 1, 16), np.linspace(1, .05, 48)]), 1., .4)
    return E(chorus(sat(mix((norm(y), 0, .8), (norm(b), 0, .5), (stream(d, (1 - u) ** 3 + .005), 0, .35)), 1.9), .7, .005, .01, .5), eline(d, (0, 1), (.5, .5), (1, .008)))
@fro('Tuulentyven', 'Air Wind Dies Down Downlifter {k}m', (8, 16))
def _(): d = bt(16) * H; u = u_(d); w = wind(d, 1.4 * (1 - u) ** 1.2 + .08, 130, 1100, .3); return E(sat(mix((sing(w, (53, 60, 63, 65, 72), .988), 0, .8), (w, 0, .5)), 1.8), eline(d, (0, 1), (.5, .4), (1, .008)))
@fro('Ukkosenvyory', 'Storm Rolling Thunder Downlifter', (8, 16), 135)
def _(): d = bt(16) * Q; t = [(thunder(min(d, 5.), 2.2 - 1.8 * v, 1.2 * (1 - v)), v * d, 1 - .7 * v) for v in (0, .22, .5)]; return E(sat(mix(*t, (noisebed(d, eline(d, (0, 4000), (1, 90)), 1.), 0, .3)), 2.2)[:N(d)], eline(d, (0, 1), (.5, .55), (1, .008)))
@fro('Kivikuuro', 'Rock Pebble Rain Downlifter', (4, 8), 135)
def _():
    d = bt(8) * Q; n = many(46, 8); t = np.sort(dsp.rng.random(n)) ** 1.5 * d * .95; o = [(pan(stone(3800 * 2 ** (-3.6 * x / d) * lrn(.85, 1.2), 1., d=.12), rn(-.9, .9)), x, rn(.3, 1) * (1 - .7 * x / d)) for x in t]; return dub(sat(mix(*o, (gravel(d, 260, env=np.linspace(1, .02, 64) ** 2), 0, .4)), 1.8), q * 3, .45, 4, .25, 1., .16)[:N(d)]
@fro('Sulava', 'Ice Meltwater Downlifter {k}m', (4, 8, 16))
def _():
    d = bt(16) * H; S = [m + o for o in (24, 12, 0) for m in (72, 68, 67, 63, 60, 56)]; n = many(44, 16); o = []
    for i in range(n): v = i / n; m = S[min(len(S) - 1, int(v * len(S)))]; f = hz(m); o.append((pan(add(bubble(f, .16, .03), bubble(f * 2.76, .05, .01), .3), .8 * np.sin(i * 2.3)), d * v ** 1.15 * .97, (1 - .75 * v) * rn(.5, 1)))
    return E(dub(sat(mix(*o), 1.3), H * .75, .5, 6, .4, 1.8, .26)[:N(d)], line(d, (0, 1), (.85, 1), (1, .0)))
