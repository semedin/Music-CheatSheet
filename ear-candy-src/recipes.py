"""The sounds. Each recipe layers a transient, a body and a space."""
import zlib
import numpy as np
import dsp
from dsp import *
from nature import *

REG = []; CACHE = {}
F1 = 29                                     # MIDI note F1: tonal sounds live in F minor


def snd(name, desc, kind='shot', **k):
    def w(fn):
        REG.append(dict(name=name, desc=desc, kind=kind, fn=fn, seed=zlib.crc32(name.encode()), **k)); return fn
    return w


def raw(name):
    """Render another recipe, for resampling inside this one."""
    if name not in CACHE:
        r = next(r for r in REG if r['name'] == name); keep = dsp.rng
        reseed(r['seed']); CACHE[name] = norm(st(r['fn']())); dsp.rng = keep
    return CACHE[name].copy()


def cut(x, d, a=.0005, r=.02): x = st(x)[:N(d)]; return x * ar(len(x), a, r)[:, None]
def E(x, e):
    """Apply an envelope; anything longer than the envelope holds its last value."""
    if len(e) != len(x): e = np.concatenate([e, np.full(max(0, len(x) - len(e)), e[-1])])[:len(x)]
    return x * (e[:, None] if x.ndim == 2 else e)
def tilt(x, g, f=4000): return x + g * hp(x, f, 1)


# ===================================================================== JAA / ICE

@snd('Railo', 'Ice Laser Crack')
def _():
    x = np.zeros(N(.02)); x[:N(.004)] = noise(.004) * dec(.004, .003); x[5] = 6
    y = disperse(np.stack([x, np.roll(x, 31)], 1), 5.5, .5); y2 = disperse(st(x), 6.4, .5)
    y = lp(mix((y, 0), (y2, .021, .5)), 1400, 1); y = lp(y, 7500, 1)      # real ice is loudest at 0.5-5 kHz
    thud = sine(eline(.25, (0, 210), (1, 70))) * dec(.25, .2)
    return verb(sat(mix((norm(y), 0), (norm(hit(2, 200, 3000)), 0, .3), (thud, .004, .35)), 2.2), 2.6, .32, .45, 1.6)

@snd('Avanto', 'Deep Ice Boom Chirp')
def _():
    x = hit(3, 60, 9000); y = norm(lp(disperse(x, 11, 1.), 1800, 1))
    b = sine(eline(1., (0, 130), (.15, 62), (1, 47))) * dec(1., .8) * ar(N(1.), .002)
    return verb(mix((y, 0, .9), (sat(b, 2), .03, .55), (cloud(.5, 90, 1500, 8000, .002, env=line(.5, (0, 1), (1, 0))) * .05, .01)), 3.4, .3, .5, 1.8)

@snd('Jaapuikko', 'Icicle Snap')
def _():
    y = strike([2140, 3370, 5210, 7630, 10100], [.09, .13, .07, .05, .03], [.6, 1, .7, .5, .4], .25, .5, 1500, 16000, .8)
    z = strike([2890, 4710, 8240], [.05, .06, .03], [1, .7, .5], .12, .3, 2500, 16000, .7)
    return verb(mix((pan(y, -.1), 0), (pan(z, .5), .017, .45), (pan(z, -.6), .038, .2)), .5, .16, .2, .5)

@snd('Riite', 'Thin Ice Crackle')
def _():
    e = eline(.7, (0, 1), (.2, .45), (1, .01)); y = cloud(.7, 420, 1800, 12000, .003, 22, e)
    return verb(mix((E(y, e), 0), (disperse(hit(1, 800, 14000), 1.8, .2), 0, .25)), .6, .15, .2, .6)

@snd('Pakkanen', 'Frozen Tree Pop')
def _():
    y = strike([310, 742, 1180, 1930, 3400], [.05, .06, .045, .03, .02], [1, .9, .7, .6, .4], .15, 1.2, 200, 9000, .9)
    return verb(sat(y, 1.8), 1.7, .26, .6, 1.8, .018)

@snd('Halla', 'Frost Shimmer Tick')
def _():
    f = [hz(m) for m in (101, 104, 108, 113)]
    y = strike([f[0] / 2] + f + [9100], [.4, .35, .3, .22, .15, .04], [.8, .7, .5, .3, .2, .3], .5, .4, 2500, 15000, .6)
    return verb(chorus(y, 1.3, .001, .005, .7), 1.4, .3, .1, .8)

@snd('Ahtojaa', 'Pack Ice Groan')
def _():
    d = 2.6; f = eline(d, (0, 58), (.3, 96), (.55, 71), (.8, 122), (1, 64)) * np.exp(.12 * wander(d, 12))
    s = np.sign(np.sin(2 * np.pi * phase(f))) * .2 + noise(d) * .5 * (np.sin(2 * np.pi * phase(f)) > .85)
    b = sum(svf(s, c * np.exp(.12 * wander(d, 3)), 16, 'bp') * g for c, g in ((174, 1), (349, .9), (622, .8), (1130, .6), (2210, .4), (3800, .25)))
    e = line(d, (0, 0), (.06, .8), (.4, .6), (.6, 1), (1, 0))
    return verb(mix((wide(E(sat(norm(b), 2.4), e), 14, .7), 0), (cloud(d, 60, 1200, 7000, .004, env=e) * .03, 0)), 2.8, .3, .5, 1.6)

@snd('Kohva', 'Slush Scrunch')
def _():
    d = .32; e = line(d, (0, 0), (.08, 1), (.35, .4), (.5, .9), (1, 0)) ** 1.5
    y = cloud(d, 2600, 900, 7000, .0025, 26, e, .8); y2 = steam(d, e, 1400, .8, 0)
    return verb(mix((norm(E(y, e)), 0), (norm(y2), 0, .3)), .35, .1, .4, .6)

@snd('Lumikenka', 'Snowshoe Step')
def _():
    o = []
    for i, (s, g, c) in enumerate(((0, 1, 600), (.085, .7, 1300))):
        d = .16; e = line(d, (0, 0), (.1, 1), (.6, .5), (1, 0))
        sq = svf(noise(d) * (np.sin(2 * np.pi * phase(eline(d, (0, 190), (1, 310)))) > .3), eline(d, (0, c), (1, c * 2.4)), 4, 'bp')
        o += [(E(cloud(d, 3000, c, c * 7, .0015, 20, e, .7), e) * .12, s, g), (wide(E(norm(sq), e), 8), s, g * .55)]
    return verb(mix(*o), .4, .08, .5, .5)

@snd('Jaatikko', 'Glacier Glass Shatter')
def _():
    o = [(hit(4, 300, 15000), 0, .5)]
    for i in range(46):
        s = dsp.rng.exponential(.12); f = dsp.rng.uniform(1700, 7500)
        g = strike([f, f * 2.32, f * 4.2], [.16, .09, .04], [1, .6, .4], .22, .3, 3000, 16000, .3)
        o.append((pan(g, dsp.rng.uniform(-1, 1)), s, .55 * np.exp(-s * 5) * dsp.rng.uniform(.3, 1)))
    return verb(mix(*o), 1.8, .22, .15, 1.1)

@snd('Peilijaa', 'Mirror Ice Ping F')
def _():
    y = lp(disperse(hit(.7, 1500, 16000), 2.2, .2), 3500, 1); b = bell(hz(89), 1.6, 1.3, 'glass', 3)
    return verb(mix((norm(y), 0, .7), (b, .012, .35)), 2.6, .32, .2, 1.4)

# ===================================================================== METSA / FOREST

def wood(f, d=.18, t=.07, hard=1., rs=(1, 2.42, 3.9, 5.1, 7.3)):
    return strike([f * r for r in rs], [t, t * .7, t * .45, t * .3, t * .2], [1, .55 * hard, .4 * hard, .3 * hard, .2 * hard], d, 1.2, 250, 8000, .5 * hard)

@snd('Risu', 'Dry Twig Snap')
def _():
    y = cloud(.05, 900, 1200, 9000, .002, 14, line(.05, (0, .4), (1, 1)))
    return verb(mix((norm(y), 0, .35), (pan(wood(980, .1, .03, 1.4), .1), .048), (pan(wood(1730, .06, .018, 1.4), -.4), .061, .5)), .45, .12, .5, .8)

@snd('Tikka', 'Woodpecker Burst')
def _():
    o = []; s = 0; g = .045
    for i in range(11):
        o.append((pan(wood(690 * (1 + .015 * dsp.rng.standard_normal()), .12, .045, .7 + .4 * dsp.rng.random()), -.35 + .07 * i), s, (.35 + .65 * np.sin(np.pi * (i + 1.5) / 12)))); s += g; g *= .985
    return verb(mix(*o), 1.5, .3, .65, 1.8, .014)

@snd('Kelo', 'Hollow Pine Knock')
def _():
    y = wood(318, .4, .16, .8); c = svf(pad(hit(3, 100, 2500), .3), 205, 14, 'bp')
    return verb(sat(mix((y, 0), (norm(c), .001, .5)), 1.5), .8, .2, .7, 1.2)

@snd('Tuohi', 'Birch Bark Tear')
def _():
    d = .42; r = eline(d, (0, 55), (.5, 210), (1, 420)); p = phase(r * np.exp(.3 * wander(d, 30))) % 1
    x = noise(d) * np.exp(-p * 9); e = line(d, (0, .2), (.75, 1), (.93, .9), (1, 0))
    y = svf(x, eline(d, (0, 900), (1, 4200)), 1.6, 'bp') + .4 * svf(x, 2600, 5, 'bp')
    return verb(wide(E(norm(y), e), 6, .8), .4, .1, .4, .6)

@snd('Kapy', 'Pinecone Tumble')
def _():
    o = []; s = 0; g = .15
    for i in range(9):
        o.append((pan(wood(dsp.rng.uniform(1100, 1900), .08, .02, 1.1), dsp.rng.uniform(-.8, .8)), s, .86 ** i * dsp.rng.uniform(.6, 1))); s += g; g *= .76
    return verb(mix(*o), .5, .14, .5, .8)

@snd('Kirves', 'Axe Thunk')
def _():
    b = drum(92, .3, .16, 1.1, .5); m = metal(1640, .5, .3, 14, 5, 7, .7)
    return verb(sat(mix((b, 0), (wood(420, .2, .06, 1.3), .001, .7), (m, 0, .16), (norm(cloud(.09, 700, 1500, 8000, .002)), .012, .12)), 1.8), .7, .16, .65, 1.2)

@snd('Naava', 'Moss Brush Whisper')
def _():
    d = .5; e = np.sin(np.pi * np.linspace(0, 1, N(d)) ** .6) ** 2
    y = steam(d, e, eline(d, (0, 1800), (.4, 5200), (1, 2600)), .8, 1); y += E(cloud(d, 900, 2500, 11000, .001, env=e), e) * .06
    return verb(y, .6, .15, .4, .7)

@snd('Kovakuoriainen', 'Beetle Shell Click')
def _():
    o = [(pan(strike([2650, 4120, 6900, 9800], [.018, .014, .01, .006], [1, .8, .6, .5], .05, .3, 2000, 15000, .9), p), s, g) for s, g, p in ((0, .5, -.5), (.021, 1, 0), (.034, .35, .55))]
    return verb(mix(*o), .22, .08, .3, .3)

@snd('Kanto', 'Stump Tom F')
def _():
    return verb(sat(mix((drum(hz(41), .7, .42, .5, .35), 0), (wood(420, .2, .05, .8), 0, .35)), 1.7), .9, .18, .7, 1.2)

@snd('Hirvi', 'Antler Rattle')
def _():
    o = []
    for i in range(13):
        s = i * .031 * (1 + .12 * dsp.rng.standard_normal()); o.append((pan(wood(dsp.rng.choice([820, 1130, 1490]) * dsp.rng.uniform(.97, 1.03), .12, .04, 1.2), np.sin(i * 1.7) * .8), abs(s), np.exp(-((i - 3) / 5) ** 2)))
    return verb(mix(*o), .7, .18, .5, 1)

@snd('Rummutus', 'Grouse Wing Drumroll')
def _():
    o = []; s = 0; g = .19
    for i in range(20):
        w = sine(eline(.07, (0, 105), (1, 58))) * np.sin(np.pi * np.linspace(0, 1, N(.07))) ** 2 + .15 * bp(noise(.07), 300, 1600) * np.hanning(N(.07))
        o.append((wide(sat(w, 2), 10, .6), s, .4 + .6 * i / 20)); s += g; g = max(.034, g * .865)
    return verb(mix(*o), 1.1, .2, .7, 1.4)

# ===================================================================== SAUNA / STEAM, WATER, HEAT

@snd('Loyly', 'Steam Burst')
def _():
    d = 1.5; e = eline(d, (0, .02), (.02, 1), (.15, .5), (1, .003)); y = steam(d, e, eline(d, (0, 2600), (.05, 7200), (1, 3200)), .6, 1.4)
    w = sum(np.interp(np.arange(N(.12)), np.arange(N(.12)), bubble(f, .12, .8)) for f in (320, 510)) * .15
    return verb(mix((norm(y), 0), (w, 0), (sine(90, .15) * dec(.15, .12), 0, .25)), 1.3, .2, .6, 1.1)

@snd('Kiuas', 'Hot Stone Sizzle')
def _():
    d = 1.1; e = eline(d, (0, .3), (.03, 1), (.3, .35), (1, .004)); o = E(cloud(d, 2400, 2200, 13000, .0012, 30, e), e)
    p = [(pan(bubble(dsp.rng.uniform(700, 2600), .02, 2.5), dsp.rng.uniform(-1, 1)), dsp.rng.random() ** 2 * .8, .16) for _ in range(26)]
    return verb(mix((norm(o), 0, .8), (norm(steam(d, e, 6500, .7, 0)), 0, .35), *p), .5, .1, .5, .7)

@snd('Vihta', 'Birch Whisk Slap')
def _():
    o = []
    for i in range(16):
        s = abs(dsp.rng.normal(.02, .016)); o.append((pan(bp(noise(.03), dsp.rng.uniform(700, 1500), dsp.rng.uniform(4000, 11000), 1) * dec(.03, .022), dsp.rng.uniform(-.9, .9)), s, dsp.rng.uniform(.3, 1)))
    sw = steam(.1, line(.1, (0, 0), (.8, 1), (1, 0)) ** 2, eline(.1, (0, 900), (1, 3800)), 1.2, 0)
    return verb(sat(mix((norm(sw), 0, .3), (norm(mix(*o)), .07), (drum(170, .12, .06, .4, .2), .085, .4)), 1.6), .45, .16, .6, .6)

@snd('Kauha', 'Copper Ladle Clank')
def _():
    m = metal(705, 1.1, .8, 18, 7, 21, .6)
    return verb(chorus(mix((m, 0), (metal(1210, .4, .25, 10, 5, 4, .5), .043, .3), (wood(260, .1, .04), 0, .25)), 4., .0004, .003, .3), .6, .15, .6, .8)

@snd('Pisara', 'Tuned Drip F')
def _():
    b = mix((pan(bubble(hz(77), .11, .35), -.1), 0), (pan(bubble(hz(84), .07, .6), .4), .052, .45), (hit(.5, 3000, 14000) * .1, 0))
    return verb(echo(b, .119, .45, 5, .3, 500, 5000), 1.8, .3, .4, 1.3)

@snd('Kylma_Vesi', 'Plunge Splash')
def _():
    d = .9; e = eline(d, (0, .05), (.02, 1), (.12, .4), (1, .004)); o = [(pan(bubble(np.exp(dsp.rng.uniform(5.5, 7.6)), dsp.rng.uniform(.02, .07), 1.5), dsp.rng.uniform(-1, 1)), .02 + dsp.rng.exponential(.14), dsp.rng.uniform(.05, .3)) for _ in range(75)]
    return verb(mix((norm(steam(d, e, eline(d, (0, 900), (.05, 3600), (1, 1500)), .5, 1)), 0, .6), (sat(sine(eline(.2, (0, 150), (1, 55))) * dec(.2, .17), 2), 0, .6), *o), .9, .15, .6, 1)

@snd('Hiillos', 'Ember Pops')
def _():
    d = 1.3; o = [(cloud(d, 130, 600, 6000, .003, 16, heavy=1.1), 0, .16)]
    for i in range(6): o.append((pan(strike([dsp.rng.uniform(350, 900), 2100, 4700], [.03, .02, .01], [1, .7, .5], .06, .8, 300, 12000, 1), dsp.rng.uniform(-.8, .8)), dsp.rng.random() * .95, dsp.rng.uniform(.4, 1)))
    return verb(mix(*o), .6, .14, .7, .8)

@snd('Hengahdys', 'Hot Breath Out')
def _():
    d = .8; e = np.sin(np.pi * np.linspace(0, 1, N(d)) ** .45) ** 1.7; x = noise(d) * np.exp(.3 * wander(d, 30))
    y = formant(x, 'aou', d, 1.05, 5.) + .15 * bp(x, 2500, 9000, 1)
    return verb(wide(E(norm(y), e), 11, .8), 1.1, .2, .5, 1)

@snd('Hoyry', 'Pressure Valve Release')
def _():
    d = .65; e = eline(d, (0, 1), (.55, .5), (.7, .06), (1, .003)); y = steam(d, e, eline(d, (0, 8800), (.6, 3800), (1, 700)), 1.3, .3)
    wh = E(svf(noise(d), eline(d, (0, 3100), (.6, 2250), (1, 900)), 30, 'bp'), e)
    return verb(sat(mix((norm(y), 0), (norm(wh), 0, .3), (metal(840, .3, .12, 12, 6, 9), 0, .4)), 1.6), 1., .2, .5, 1.1)

@snd('Lauteet', 'Bench Creak')
def _():
    d = .75; r = eline(d, (0, 42), (.4, 95), (.7, 130), (1, 60)) * np.exp(.25 * wander(d, 18)); p = phase(r)
    x = np.zeros(N(d)); x[np.where(np.diff(np.floor(p)) > 0)[0]] = 1; x *= np.exp(.4 * wander(d, 40))
    y = sum(svf(x, c, q, 'bp') * g for c, q, g in ((410, 12, 1), (870, 18, 1), (1420, 20, .8), (2350, 16, .7), (3900, 12, .5)))
    return verb(wide(E(norm(y), line(d, (0, 0), (.1, .7), (.7, 1), (1, 0))), 5, .5), .5, .16, .6, .7)

# ===================================================================== SUO / SWAMP

@snd('Suokaasu', 'Swamp Gas Bubbles')
def _():
    o = []
    for i in range(24):
        s = dsp.rng.random() ** 1.3 * .75; f = np.exp(dsp.rng.uniform(5.0, 6.9)); o.append((pan(bubble(f, 30 / f + .02, dsp.rng.uniform(.8, 3)), dsp.rng.uniform(-.8, .8)), s, dsp.rng.uniform(.25, 1)))
    return verb(sat(norm(mix(*o)), 2), .8, .16, .6, 1)

@snd('Rahka', 'Peat Squelch')
def _():
    d = .28; x = supersaw(eline(d, (0, 88), (1, 58)), 3, .3).mean(1) * .5 + noise(d) * .5
    f = eline(d, (0, 260), (.25, 2300), (.45, 600), (.7, 1500), (1, 240)); y = svf(x, f, 8, 'bp') + .6 * svf(x, f * 1.9, 10, 'bp')
    e = line(d, (0, 0), (.05, 1), (.45, .5), (.7, .8), (1, 0))
    return verb(wide(sat(E(norm(y), e), 3), 6, .5), .35, .1, .5, .5)

@snd('Sammakko', 'Frog Glitch Croak')
def _():
    d = .36; r = eline(d, (0, 38), (.6, 74), (1, 52)); p = phase(r) % 1; x = np.exp(-p * 7) * (.6 * noise(d) + saw(eline(d, (0, 210), (1, 290))))
    y = formant(x, 'aoe', d, .85, 8); z = crush(y, 7, 9000)
    return verb(wide(sat(E(norm(y + .35 * z), line(d, (0, 0), (.1, 1), (.8, .8), (1, 0))), 2.2), 7, .5), .7, .18, .6, 1)

@snd('Hyttynen', 'Mosquito Flyby')
def _():
    d = 1.4; u = np.linspace(-1, 1, N(d)); v = u * 5; dist = np.sqrt(v ** 2 + .25)
    f = 610 * (1 - .055 * v / dist) * 2 ** ((.35 * wander(d, 9) + .15 * wander(d, 45)) / 12)
    y = lp(pulse(f, .22), 7500, 1) * (1 + .25 * wander(d, 70)); y = hp(y, 500) + .4 * sine(f * 2.003)
    e = (.5 / dist) * ar(N(d), .15, .2)
    return verb(pan(y * e, np.clip(v / 1.7, -1, 1)), .5, .06, .4, .7)

@snd('Sudenkorento', 'Dragonfly Wing Flutter')
def _():
    d = .7; r = 33 + 14 * wander(d, 6); g = np.clip(np.sin(2 * np.pi * phase(r)), 0, 1) ** 3
    x = bp(noise(d), 1300, 11000, 1) + .5 * bp(noise(d), 180, 700); e = np.sin(np.pi * np.linspace(0, 1, N(d)) ** .8) ** 1.5
    return verb(pan(norm(x * g) * e, .9 * np.sin(np.linspace(-2.2, 2.6, N(d)))), .4, .1, .4, .6)

@snd('Lumme', 'Lily Pad Plop')
def _():
    y = mix((bubble(210, .16, 1.8), 0), (pan(bubble(480, .07, 1.2), .5), .07, .4), (pan(bubble(760, .05, 1.5), -.5), .11, .22), (lp(hit(4, 100, 2500), 1800), 0, .5))
    return verb(sat(y, 1.6), .9, .2, .6, 1.2)

@snd('Heinasirkka', 'Grasshopper Rasp')
def _():
    d = .5; g = np.zeros(N(d))
    for k in range(6):
        for j in range(9):
            s = N(k * .078 + j * .0052); h = N(.004); g[s:s + h] += np.exp(-np.linspace(0, 5, h)) * (.4 + .6 * j / 9)
    x = noise(d); y = svf(x, 5900, 7, 'bp') + .8 * svf(x, 8300, 9, 'bp') + .3 * svf(x, 3300, 5, 'bp')
    return verb(wide(norm(y * g), 4, .8), .5, .12, .3, .8)

@snd('Juolukka', 'Rubber Berry Bounce')
def _():
    o = []; s = 0; g = .13
    for i in range(7):
        b = 1 + .9 * np.exp(-T(.12) / .012); o.append((pan(strike([260 + 22 * i, 545 + 40 * i, 1190], [.09, .05, .02], [1, .5, .25], .12, 1.5, 200, 4000, .35, b), .5 * (-1) ** i), s, .82 ** i)); s += g; g *= .8
    return verb(sat(mix(*o), 1.8), .4, .12, .5, .6)

@snd('Virvatuli', 'Will o Wisp')
def _():
    d = 1.6; f = hz(77) * 2 ** ((wander(d, 5) * 5 + wander(d, 16) * 1.5) / 12); e = np.hanning(N(d)) ** .7
    y = fm(f, 1.41, .5 + .5 * wander(d, 6)) + .4 * bp(noise(d), 2000, 9000) * np.abs(wander(d, 30))
    y = pan(norm(y) * e * (.6 + .4 * np.sin(2 * np.pi * phase(eline(d, (0, 7), (1, 19))))), .9 * wander(d, 3))
    return verb(chorus(y, 1.1, .002, .008, .8), 2.4, .5, .3, 1.5)

# ===================================================================== REVONTULET / AURORA (swells that end on the beat)

def swell(x, d, p=2.2): return E(st(x)[:N(d)], np.linspace(0, 1, N(d)) ** p)

@snd('Revontuli', 'Shimmer Swell Fm', 'to', beats=4, bpm=126)
def _():
    d = 4 * 60 / 126; o = [(kantele(hz(m), 2.5), i * .03, .5) for i, m in enumerate((65, 68, 72, 75, 79))]
    c = mix(*o)[N(.15):N(.9)]; w = stretch(c, d); up = stretch(semis(c, 12), d); g = grains(semis(c, 12), d, 900, (.06, .2), (0, 7, 12), dens=lambda u: .15 + u)[:N(d)]
    return swell(verb(mix((w, 0, .7), (E(up, np.linspace(0, 1, N(d))), 0, .5), (norm(g), 0, .4)), 1.5, .3, .15)[:N(d)], d, 1.8)

@snd('Kaamos', 'Reverse Kantele Pull', 'to', beats=4, bpm=126)
def _(): return rev(verb(mix((kantele(hz(53), 2.5, .7), 0), (kantele(hz(65), 2.5, .8), 0, .6), (kantele(hz(72), 2.5), .06, .4)), 2.4, .7, .3, 1.5)[:N(4 * 60 / 126)])

@snd('Sini', 'Reverse Ice Suck', 'to', beats=2, bpm=135)
def _(): return rev(verb(mix((raw('Railo'), 0), (raw('Riite'), 0, .5)), 1.1, .6, .2, 1.2)[:N(2 * 60 / 135)])

@snd('Aurinkotuuli', 'Solar Wind Rise', 'to', beats=8, bpm=126)
def _():
    d = 8 * 60 / 126; u = np.linspace(0, 1, N(d)); a = np.stack([noise(d), noise(d)], 1)
    y = svf(a, eline(d, (0, 250), (.7, 2600), (1, 9500)), .8 + u * 3, 'bp'); z = svf(a, eline(d, (0, 400), (1, 5200)) * np.exp(.3 * wander(d, 4)), 14, 'bp')
    tr = .5 + .5 * np.sin(2 * np.pi * phase(eline(d, (0, 2.1), (1, 16.8)))); w = stretch(raw('Halla'), d)
    return E(mix((norm(y), 0, .7), (E(norm(z), .4 + .6 * tr), 0, .5), (w, 0, .5)), u ** 2.1)

@snd('Magneetti', 'Magnetic Field Whistlers')
def _():
    o = [(cloud(1.8, 130, 1500, 7000, .001, heavy=1.2) * .04, 0)]
    for s, D, p, g in ((0, 13, -.6, 1), (.32, 17, .7, .7), (.71, 11, .1, .5)):
        x = np.zeros(N(.01)); x[3] = 1; o.append((pan(norm(lp(bp(disperse(x, D, .4, 9000), 500, 6000), 1300, 1)), p), s, g))
    return verb(chorus(mix(*o), .7, .002, .006, .6), 2., .35, .4, 1.4)

@snd('Hohde', 'Halo Choir Swell Fm', 'to', beats=4, bpm=135)
def _():
    d = 4 * 60 / 135; o = [(pan(voice(hz(m) * (1 + .003 * j), 'uoa', d, 1.2), p), 0, .5) for j, (m, p) in enumerate(((65, -.7), (72, .7), (77, -.3), (80, .4), (53, 0)))]
    v = mix(*o); return swell(verb(mix((v, 0, .6), (stretch(v, d), 0, .6), (hp(stretch(semis(v, 12), d), 2500), 0, .4)), 1.2, .4, .2)[:N(d)], d, 1.7)

@snd('Railakka', 'Granular Reverse Tick Rush', 'to', beats=2, bpm=126)
def _():
    d = 2 * 60 / 126; s = mix((raw('Jaapuikko'), 0), (raw('Kovakuoriainen'), .2), (raw('Halla'), .3))
    g = grains(s, d, 420, (.006, .035), (0, 5, 7, 12), dens=lambda u: u ** 1.7, rev=.7)[:N(d)]
    return swell(mix((norm(g), 0), (norm(rev(cut(verb(raw('Halla'), 1, .8), d))), 0, .4)), d, 1.4)

@snd('Avaruus', 'Cosmic Bloom F')
def _():
    d = 3.2; s = mix(*[(bell(hz(m), 2, 1.8, 'glass', 2), 0, .5) for m in (65, 72, 80)])
    e = line(d, (0, 0), (.25, 1), (.5, .6), (1, 0)) ** 1.6; y = stretch(s, d, .12)
    return verb(chorus(E(mix((y, 0), (hp(stretch(semis(s, 12), d), 1500), 0, .5)), e), .4, .003, .01, .6), 2.5, .4, .2, 1.6)

@snd('Kuura', 'Falling Frost Sparkle')
def _():
    o = []
    for i in range(34):
        s = i * .042 + dsp.rng.uniform(0, .02); m = 113 - i * .75; m = min((53, 56, 58, 60, 63), key=lambda k: abs((m - k + 6) % 12 - 6)) + 12 * round((m - 58) / 12)
        o.append((pan(strike([hz(m), hz(m) * 2.76], [.14, .06], [1, .4], .2, .3, 4000, 16000, .3), dsp.rng.uniform(-1, 1)), s, np.exp(-i / 16) * dsp.rng.uniform(.4, 1)))
    return verb(mix(*o), 2.2, .35, .1, 1.3)

# ===================================================================== TAIKA / TUNED MAGIC

@snd('Kantele', 'Kantele Harmonic F')
def _(): return verb(mix((kantele(hz(65), 3, .5, 2.4), 0), (kantele(hz(77), 2.5, .8, 1.5), .001, .45)), 2.2, .22, .4, 1.3)

@snd('Vainamoinen', 'Kantele Strum Fm')
def _(): return verb(mix(*[(kantele(hz(m), 3, .65, 2.6), i * .021 * (1 + .1 * i), .8 - .05 * i) for i, m in enumerate((53, 60, 63, 65, 68, 72, 75))]), 2.6, .24, .4, 1.5)

@snd('Louhi', 'Bent Kantele Dive')
def _():
    k = mix((kantele(hz(65), 2.5, .8), 0), (kantele(hz(71), 2.5, .8), .015, .7)); n = N(1.9)
    y = warp(k, np.interp(np.arange(n) / n, (0, .08, .3, .6, 1), (1, 1, .8, .52, .3)))
    return verb(sat(y, 1.8), 2.4, .32, .5, 1.6)

@snd('Jouhikko', 'Bowed Lyre Scrape F')
def _():
    d = 1.1; e = line(d, (0, 0), (.04, 1), (.5, .7), (1, 0)); y = bowed(hz(53), d, .7) + .55 * bowed(hz(60), d, .5)
    return verb(wide(E(norm(y), e), 10, .6), 1.8, .24, .5, 1.3)

@snd('Porokello', 'Reindeer Bell')
def _():
    y = mix((bell(870, 1.4, .9, 'cow', 4), 0), (bell(870, .8, .5, 'cow', 4), .13, .35), (cloud(.25, 50, 2500, 9000, .004), .01, .04))
    return verb(sat(y, 1.4), 1.5, .2, .4, 1.4)

@snd('Sampo', 'Magic Mill Gong F')
def _():
    g = mix((bell(hz(41), 5, 4.2, 'plate', 1.1), 0), (metal(hz(53), 4, 2.6, 34, 11, 5, .9), 0, .7)); w = E(hp(stretch(g[:N(1.2)], 5), 900), eline(5, (0, .02), (.12, 1), (1, .01)))
    return verb(mix((sat(g, 1.6), 0), (norm(w), 0, .3)), 3.2, .22, .5, 1.8)

@snd('Ukko', 'Thunder Kettle F')
def _():
    y = mix((drum(hz(41), 1.6, 1.1, .25, .3), 0), (bell(hz(53), 1.5, .9, 'tube', 1.5), 0, .28)); return verb(sat(y, 2), 2., .24, .7, 1.7)

@snd('Kellokukka', 'Bluebell Cascade Fm')
def _():
    o = [(pan(bell(hz(m), 1.4, 1.1, 'glass', 2.5).mean(1), .85 * np.sin(i * 2.1)), i * 60 / 126 / 4, .8 * .9 ** i) for i, m in enumerate((89, 84, 92, 87, 80, 84, 77))]
    return verb(mix(*o), 2.4, .32, .25, 1.4)

@snd('Lasi', 'Bowed Glass Haze C')
def _():
    d = 2.6; o = []
    for m, p, g in ((72, -.5, 1), (79, .6, .6), (84, 0, .45)):
        x = noise(d); y = sum(svf(x, hz(m) * r * 2 ** (.04 * wander(d, 4) / 12), 260 / (1 + i), 'bp') * a for i, (r, a) in enumerate(((1, 1), (2.32, .5), (4.25, .3))))
        o.append((pan(norm(y), p), 0, g))
    return verb(E(mix(*o), np.hanning(N(d)) ** .8), 2.6, .4, .3, 1.5)

@snd('Aino', 'Water Harp Pluck C')
def _():
    k = kantele(hz(72), 1.8, .6, 1.4); u = T(1.6); w = warp(k, 1 + .035 * np.sin(2 * np.pi * 6.5 * u) * np.exp(-u * 1.5) + .12 * np.exp(-u * 40))
    return verb(mix((w, 0), (bubble(hz(72), .09, .8), 0, .35), (pan(bubble(hz(84), .05, .8), .6), .09, .2)), 2., .3, .35, 1.3)

@snd('Tuonela', 'Dark Dub Stab Fm')
def _():
    d = .5; o = supersaw(np.full(N(d), hz(53)), 5, .14) * .7
    for m in (56, 60, 63, 67): o = o + supersaw(np.full(N(d), hz(m)), 5, .14)
    y = svf(norm(o), eline(d, (0, 2600), (.15, 900), (1, 260)), 1.6) * dec(d, .42)[:, None]; y = chorus(sat(y, 2.4), .5, .003, .01, .7)
    return verb(echo(mix((y, 0), (norm(raw('Kelo')), 0, .12)), 60 / 126 * .75, .62, 8, .45, 260, 2600, True, 1.5, .001), 2.2, .28, .7, 1.5)

# ===================================================================== HENGET / SPIRITS (voices and animals)

@snd('Kuikka', 'Loon Call')
def _():
    d = 1.5; f = eline(d, (0, 560), (.12, 610), (.2, 1020), (.55, 1090), (.68, 1060), (.8, 690), (1, 610)) * 2 ** (.12 * np.sin(2 * np.pi * 6 * T(d)) / 12)
    y = sine(f) + .22 * sine(f * 2) + .1 * sine(f * 3) + .05 * bp(noise(d), 600, 3000)
    e = line(d, (0, 0), (.06, .5), (.2, .8), (.4, 1), (.7, .7), (1, 0))
    return verb(sat(y * e, 1.3), 4., .55, .55, 2.2, .03)

@snd('Loitsu', 'Spell Whisper')
def _():
    d = .75; x = noise(d) * np.exp(.3 * wander(d, 40)); y = formant(x, 'iaoei', d, 1.1, 7); s = bp(noise(d), 5200, 11000)
    e = np.zeros(N(d)); se = np.zeros(N(d))
    for a, b in ((0, .13), (.19, .3), (.36, .42), (.48, .72)): e[N(a):N(b)] += np.hanning(N(b) - N(a))
    for a, b in ((.12, .2), (.41, .49)): se[N(a):N(b)] += np.hanning(N(b) - N(a))
    y = norm(y * e) + .5 * norm(s * se)
    return verb(mix((pan(y, -.7), 0), (pan(semis(y, -3), .7), .018, .7), (y, .009, .4)), 1.6, .3, .35, 1.3)

@snd('Noita', 'Witch Vox Chop')
def _():
    d = .34; v = voice(eline(d, (0, hz(63)), (.2, hz(65)), (.8, hz(65)), (1, hz(60))), 'iae', d, 1.2); e = line(d, (0, 0), (.04, 1), (.6, .8), (1, 0)); v = v * e
    y = mix((v, 0), (pan(semis(v, 12)[:N(.17)], .6), .02, .3), (pan(semis(v, -12), -.4), 0, .35))
    return verb(echo(sat(y, 1.8), 60 / 126 / 2 * 1.5, .5, 5, .35, 400, 4000), 1.8, .28, .4, 1.2)

@snd('Joiku', 'Throat Chant F')
def _():
    d = 1.3; v = voice(hz(41), 'uoaeiu', d, .92, .1) + .6 * voice(hz(53), 'uoaeiu', d, .95); s = voice(hz(29) * 1.0, 'oao', d, .9); ov = svf(saw(np.full(N(d), hz(41))), eline(d, (0, 700), (.5, 1750), (1, 870)), 45, 'bp')
    return verb(wide(sat(E(norm(v + .5 * s + .3 * norm(ov)), line(d, (0, 0), (.06, 1), (.8, .8), (1, 0))), 2), 12, .6), 1.6, .22, .6, 1.4)

@snd('Peikko', 'Troll Mutter')
def _():
    d = .95; f = 74 * 2 ** (wander(d, 6) * 4 / 12); v = voice(f, 'oraoeruo', d, .72, .2); g = np.clip(.55 + wander(d, 9), 0, 1) ** 1.3
    y = sat(norm(v * g) * (1 + .5 * np.sin(2 * np.pi * phase(f / 2))), 3); return verb(wide(E(y, ar(N(d), .02, .15)), 9, .6), .9, .16, .6, 1.1)

@snd('Susi', 'Distant Wolf Layer')
def _():
    d = 2.4; o = []
    for m, s, p, g in ((65, 0, -.4, 1), (68, .35, .6, .55), (72, .7, .1, .35)):
        f = eline(d, (0, hz(m - 7)), (.18, hz(m)), (.65, hz(m) * .985), (1, hz(m - 6))); y = voice(f, 'uou', d, 1., .1) + .5 * sine(f); o.append((pan(lp(norm(y), 2600) * line(d, (0, 0), (.15, .8), (.6, 1), (1, 0)), p), s, g))
    return verb(mix(*o), 4., .6, .7, 2.2, .04)

@snd('Menninkainen', 'Goblin Giggle Glitch')
def _():
    o = []; s = 0
    for i in range(8):
        d = .07; f = eline(d, (0, 520 - 22 * i), (1, 390 - 20 * i)); v = voice(f, 'ea', d, 1.5) * np.hanning(N(d)) ** .6
        o.append((pan(crush(v, 6, 13000) * .4 + v, .8 * (-1) ** i), s, .7 + .3 * np.sin(i))); s += .083 * (1 - .035 * i)
    return verb(mix(*o), .9, .2, .3, 1)

@snd('Hiisi', 'Demon Inhale', 'to', beats=2, bpm=135)
def _():
    d = 2 * 60 / 135; u = np.linspace(0, 1, N(d)); x = noise(d); y = formant(x, 'uoae', d, .8, 5) + .3 * voice(eline(d, (0, 60), (1, 140)), 'uoa', d, .7, .5)
    return E(wide(mix((sat(norm(y), 2), 0), (norm(rev(cut(raw('Hengahdys'), d))), 0, .3)), 12, .8), u ** 1.9)

@snd('Keiju', 'Fairy Formant Sprinkle')
def _():
    o = []
    for i in range(12):
        d = dsp.rng.uniform(.05, .11); m = dsp.rng.choice([77, 80, 84, 87, 89, 92]); v = voice(np.full(N(d), hz(m)), dsp.rng.choice(['ia', 'ui', 'ye', 'ae']), d, 1.6) * np.hanning(N(d)) ** .7
        o.append((pan(v, dsp.rng.uniform(-1, 1)), i * 60 / 126 / 8 * dsp.rng.choice([1, 1, 1.5]), dsp.rng.uniform(.3, 1)))
    return verb(mix(*o), 2.2, .42, .2, 1.3)

# ===================================================================== TEHDAS / FACTORY

@snd('Jaanmurtaja', 'Icebreaker Hull Slam')
def _():
    m = metal(83, 3., 1.7, 40, 26, 31, .7); s = sine(eline(1.4, (0, 120), (.08, 52), (1, 41))) * dec(1.4, 1.2) * ar(N(1.4), .001)
    return verb(mix((sat(m, 2.5), 0, .7), (sat(s, 2.2), 0, .8), (raw('Jaatikko'), .02, .22), (norm(cloud(.4, 500, 300, 5000, .005, env=eline(.4, (0, 1), (1, .02)))), 0, .3)), 3., .24, .6, 1.8)

@snd('Sahalaitos', 'Sawmill Ricochet')
def _():
    m = metal(930, 1.2, .8, 22, 8, 77, .8); n = N(1.); w = warp(m, np.interp(np.arange(n) / n, (0, 1), (1.7, .55)))
    return verb(echo(sat(w, 2), .083, .6, 7, .4, 500, 7000), 1.5, .22, .4, 1.2)

@snd('Rele', 'Relay Cluster')
def _():
    o = []
    for s, g, f in ((0, 1, 1900), (.0085, .5, 2700), (.055, .75, 1500), (.0605, .4, 2300), (.098, .5, 3100)):
        o.append((pan(strike([f, f * 1.71, f * 2.93, 330], [.02, .014, .008, .02], [1, .8, .6, .5], .05, .3, 900, 15000, 1.), dsp.rng.uniform(-.6, .6)), s, g))
    return verb(mix(*o), .3, .12, .4, .5)

@snd('Vasara', 'Anvil Spark')
def _():
    m = metal(1180, 1.4, 1.1, 20, 7, 12, .9); c = E(cloud(.5, 500, 5000, 15000, .001, env=eline(.5, (0, 1), (1, .01))), eline(.5, (0, 1), (1, .05)))
    return verb(sat(mix((m, 0, .7), (drum(130, .2, .1, 1.3, .4), 0, .7), (norm(c), .004, .2)), 1.9), 1.4, .18, .4, 1.1)

@snd('Muuntaja', 'Transformer Arc')
def _():
    d = .8; g = (wander(d, 30) > .05) * 1.; g = lp(g, 400, 1); p = phase(100., d); x = sat(np.sin(2 * np.pi * p), 8) * .4 + noise(d) * np.abs(np.sin(2 * np.pi * p)) ** 6
    y = hp(x, 140) * g; y = y + .7 * svf(y, 2900 * np.exp(.3 * wander(d, 20)), 6, 'bp'); e = eline(d, (0, 1), (.7, .6), (1, .02))
    return verb(wide(sat(E(norm(y), e), 3), 6, .9), .9, .18, .4, 1.1)

@snd('Raitiovaunu', 'Tram Rail Squeal')
def _():
    d = 1.8; o = []
    for f, p, g in ((1480, -.6, 1), (2215, .5, .7), (3390, .1, .45), (742, 0, .5)):
        ff = f * 2 ** ((.6 * wander(d, 2.5) + .08 * wander(d, 50)) / 12); o.append((pan(sine(ff) * np.clip(.5 + wander(d, 6), 0, 1) * (1 + .5 * wander(d, 90)), p), 0, g))
    n = steam(d, np.ones(N(d)), 900, .7, 0); return verb(E(sat(mix(*o, (norm(n), 0, .35)), 1.8), np.hanning(N(d)) ** .7), 2.4, .34, .5, 1.7)

@snd('Pajavasara', 'Pneumatic Stamp')
def _():
    return verb(sat(mix((cut(raw('Hoyry'), .42, .002, .3), .09, .3), (drum(68, .35, .2, 1.8, .6), 0, 1), (metal(390, .5, .22, 24, 12, 55, .8), 0, .5), (raw('Rele'), .0, .3)), 2.4), .9, .16, .6, 1.2)

@snd('Turbiini', 'Turbine Spin Down', 'from', beats=4, bpm=135)
def _():
    d = 4 * 60 / 135; f = eline(d, (0, 880), (.3, 520), (1, 38)); y = supersaw(f, 5, .25) + .5 * supersaw(f * 1.502, 3, .3); y = svf(y, f * 5 + 200, 2.5)
    b = np.stack([noise(d), noise(d)], 1) * (np.sin(2 * np.pi * phase(f / 14)) ** 4)[:, None]; e = line(d, (0, 1), (.7, .7), (1, 0))
    return verb(E(mix((sat(norm(y), 2), 0, .7), (norm(svf(b, f * 6 + 300, 1.2, 'bp')), 0, .6)), e), 1.2, .2, .6)

@snd('Kettinki', 'Chain Drop')
def _():
    o = []
    for i in range(30):
        s = i * .017 + dsp.rng.uniform(0, .012); o.append((pan(metal(dsp.rng.uniform(1500, 3300), .16, .11, 9, 5, i, .8).mean(1), dsp.rng.uniform(-.8, .8)), s, (.35 + .65 * np.sin(np.pi * min(1, (i + 3) / 27))) * dsp.rng.uniform(.4, 1)))
    return verb(sat(mix(*o, (metal(210, .7, .4, 24, 14, 8), .5, .8)), 1.6), 1., .18, .5, 1.2)

@snd('Sumutorvi', 'Fog Horn Techno F')
def _():
    d = 1.5; f = np.full(N(d), hz(29)) * 2 ** (-.6 * np.exp(-T(d) / .05) / 12); y = supersaw(f, 7, .13) + .6 * supersaw(f * 2 ** (7.02 / 12), 5, .1) + .4 * supersaw(f * 2, 5, .1)
    y = svf(y, eline(d, (0, 180), (.08, 1500), (.6, 850), (1, 200)), 1.3); y = .8 * st(y.mean(1)) + .5 * (y - st(y.mean(1)))
    return verb(E(sat(norm(y), 4), line(d, (0, 0), (.02, 1), (.7, .8), (1, 0))), 3., .26, .65, 2.)

# ===================================================================== MYRSKY / STORM (risers, falls, impacts)

@snd('Ukkonen', 'Thunder Sub Impact F')
def _():
    d = 3.; s = sine(eline(d, (0, 160), (.03, 52), (.2, hz(29)), (1, hz(29)))) * dec(d, 2.4) * ar(N(d), .001); r = np.stack([noise(d), noise(d)], 1) * np.exp(wander(d, 12))[:, None]
    rum = svf(r, eline(d, (0, 5000), (.06, 900), (1, 90)), .8) * eline(d, (0, 1), (.1, .5), (1, .008))[:, None]
    return verb(mix((sat(s, 2.2), 0, .85), (sat(norm(rum), 2.4), 0, .55), (raw('Kirves'), 0, .4)), 3.4, .24, .7, 2.)

@snd('Tuisku', 'Blizzard Riser', 'to', beats=16, bpm=126)
def _():
    d = 16 * 60 / 126; u = np.linspace(0, 1, N(d)); w = np.stack([noise(d), noise(d)], 1); c = eline(d, (0, 300), (1, 7000)); o = []
    for k, q in ((1, 5), (1.62, 9), (2.7, 14)): o.append((norm(svf(w, c * k * np.exp(.35 * wander(d, 1.8)), q, 'bp')), 0, .55 / k ** .3))
    t = supersaw(hz(41) * 2 ** (2 * u ** 1.6), 7, .35); t = svf(norm(t), eline(d, (0, 200), (1, 6000)), 2)
    g = .55 + .45 * np.sin(2 * np.pi * phase(126 / 60 * np.interp(u, (0, .5, .5001, .75, .7501, 1), (1, 1, 2, 2, 4, 4))) - np.pi / 2)
    return hp(E(mix(*o, (E(t, u ** 1.5), 0, .4), (E(cloud(d, 200, 3000, 12000, .002, env=u), u) * .03, 0)), (u ** 1.6) * (1 - .6 * u + .6 * u * g)), 90)

@snd('Nousu', 'Scream Spiral Riser', 'to', beats=8, bpm=135)
def _():
    d = 8 * 60 / 135; u = np.linspace(0, 1, N(d)); y = np.zeros((N(d), 2))
    for k in range(7):                      # Shepard spiral: always rising, never arriving
        q = (u * 2.2 + k) % 7; f = 55 * 2 ** q; y += pan(bowed(f, d, .3, 0.) * np.exp(-((q - 3.4 - u) / 1.5) ** 2), .8 * np.sin(k * 2 + u * 9))
    return hp(E(sat(norm(verb(y, 1., .3, .3)[:N(d)]), 2), u ** 1.5 * .97 + .03), 80)

@snd('Putous', 'Rapids Downlifter', 'from', beats=8, bpm=126)
def _():
    d = 8 * 60 / 126; w = np.stack([noise(d), noise(d)], 1) * np.exp(.35 * wander(d, 25))[:, None]; f = eline(d, (0, 11000), (.3, 3200), (1, 140))
    s = sine(eline(d, (0, 420), (.4, 90), (1, 35))) * eline(d, (0, .7), (1, .02)); y = svf(w, f, 1.4) + .6 * svf(w, f * .6 * np.exp(.2 * wander(d, 5)), 9, 'bp')
    return E(mix((norm(y), 0, .8), (s, 0, .35)), eline(d, (0, 1), (.4, .45), (1, .01)))

@snd('Salama', 'Lightning Whip')
def _():
    d = .2; p = steam(d, line(d, (0, 0), (1, 1)) ** 3, eline(d, (0, 700), (1, 6500)), 1.8, 0); c = mix((hit(3, 400, 16000), 0), (hit(5, 200, 9000), .011, .8), (hit(8, 150, 6000), .027, .6), (hit(20, 100, 3500), .05, .5))
    return verb(sat(mix((norm(p), 0, .4), (norm(c), .197)), 2.2), 2.4, .32, .5, 1.9)

@snd('Merituuli', 'Sea Wind Pass')
def _():
    d = 2.2; w = [noise(d), noise(d)]; e = np.hanning(N(d)) ** 1.3; f = eline(d, (0, 350), (.5, 1900), (1, 420))
    y = np.stack([svf(w[i], f * np.exp(.25 * wander(d, 4)), 3, 'bp') + .5 * svf(w[i], f * 2.3 * np.exp(.2 * wander(d, 3)), 12, 'bp') for i in (0, 1)], 1); pp = np.linspace(-1, 1, N(d))
    return verb(E(np.stack([y[:, 0] * np.sqrt((1 - pp) / 2 + .1), y[:, 1] * np.sqrt((1 + pp) / 2 + .1)], 1), e), 1.6, .24, .5, 1.5)

@snd('Hyoky', 'Tidal Reverse to Hit')
def _():
    b = 60 / 126 * 2; h = raw('Ukkonen'); r = rev(verb(hp(h, 200), 1.5, .8, .3)[:N(b)]); return mix((E(r, np.linspace(0, 1, len(r)) ** 1.3), 0, .8), (h, b), (raw('Jaatikko'), b, .25))

@snd('Rae', 'Hailstorm Fill', 'to', beats=4, bpm=126)
def _():
    d = 4 * 60 / 126; o = []; st16 = d / 16
    for i in range(16):
        for j in range(1 if i < 8 else 2 if i < 12 else 4):
            k = [1, 2, 4][0 if i < 8 else 1 if i < 12 else 2]; f = 700 * 2 ** (i / 12) * dsp.rng.choice([1, 1.33, 1.78]); o.append((pan(mix((wood(f, .07, .025, 1.3), 0), (norm(cloud(.03, 700, 2500, 12000, .002)), 0, .25)).mean(1), .9 * np.sin(i * 2.4 + j)), (i + j / k) * st16, .25 + .75 * i / 15))
    return cut(sat(verb(mix(*o), .5, .16, .3), 1.4), d)

@snd('Tyven', 'Vacuum Drop Out', 'to', beats=4, bpm=135)
def _():
    d = 4 * 60 / 135; x = mix((stretch(raw('Tuonela')[N(.01):N(.3)], d), 0, .8), (stretch(raw('Sampo')[N(.01):N(.6)], d), 0, .5), (stretch(raw('Sumutorvi')[N(.05):N(.8)], d), 0, .4)); u = np.linspace(0, 1, N(d))
    y = svf(x, eline(d, (0, 9000), (.8, 500), (1, 130)), 2.5); return E(sat(norm(y), 1.6), np.interp(u, (0, .02, .85, .97, 1), (0, 1, .8, .1, 0)))

# ===================================================================== KAIKU / ECHO AND GLITCH

def chop(x, seq, step):
    """seq holds (source start in steps, length in steps, semitones, reversed, pan)."""
    o = []; s = 0
    for a, l, p, r, pn in seq:
        g = cut(x[N(a * step):], l * step * 2 ** (p / 12), .0008, .003); g = rev(g) if r else g; g = semis(g, p) if p else g
        g = cut(g, l * step, .0008, .003); o.append((E(g, np.ones(len(g))) * np.array([1 - max(0, pn), 1 + min(0, pn)]), s)); s += l * step
    return mix(*o)

@snd('Katkos', 'Buffer Stutter Vox')
def _():
    x = raw('Noita'); s = 60 / 126 / 8; y = chop(x, [(0, 1, 0, 0, -.6), (0, 1, 0, 0, .6), (0, .5, 0, 0, -.8), (0, .5, 3, 0, .8), (0, .5, 7, 0, -.8), (0, .5, 12, 0, .8), (1, 2, 0, 1, 0), (0, .25, 12, 0, .5), (0, .25, 12, 0, -.5), (0, .25, 12, 0, .5), (0, .25, 12, 0, -.5)], s)
    return verb(norm(y), .9, .18, .3)

@snd('Hairio', 'Signal Loss Burst')
def _():
    x = mix((raw('Muuntaja'), 0), (raw('Sahalaitos'), 0, .6)); s = .031; q = [(dsp.rng.integers(0, 16), dsp.rng.choice([.5, 1, 1, 2]), dsp.rng.choice([-12, 0, 0, 7, 12]), dsp.rng.random() < .3, dsp.rng.uniform(-.9, .9)) for _ in range(13)]
    y = chop(x, q, s); return verb(mix((y, 0), (crush(y, 5, 7000), 0, .4)), .4, .1, .3)

@snd('Nauha', 'Tape Stop Strum')
def _():
    k = raw('Vainamoinen'); n = N(1.1); u = np.arange(n) / n; y = warp(k, np.where(u < .35, 1, np.clip(1 - (u - .35) / .6, 0, 1) ** .7) * (1 + .006 * np.sin(2 * np.pi * 7 * u)))
    h = bp(np.stack([noise(1.1), noise(1.1)], 1), 1500, 9000) * .012; return verb(E(lp(sat(y, 2.2) + h, 9000), np.clip((1 - u) / .12, 0, 1)), .7, .1, .5)

@snd('Pirstale', 'Granular Shards')
def _():
    s = mix((raw('Kantele'), 0), (raw('Peilijaa'), 0)); return verb(norm(grains(s, 1.3, 110, (.008, .06), (0, 7, 12, 19, -12), dens=lambda u: (1 - u) ** 1.4, pos=lambda u: u * .3)), 1.4, .26, .2, 1.1)

@snd('Rihma', 'Dub Echo Click Trail')
def _():
    c = mix((raw('Risu'), 0), (raw('Jaapuikko'), .045, .5)); return verb(echo(c, 60 / 126 * .75, .72, 9, .6, 350, 3800, True, 2.5, .0015), 1.8, .28, .6, 1.4)

@snd('Bittisade', 'Bit Rain')
def _():
    o = []
    for i in range(40):
        s = i * .022; x = crush(sine(eline(.03, (0, dsp.rng.uniform(1500, 7000)), (1, dsp.rng.uniform(300, 1500)))) * dec(.03, .025) + .3 * noise(.03) * dec(.03, .008), int(dsp.rng.integers(3, 7)), dsp.rng.uniform(5000, 20000)); o.append((pan(x, dsp.rng.uniform(-1, 1)), s, dsp.rng.uniform(.15, 1) * (1 - i / 48)))
    return verb(mix(*o), .9, .22, .3, .9)

@snd('Ruoste', 'Convolved Rust Drag')
def _():
    y = morph(raw('Tuohi'), metal(310, .8, .5, 30, 12, 44, .7)); return verb(sat(E(y, ar(len(y), .01, .3)), 2.4), 1.2, .18, .5, 1.1)

@snd('Usva', 'Frozen Echo Ghost')
def _():
    k = raw('Kuikka'); d = 2.8; y = stretch(k[N(.2):N(1.6)], d, .3); return verb(E(mix((y, 0), (stretch(semis(k, -12), d, .3), 0, .5)), line(d, (0, 0), (.12, 1), (.5, .6), (1, 0)) ** 1.3), 2.5, .3, .4, 1.6)

@snd('Sirpale', 'Micro Edit Fill', 'to', beats=2, bpm=126)
def _():
    s = 60 / 126 / 4; src = [raw(n) for n in ('Kovakuoriainen', 'Pakkanen', 'Rahka', 'Rele', 'Jaapuikko', 'Lumme', 'Menninkainen', 'Vasara')]
    o = [(cut(semis(src[i], p), l * s, .0004, .006), t * s, g) for i, p, t, l, g in ((1, 0, 0, 1, .9), (0, 0, 1, .5, .7), (0, 5, 1.5, .5, .5), (6, 0, 2, 1, .7), (3, 0, 3, 1, .8), (2, 0, 4, 1, .9), (4, 0, 4.75, .5, .6), (5, 7, 5.25, .75, .8), (4, 7, 6, .33, .7), (4, 3, 6.33, .33, .7), (4, 0, 6.67, .33, .7), (7, 0, 7, 1, .7))]
    return cut(sat(mix(*o), 1.3), 2 * 60 / 126)

@snd('Kaiku', 'Self Oscillating Dub Siren')
def _():
    d = .22; x = svf(saw(eline(d, (0, hz(65)), (1, hz(77)))), 1700, 3) * np.hanning(N(d)) ** .5; y = echo(norm(x), .167, .87, 14, .8, 380, 2700, True, 2.2, .001); n = len(y)
    y = warp(y, np.interp(np.arange(n) / n, (0, .3, .7, 1), (1, 1.02, .8, .6))); y = E(y, ar(len(y), .001, .3)); return verb(y, 1.6, .24, .6, 1.4)

# ===================================================================== LUUPIT / LOOPS

def seq(bpm, hits):
    """hits: (recipe name, sixteenth, gain, semitones, pan, max seconds)"""
    s = 60 / bpm / 4; o = []
    for n, t, g, p, pn, m in hits:
        x = raw(n); x = semis(x, p) if p else x; x = cut(x, m, .0004, m * .3) if m else x
        o.append((x * np.array([1 - max(0, pn), 1 + min(0, pn)]), max(0, t * s), g))
    return mix(*o)

def rnd(names, steps, prob, g=(.3, 1), p=(0,), m=.12, swing=0.):
    r = dsp.rng; return [(r.choice(names), i + (swing if i % 2 else 0), r.uniform(*g), int(r.choice(p)), r.uniform(-.85, .85), m) for i in range(steps) if r.random() < prob]

@snd('Pakkasyo', 'Ice Tick Groove', 'loop', beats=8, bpm=126)
def _(): return verb(seq(126, rnd(['Jaapuikko', 'Kovakuoriainen', 'Halla'], 32, .5, (.12, .55), (0, 0, 5, 7), .09, .16) + [('Pakkanen', t, .7, 0, 0, .3) for t in (3, 14, 19, 27)] + [('Railo', 22, .3, 0, .5, 1.), ('Riite', 30, .3, 0, -.4, .4)]), .7, .1, .3)

@snd('Metsatyo', 'Forest Percussion Groove', 'loop', beats=8, bpm=126)
def _(): return sat(seq(126, [('Kelo', t, g, p, pn, .4) for t, g, p, pn in ((0, .8, 0, 0), (3, .5, 5, .3), (6, .7, 0, 0), (11, .55, 3, -.3), (14, .4, 7, .3), (16, .8, 0, 0), (19, .5, 5, .3), (22, .65, -2, 0), (25, .3, 7, -.3), (27, .55, 3, -.3), (30, .5, 0, .3))] + rnd(['Risu', 'Kovakuoriainen', 'Lumikenka'], 32, .45, (.1, .4), (0, 3), .1, .18) + [('Kanto', 10, .5, 0, 0, .5), ('Kanto', 26.16, .5, 0, 0, .5), ('Tikka', 28, .25, 0, .6, .5)]), 1.4)

@snd('Suotanssi', 'Wet Swamp Groove', 'loop', beats=8, bpm=126)
def _(): return verb(seq(126, [('Rahka', t, .7, p, 0, .25) for t, p in ((2, 0), (7, 3), (13, -2), (18, 0), (23, 5), (29, -2))] + [('Lumme', t, .6, p, pn, .3) for t, p, pn in ((5, 7, .5), (10, 0, -.4), (15, 12, .5), (21, 7, -.5), (26, 0, .4), (31, 12, -.4))] + [('Heinasirkka', 4, .16, 0, .5, .3), ('Heinasirkka', 20, .16, 0, -.5, .3), ('Sammakko', 27, .4, 0, .2, .3)] + rnd(['Pisara'], 32, .15, (.1, .25), (0, 3, 7), .2)), .8, .12, .5)

@snd('Konehalli', 'Factory Machine Groove', 'loop', beats=8, bpm=135)
def _(): return sat(seq(135, [('Rele', t, .5, 0, .35 * (-1) ** t, .11) for t in range(0, 32, 3)] + [('Pajavasara', t, .65, 0, 0, .4) for t in (4, 12, 20, 28)] + [('Vasara', t, .3, p, pn, .3) for t, p, pn in ((7, 0, .6), (15, -5, -.6), (23, 0, .6), (30, 3, -.6))] + [('Hoyry', 24, .2, 0, 0, .5), ('Kettinki', 13, .16, 0, .5, .4), ('Muuntaja', 29, .2, 0, -.3, .3)]), 1.7)

@snd('Rakka', 'Broken Rock Micro Groove', 'loop', beats=8, bpm=135)
def _(): return verb(sat(seq(135, rnd(['Hirvi', 'Kapy', 'Risu'], 32, .5, (.2, .7), (-5, 0, 4), .07) + rnd(['Rele', 'Jaapuikko'], 64, .3, (.08, .3), (0, 7, 12), .035)[:14] + [('Kirves', 10, .55, 0, 0, .25), ('Kirves', 26, .55, 0, 0, .25), ('Hairio', 28, .35, 0, 0, .4)]), 1.5), .5, .1, .4)

@snd('Lumisade', 'Falling Snow', 'loop', beats=64, bpm=126)
def _():
    d = 64 * 60 / 126; n = bed(steam(d + 1, np.ones(N(d + 1)), 5200, .5, 0), d); y = mix((norm(n), 0, .12), (norm(cloud(d, 170, 2500, 14000, .002, 40)), 0, .6), (grains(raw('Kuura'), d, 360, (.03, .15), (0, 12)), 0, .3)); return y

@snd('Nuotio', 'Campfire Crackle', 'loop', beats=64, bpm=126)
def _():
    d = 64 * 60 / 126; n = bed(bp(np.stack([noise(d + 1), noise(d + 1)], 1), 150, 900) * np.exp(.5 * wander(d + 1, 6))[:, None], d)
    return mix((norm(n), 0, .13), (norm(cloud(d, 75, 700, 8000, .003, 40, heavy=1.15)), 0, .9), (norm(cloud(d, 300, 3000, 12000, .001, 30)), 0, .25))

@snd('Revontulipulssi', 'Aurora Gated Haze Fm', 'loop', beats=16, bpm=126)
def _():
    d = 16 * 60 / 126; s = mix(*[(kantele(hz(m), 2.5), 0, .5) for m in (53, 65, 68, 72, 79)]); y = bed(freeze(s[N(.08):N(.7)], d + .5, .25), d)
    p = phase(126 / 60 * 4, d); pat = np.array([1, .25, .6, .9, .2, .8, .35, .6, 1, .2, .7, .3, .9, .5, .25, .75])[np.minimum(p.astype(int), 63) % 16]
    g = pat * (.35 + .65 * np.exp(-(p % 1) * 2.2)); g = lp(np.concatenate([g, g]), 45, 1)[N(d):]; return hp(E(chorus(y, .525, .002, .008, .5), g), 140)

@snd('Kaivos', 'Underground Dub Drips', 'loop', beats=16, bpm=126)
def _():
    y = seq(126, [('Pisara', t, g, p, pn, .5) for t, g, p, pn in ((0, .7, 0, -.4), (11, .5, 7, .5), (22, .6, 3, -.6), (35, .7, 0, .5), (45, .5, 10, -.3), (54, .6, 7, .6))] + [('Kauha', 28, .2, -12, .3, 1.), ('Kelo', 6, .35, 0, 0, .4), ('Kelo', 38, .35, -3, 0, .4), ('Kelo', 60, .3, 2, 0, .4)])
    return verb(echo(y, 60 / 126 * .75, .55, 6, .35, 300, 3200), 2.6, .3, .6, 1.8)

@snd('Henkikulkue', 'Spirit Vox Chops', 'loop', beats=8, bpm=126)
def _(): return verb(echo(seq(126, [('Noita', t, g, p, pn, l) for t, g, p, pn, l in ((2, .8, 0, 0, .22), (5, .4, 0, .5, .09), (6, .5, 3, -.5, .12), (11, .7, -5, 0, .2), (18, .8, 0, 0, .22), (21, .45, 7, .5, .09), (22, .45, 7, -.5, .09), (23, .5, 3, .3, .12), (28, .6, -2, 0, .3))] + [('Loitsu', 12, .35, 0, 0, .6), ('Keiju', 24, .25, 0, 0, .8), ('Menninkainen', 30, .3, 0, 0, .25)]), 60 / 126 * .75, .4, 4, .25, 400, 4500), 1.2, .16, .4)

@snd('Generaattori', 'Rolling Machine Texture', 'loop', beats=8, bpm=135)
def _():
    d = 8 * 60 / 135; p = phase(135 / 60 * 4, d); g = np.exp(-(p % 1) * 3); w = np.stack([noise(d), noise(d)], 1); lf = np.sin(2 * np.pi * p / 32)
    x = E(svf(w, 700 * 2 ** (1.4 * lf + 1.2 * g), 3.5, 'bp'), g) ; m = sum(svf(w, f, 40, 'bp') * a for f, a in ((349, 1), (622, .8), (1130, .6), (2470, .5)))
    return sat(mix((norm(x), 0, .8), (E(norm(m), .3 + .7 * np.roll(g, N(60 / 135 / 8))), 0, .45), (seq(135, rnd(['Rele'], 32, .4, (.1, .3), (0, 5), .06)), 0, .7)), 1.6)

@snd('Juhannus', 'Midsummer Sparkle Arp Fm', 'loop', beats=16, bpm=126)
def _():
    s = 60 / 126 / 4; o = []; N_ = (0, 7, 3, 12, 10, 7, 15, 12)
    for i in range(64):
        if i % 8 in (0, 3, 5, 6) or dsp.rng.random() < .18: o.append((raw('Aino')[:N(.6)] if i % 3 else bell(hz(77), .6, .5, 'glass', 2), (i + .14 * (i % 2)) * s, N_[(i * 3 + i // 16) % 8] - 7 * (i % 3 > 0), dsp.rng.uniform(.25, .8), .8 * np.sin(i * 1.9)))
    y = mix(*[(semis(x, p) * np.array([1 - max(0, q), 1 + min(0, q)]), t, g) for x, t, p, g, q in o]); return verb(echo(y, s * 3, .5, 5, .25, 500, 5000), 2., .22, .3, 1.3)


import recipes2  # noqa: E402,F401  (registers the rest)
