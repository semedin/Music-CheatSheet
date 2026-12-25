"""Ear candy from the Kalevala: people, beasts, spells and tools. sec() and rep() let every one be played shorter or longer."""
import numpy as np
import dsp
from dsp import *
from nature import *
from recipes import snd, raw, cut, E, wood
from recipes2 import H, Q, u_, ns, room, comb, chord, whoosh, boom, lpg

U = dsp                                     # for the live random generator
def rn(a, b): return U.rng.uniform(a, b)
def dur(): return U.DUR or 1


# --------------------------------------------------------------- the Sampo, the forge
@snd('Sammon_Siru', 'Shard of the Magic Mill Fm')
def _():
    o = [(pan(strike([hz(m), hz(m) * 2.76, hz(m) * 5.4], [.5, .22, .1], [1, .5, .3], .7, .4, 2500, 16000, .5), rn(-.9, .9)), i * .037 + rn(0, .012), .9 ** (i / dur())) for i, m in zip(range(rep(9, 3)), (96, 101, 92, 99, 104, 89, 96, 108, 101) * 3)]
    g = metal(hz(65), 1.1, .9, 22, 11, 5, .8); return verb(chorus(mix(*o, (g, 0, .5), (wood(2100, .05, .015, 1.4), .004, .35)), .5, .002, .006, .5), 2.2, .3, .2, 1.4)

@snd('Kirjokansi', 'Bowed Lid of Many Colours F')
def _():
    d = sec(1.8); u = u_(d); o = []
    for i, r in enumerate((1, 1.47, 2.09, 2.56, 3.18, 4.2, 5.33)):
        x = noise(d) * np.exp(.5 * wander(d, 18)); o.append((pan(norm(svf(x, hz(65) * r, 220 / (1 + i * .3), 'bp')) * np.clip(1 - abs(u - .25 - i * .08) * 1.9, 0, 1) ** 1.3, .8 * np.sin(i * 2.2)), 0, .9 ** i))
    return verb(sat(mix(*o, (raw('Halla'), sec(1.2), .2)), 1.6), 2.8, .34, .25, 1.6)

@snd('Ilmarinen', 'Smith Hammer and Bellows F')
def _():
    a = metal(hz(77), .9, .55, 18, 6, 9, .9); s = cloud(sec(.35), 260, 3000, 14000, .003, 14, dec(sec(.35), sec(.3)), 1, 1.2); b = steam(sec(.5), np.hanning(N(sec(.5))) ** 1.5, 700, .8, 0)
    return verb(sat(mix((boom(.22, 210, hz(41), .16, 2), 0, .5), (a, 0, .9), (norm(s), .006, .35), (metal(hz(77), .4, .2, 18, 6, 9, .9), .19, .3), (norm(b), sec(.2), .22)), 2), 1.3, .2, .5, 1.3)

@snd('Karkaisu', 'Hot Steel Quench')
def _():
    d = sec(1.); e = eline(d, (0, .05), (.04, 1), (.25, .4), (1, .003)); m = metal(520, 1., .8, 20, 8, 21, .6); k = min(len(m), N(d)); w = warp(m, 1 + .35 * np.linspace(1, 0, len(m)) ** 3)
    b = [(pan(bubble(rn(250, 1600), rn(.02, .05), 2.5), rn(-1, 1)), U.rng.random() ** 1.7 * d * .8, rn(.05, .3)) for _ in range(rep(40, 10))]
    return verb(sat(mix((norm(steam(d, e, 3800, .6, .6)), 0, .8), (w, 0, .4), *b), 1.7), .9, .18, .5, 1.1)

@snd('Raudan_Synty', 'Drop That Turns to Iron C')
def _():
    b = bubble(hz(72), .1, .5); m = metal(hz(72), 1.5, 1.2, 24, 7, 31, .6); a = np.clip(T(len(m) / SR + .01)[:len(m)] / .05, 0, 1) ** 2
    return verb(mix((pan(b, -.1), 0, .9), (E(m, a), .055, .7), (pan(bubble(hz(84), .05, .5), .5), .09, .25)), 2., .28, .4, 1.4)

@snd('Kirstu', 'Iron Chest Lock and Lid')
def _():
    c = mix((metal(1450, .14, .07, 10, 5, 14, .9), 0, .5), (metal(980, .16, .09, 12, 6, 15, .9), .046, .8), (wood(210, .25, .1, .9), .052, .7)); d = sec(.45); p = phase(eline(d, (0, 60), (.6, 130), (1, 85)) * np.exp(.2 * wander(d, 20))); x = np.zeros(N(d)); x[np.where(np.diff(np.floor(p)) > 0)[0]] = 1
    k = sum(svf(x, f, 15, 'bp') for f in (340, 760, 1650, 2900)); return verb(sat(mix((c, 0), (E(norm(k), np.hanning(N(d))), .13, .4), (metal(180, .5, .3, 20, 14, 16, .5), .13 + d, .9)), 1.8), 1.1, .2, .6, 1.4)

@snd('Yhdeksan_Lukkoa', 'Nine Locks of Pohjola')
def _():
    o = []; t = 0.; g = .105
    for i in range(rep(9, 3)):
        f = 1300 * 1.06 ** (i * 5 % 7); o.append((pan(mix((strike([f, f * 1.7, f * 3.1], [.03, .02, .01], [1, .7, .5], .08, .4, 900, 14000, 1), 0), (wood(f * .22, .1, .035, 1), .011, .6)).mean(1), .8 * np.sin(i * 2.4)), t, .55 + .4 * (i % 3 == 0))); t += g; g *= .93 ** (1 / dur())
    o.append((mix((metal(150, .9, .6, 26, 15, 17, .5), 0), (boom(.3, 160, 52, .25, 2), 0, .7)), t + .02, 1)); return verb(sat(mix(*o), 1.7), 1.8, .24, .6, 1.8)

# --------------------------------------------------------------- creation
@snd('Ilmatar_Henki', 'Air Maiden Breath Chord Fm')
def _():
    d = sec(1.5); u = u_(d); o = []
    for m, p in ((65, -.5), (68, .5), (72, -.2), (79, .3)):
        x = noise(d); y = svf(x, hz(m), 90, 'bp') + .5 * svf(x, hz(m) * 2, 90, 'bp') + .25 * svf(x, hz(m) * 3, 70, 'bp'); o.append((pan(norm(y), p), 0, .6))
    a = steam(d, np.ones(N(d)), 3200, .8, 0); return verb(E(mix(*o, (norm(a), 0, .22)), np.sin(np.pi * u ** .7) ** 1.6), 3., .42, .15, 1.8)

@snd('Sotkan_Muna', 'Cosmic Egg Crack')
def _():
    k = cloud(sec(.16), 700, 1500, 9000, .002, 16, line(sec(.16), (0, .2), (.7, 1), (1, .3)), .8, 1.2); w = strike([1720, 2950, 4600], [.02, .015, .01], [1, .8, .5], .06, .5, 900, 13000, 1)
    y = [(pan(bubble(rn(180, 420), .09, 1.6), rn(-.6, .6)), sec(.2) + i * .045, .5 * .75 ** i) for i in range(rep(4))]
    return verb(sat(mix((w, 0, .8), (norm(k), .008, .7), (pan(w, .5), sec(.16), .9), *y, (raw('Avaruus')[:N(sec(1.6))] * ar(N(sec(1.6)), .3, .5)[:len(raw('Avaruus')[:N(sec(1.6))]), None], sec(.18), .3)), 1.5), 1.4, .22, .4, 1.4)

@snd('Kultamuna', 'Golden Egg Rolling Fm')
def _():
    d = sec(1.3); n = rep(26, 6); o = []; t = 0.; g = .03
    for i in range(n):
        o.append((pan(bell(hz((77, 84, 80, 89)[i % 4]) * (1 + .002 * i), .35, .22, 'bowl', 3).mean(1), .8 * np.sin(i * .5)), t, (1 - i / n) ** .7 * rn(.5, 1))); t += g; g *= 1.045 ** (1 / dur())
    return verb(mix(*o, (lp(pan(noise(t) * np.exp(.5 * wander(t, 30)), 0), 700) * .02, 0)), 1.4, .24, .35, 1.2)

@snd('Tulen_Synty', 'First Spark of Fire')
def _():
    d = sec(.8); z = mix((hp(noise(.03), 2500) * dec(.03, .02), 0), (pan(hp(noise(.02), 3500) * dec(.02, .012), .6), .038, .7)); e = eline(d, (0, .02), (.12, 1), (.4, .3), (1, .01)); f = svf(ns(d) * np.exp(.6 * wander(d, 14))[:, None], eline(d, (0, 2600), (.2, 900), (1, 260)), 1.1)
    return verb(sat(mix((norm(z), 0, .8), (E(norm(f), e), .05, .9), (norm(cloud(d, 300, 900, 9000, .003, 16, e)), .05, .5)), 2), .9, .18, .6, 1.1)

@snd('Ukon_Vasama', 'Thunder God Arrow')
def _():
    d = sec(.34); f = eline(d, (0, 7800), (.25, 1500), (1, 110)); y = np.sin(2 * np.pi * phase(f) + 2.4 * np.sin(2 * np.pi * phase(f * .497))) * dec(d, sec(.3)); a = noise(d) * (wander(d, 90) > .1) * dec(d, sec(.22))
    return verb(sat(mix((pan(y, np.linspace(-.8, .5, N(d))), 0), (wide(hp(a, 1800), 6, .8), 0, .55), (whoosh(.16, .8, 1200, 12000, 2, -1, .3), 0, .4), (boom(.35, 150, 48, .3, 3), sec(.05), .5)), 2.6), 1.6, .24, .5, 1.6)

# --------------------------------------------------------------- water
@snd('Vellamo', 'Wet Glass Swirl F')
def _():
    d = sec(1.6); f = hz(77) * 2 ** ((.5 * np.sin(2 * np.pi * 3.1 * T(d)) * np.linspace(1, .2, N(d)) + .1 * wander(d, 8)) / 12); y = sine(f) + .4 * sine(f * 2.32) + .18 * sine(f * 4.25); y = svf(y + .15 * noise(d), 900 + 2600 * (.5 + .5 * np.sin(2 * np.pi * 2.1 * T(d))), 3)
    b = [(pan(bubble(hz(U.rng.choice((77, 80, 84, 89))), .06, .7), rn(-1, 1)), U.rng.random() * d * .7, rn(.08, .25)) for _ in range(rep(9, 3))]
    return verb(mix((pan(norm(y) * dec(d, d) * ar(N(d), .02, .1), .7 * np.sin(2 * np.pi * 1.05 * T(d))), 0, .8), *b), 2.4, .34, .25, 1.5)

@snd('Ahti', 'Sea God Bubble Chord Fm')
def _():
    o = [(pan(mix((bubble(hz(m), .28, .12), 0), (bubble(hz(m) * 2, .16, .15), 0, .3)).mean(1), p), t, g) for m, p, t, g in ((53, 0, 0, 1), (60, -.5, .018, .8), (65, .5, .036, .7), (68, -.7, .054, .6), (72, .7, .072, .5))]
    x = mix(*o); return verb(echo(sat(mix((x, 0), (lp(hit(6, 100, 1800), 1200), 0, .4)), 2), H / 2, .5, 5, .35, 200, 1800), 2.6, .34, .7, 1.8)

@snd('Aallotar', 'Wave Daughter Shimmer C')
def _():
    d = sec(1.8); s = mix((kantele(hz(72), 1.6, .8), 0), (kantele(hz(79), 1.6, .8), .02), (bell(hz(84), 1.6, 1.4, 'glass', 3), 0, .5)); y = stretch(s, d, .09); e = (.5 + .5 * np.sin(2 * np.pi * phase(eline(d, (0, 2.5), (1, 7))) - 1.5)) * np.sin(np.pi * u_(d) ** .8)
    w = steam(d, e ** 1.5, 2600, .7, .3); return verb(chorus(mix((E(y, e), 0), (norm(w), 0, .22)), .5, .004, .01, .6), 2.8, .38, .25, 1.6)

@snd('Iku_Turso', 'Sea Monster Slurp')
def _():
    d = sec(.7); f = eline(d, (0, 95), (.35, 58), (.6, 120), (1, 38)); x = saw(f) + .6 * noise(d) * (.5 + .5 * np.sin(2 * np.pi * phase(f * .5))); c = eline(d, (0, 300), (.3, 2600), (.5, 500), (.75, 1800), (1, 180)); y = svf(x, c, 9, 'bp') + .7 * svf(x, c * 1.7, 11, 'bp') + .4 * lp(x, 260)
    b = [(pan(bubble(rn(140, 700), .06, 2), rn(-.8, .8)), U.rng.random() * d, rn(.1, .35)) for _ in range(rep(12, 3))]; return verb(sat(mix((wide(E(norm(y), line(d, (0, 0), (.06, 1), (.8, .8), (1, 0))), 9, .5), 0), *b), 3), 1.1, .2, .65, 1.4)

@snd('Tuonen_Virta', 'Black River Eddy')
def _():
    d = sec(1.8); y = svf(ns(d), 420 * np.exp(.6 * wander(d, 3)), 5, 'bp') + .5 * svf(ns(d), 1100 * np.exp(.5 * wander(d, 4)), 8, 'bp'); y = E(norm(y), np.sin(np.pi * u_(d)) ** 1.2 * np.exp(.3 * wander(d, 6)))
    b = [(pan(bubble(np.exp(rn(4.9, 6.2)), rn(.05, .12), rn(.5, 1.5)), rn(-1, 1)), U.rng.random() * d * .85, rn(.1, .4)) for _ in range(rep(22, 5))]; return verb(sat(mix((y, 0, .8), *b), 1.7), 2.6, .34, .75, 2.)

@snd('Aino_Lohena', 'Salmon Slips the Hand')
def _():
    d = sec(.2); r = 1 - .7 * u_(d); t = (np.sin(2 * np.pi * phase(38 * r)) > .1) * 1.; y = svf(ns(d), eline(d, (0, 700), (.4, 4200), (1, 1200)), 2.4, 'bp') * lp(t, 400, 1)[:, None]; s = steam(sec(.4), eline(sec(.4), (0, 1), (1, .01)), 2800, .6, .5)
    return verb(sat(mix((norm(y), 0, .8), (norm(s), sec(.16), .55), *[(pan(bubble(rn(400, 1400), .04, 1.5), rn(-1, 1)), sec(.18) + U.rng.random() * sec(.25), .3) for _ in range(rep(7, 3))]), 1.7), .7, .16, .45, .9)

@snd('Vaskivene', 'Copper Boat Keel F')
def _():
    m = metal(hz(41), 2.2, 1.8, 30, 16, 41, .35); t = T(len(m) / SR + .01)[:len(m)]; w = warp(m, 1 + .012 * np.sin(2 * np.pi * 3.2 * t) * np.exp(-t)); return verb(sat(mix((w, 0), (lp(hit(9, 60, 900), 700), 0, .7), (norm(steam(sec(.9), np.hanning(N(sec(.9))), 900, .8, 0)), .1, .16)), 1.8), 2.8, .3, .6, 2.)

# --------------------------------------------------------------- the forest
@snd('Tapio', 'Forest King Log Drum F')
def _():
    o = [(pan(wood(hz(m), .5, .24, .6, (1, 2.8, 5.2, 8.1)), p), t, g) for m, p, t, g in ((53, 0, 0, 1), (60, -.6, .118, .55), (65, .6, .236, .4))]; return verb(sat(mix(*o, (wood(180, .1, .04, 1), 0, .4)), 1.6), 1.7, .26, .65, 1.7, .012)

@snd('Mielikki', 'Berry Music Box Fm')
def _():
    o = []
    for i, m in enumerate(((84, 89, 87, 92, 80, 84) * 3)[:rep(6)]):
        o.append((pan(mix((bell(hz(m), .9, .6, 'bar', 2).mean(1), 0), (wood(hz(m) * .5, .06, .02, 1), 0, .35), (hit(.4, 3000, 12000), 0, .12)).mean(1), .6 * np.sin(i * 1.9)), i * H / 4 * (1 + .03 * np.sin(i * 7)), rn(.6, 1)))
    return verb(mix(*o), 1.6, .26, .35, 1.2)

@snd('Nyyrikki', 'Axe Notches Through the Pines')
def _():
    o = [(verb(mix((pan(wood(f, .16, .05, 1.5), p), 0), (pan(cloud(.05, 600, 1500, 9000, .002, 8).mean(1), p), .004, .1)), t60, m, .6, s), t, g) for f, p, t, g, t60, m, s in ((520, -.6, 0, 1, .7, .12, 1.), (468, .15, .17, .8, 1.4, .24, 1.6), (430, .75, .34, .6, 2.2, .4, 2.2))]; return sat(mix(*o[:max(1, min(3, rep(3, 1)))]), 1.4)

@snd('Otso', 'Bear Growl Close')
def _():
    d = sec(.9); f = eline(d, (0, 46), (.3, 68), (1, 40)) * np.exp(.14 * wander(d, 25)); p = phase(f) % 1; x = (np.exp(-p * 5) - .2) + .5 * noise(d) * np.exp(-p * 3); y = formant(x, 'uoau', d, .62, 6); y = y + .5 * lp(x, 180); z = noise(d) * np.exp(-p * 4)
    return verb(wide(sat(E(norm(y) + .15 * bp(z, 1500, 5000), line(d, (0, 0), (.15, .8), (.45, 1), (1, 0)) ** 1.2), 3.6), 12, .6), 1., .16, .65, 1.3)

@snd('Hiiden_Hirvi', 'Demon Elk Gallop')
def _():
    o = []
    for i in range(rep(4, 1)):
        for j, (t, f, g) in enumerate(((0, 95, .8), (.075, 120, .6), (.15, 80, 1))): o.append((pan(mix((drum(f, .2, .1, .8, .6), 0), (wood(f * 7, .05, .02, 1.3), 0, .35)).mean(1), np.clip(-.9 + .5 * i + .1 * j, -1, 1)), i * .29 + t, g * (.6 + .4 * np.sin(np.pi * (i + 1) / (rep(4, 1) + 1)))))
    d = sec(1.2); return verb(sat(mix(*o, (whoosh(d, .6, 200, 2600, 1.5, -.9, .9), 0, .25)), 2.), 1.3, .22, .65, 1.6)

@snd('Hiiden_Hevonen', 'Fire Horse Snort')
def _():
    d = sec(.55); r = eline(d, (0, 34), (.5, 24), (1, 15)); g = .35 + .65 * np.clip(np.sin(2 * np.pi * phase(r)), 0, 1) ** 2; y = svf(ns(d), eline(d, (0, 2600), (.3, 1300), (1, 600)), 1.8, 'bp') + .4 * svf(ns(d), 3400, 3, 'bp'); y = E(norm(y), g * line(d, (0, 0), (.05, 1), (.5, .7), (1, 0)))
    return verb(sat(mix((y, 0), (norm(cloud(d, 200, 1200, 8000, .003, 12, dec(d, d))), .05, .4), (boom(.2, 120, 55, .16, 2), 0, .4)), 2.6), .9, .16, .5, 1.2)

@snd('Kultakaki', 'Golden Cuckoo Two Note Fm')
def _():
    def c(m, d): f = hz(m) * eline(d, (0, .97), (.15, 1), (1, .985)); return (sine(f) + .14 * sine(2 * f) + .05 * bp(noise(d), 700, 2500)) * np.sin(np.pi * u_(d) ** .7) ** .8
    y = mix((c(80, .16), 0), (c(77, .24), .24, .9), (bell(hz(80), 1.2, .9, 'glass', 2), .01, .16), (bell(hz(77), 1.4, 1.1, 'glass', 2), .25, .16)); return verb(echo(y, H * .75, .4, 3, .25, 500, 4000), 2.6, .38, .45, 1.9, .025)

@snd('Iso_Tammi', 'Great Oak Cracks')
def _():
    d = sec(.8); r = eline(d, (0, 30), (.6, 85), (1, 230)); p = phase(r * np.exp(.35 * wander(d, 25))); x = np.zeros(N(d)); i = np.where(np.diff(np.floor(p)) > 0)[0]; x[i] = U.rng.uniform(.3, 1, len(i)); y = sum(svf(x, f, 11, 'bp') * g for f, g in ((190, 1), (430, .9), (980, .7), (2100, .5)))
    k = mix((wood(240, .3, .1, 1.5), 0), (norm(cloud(.12, 900, 700, 8000, .003, 16, dec(.12, .1))), 0, .8), (boom(.4, 130, 45, .35, 2.5), .005, .8)); return verb(sat(mix((E(norm(y), u_(d) ** .8), 0, .5), (k, d)), 2.2), 2., .26, .65, 2.)

@snd('Pellervoinen', 'Seeds Sown Left to Right')
def _():
    d = sec(.9); o = [(pan(strike([f, f * 1.9], [.012, .007], [1, .5], .03, .3, 1200, 14000, 1), np.clip(-1 + 2 * v + rn(-.15, .15), -1, 1)), v * d, rn(.15, 1) * np.sin(np.pi * min(1, v + .12)) ** .5) for v, f in ((U.rng.random(), rn(1400, 5200)) for _ in range(rep(70, 18)))]
    return verb(mix(*o, (whoosh(d, .5, 900, 5000, 1.5, -1, 1), 0, .1)), .5, .12, .45, .8)

# --------------------------------------------------------------- kantele and song
@snd('Hauenleuka', 'Pike Jaw Kantele Fm')
def _():
    o = [(kantele(hz(m), 1.6, .95, 1.1), i * .034, .85 ** i) for i, m in enumerate((65, 68, 72, 77))]; c = [(pan(strike([f, f * 2.3, f * 3.9], [.02, .012, .008], [1, .6, .4], .05, .3, 900, 13000, 1.2), rn(-.7, .7)), i * .017, .3) for i, f in enumerate(U.rng.uniform(900, 2300, rep(8, 3)))]
    return verb(sat(mix(*o, *c), 2.4), 1.5, .22, .45, 1.3)

@snd('Viisikielinen', 'Five String Run Fm')
def _():
    return verb(mix(*[(pan(kantele(hz(m), 1.6, .7, 1.3).mean(1), -.6 + .15 * (i % 9)), i * H / 4, .9 - .3 * (i % 2)) for i, m in enumerate(((65, 67, 68, 70, 72, 70, 68, 67) * 3)[:rep(5)])]), 1.8, .24, .35, 1.3)

@snd('Joukahainen', 'Sung into the Swamp')
def _():
    k = mix((kantele(hz(60), 2.5, .8), 0), (kantele(hz(67), 2.5, .7), .01, .7), (kantele(hz(72), 2.5, .8), .02, .6)); n = N(sec(1.5)); v = np.arange(n) / n; w = warp(k, .35 + .65 * (1 - v) ** 1.6); w = svf(w, 180 + 7000 * (1 - v) ** 2.5, 2.2)
    b = [(pan(bubble(np.exp(rn(4.8, 6.3)), .07, 1.6), rn(-.7, .7)), sec(.35) + U.rng.random() * sec(1.), rn(.15, .5)) for _ in range(rep(16, 4))]; return verb(sat(mix((w * ar(n, .0005, .1)[:, None], 0), *b), 1.8), 1.5, .22, .7, 1.4)

@snd('Lemminkainen_Koottu', 'Shattered and Stitched Together Fm')
def _():
    s = raw('Vainamoinen'); d = sec(.75); u = np.sort(U.rng.random(rep(34, 10)) ** .55); o = []
    for v in u: a = rn(.02, .5); g = cut(s[N(a):], rn(.03, .09), .004, .02); o.append((E(rev(g), np.ones(len(g))) * np.array([1 - max(0, p := rn(-1, 1)), 1 + min(0, p)]), v * d * .96, .15 + .85 * v ** 1.5))
    return verb(mix((mix(*o), 0, .8), (cut(s, sec(1.2), .001, sec(.6)), d, 1)), 1.7, .24, .3, 1.4)

@snd('Tuonelan_Joutsen', 'Swan of Tuonela F')
def _():
    d = sec(1.7); f = hz(65) * 2 ** (line(d, (0, -1.5), (.12, 0), (.6, 0), (.72, 3), (1, 3)) / 12) * 2 ** (.16 * np.sin(2 * np.pi * 5 * T(d)) * u_(d) / 12); x = pulse(f, .18) + .06 * noise(d); y = sum(svf(x, c, q, 'bp') * g for c, q, g in ((480, 5, 1), (930, 7, .9), (1450, 8, .4), (2900, 5, .2)))
    e = line(d, (0, 0), (.12, .8), (.5, .7), (.75, 1), (1, 0)); return verb(mix((pan(norm(y) * e, -.15), 0), (E(stretch(st(norm(y) * e), d, .25), e), .1, .2)), 3.6, .42, .5, 2.2, .03)

@snd('Kullervon_Sarvi', 'Goat Horn Blast F')
def _():
    d = sec(.8); f = hz(53) * 2 ** (line(d, (0, -4), (.08, 0), (.8, .1), (1, -3)) / 12) * np.exp(.012 * wander(d, 20)); e = line(d, (0, 0), (.06, .8), (.5, 1), (1, 0)); x = np.tanh((saw(f) + .15 * noise(d)) * (1 + 3 * e)); y = svf(x, 500 + 2600 * e, 1.6) + .6 * svf(x, 740, 6, 'bp') + .4 * svf(x, 1500, 7, 'bp')
    return verb(sat(E(wide(norm(y), 8, .4), e), 2), 2.8, .34, .5, 2., .03)

# --------------------------------------------------------------- Pohjola and the dead
@snd('Louhen_Kynnet', 'Eagle Claws on Iron')
def _():
    d = sec(.5); o = []
    for i, p in enumerate((-.7, -.2, .3, .8)):
        f = 1700 * (1 + .23 * i) * np.exp(.06 * wander(d, 20)) * eline(d, (0, 1), (1, .72)); x = noise(d) * (.4 + .6 * (np.sin(2 * np.pi * phase(eline(d, (0, 190), (1, 90)))) > .3)); o.append((pan(norm(svf(x, f, 24, 'bp') + .5 * svf(x, f * 2.17, 26, 'bp')) * line(d, (0, 0), (.06, 1), (.7, .7), (1, 0)), p), i * .014, 1 - .15 * i))
    return verb(sat(mix(*o, (metal(330, .8, .5, 22, 9, 51, .6), 0, .35)), 2.8), 1.5, .24, .45, 1.5)

@snd('Loviatar', 'Plague Mother Swarm')
def _():
    d = sec(1.2); o = []
    for i in range(9): f = 170 * rn(.8, 2.6) * 2 ** ((1.2 * wander(d, 5) + .4 * wander(d, 40)) / 12); o.append((pan(svf(pulse(f, .2), 2600 * np.exp(.6 * wander(d, 6)), 4, 'bp') * np.clip(.4 + wander(d, 5), 0, 1), .9 * wander(d, 3)), 0, .6))
    y = mix(*o); return verb(sat(E(norm(y), np.sin(np.pi * u_(d) ** .8) ** 1.3) + .25 * E(crush(norm(y), 5, 9000), np.sin(np.pi * u_(d)) ** 2), 2.6), .9, .16, .4, 1.)

@snd('Syojatar', 'Ogress Teeth Grind')
def _():
    d = sec(.5); r = 26 + 10 * wander(d, 8); p = phase(r) % 1; x = noise(d) * np.exp(-p * 14) + .3 * np.exp(-p * 40); y = sum(svf(x, c, 13, 'bp') * g for c, g in ((620, 1), (1380, .9), (2750, .8), (4600, .5))); return verb(wide(sat(E(norm(y), line(d, (0, 0), (.1, 1), (.85, .8), (1, 0))), 2.8), 8, .7), .4, .1, .55, .7)

@snd('Kalma', 'Grave Breath Reversed')
def _():
    d = sec(1.3); e = u_(d) ** 2.2 * ar(N(d), .01, .02); x = ns(d) * np.exp(.35 * wander(d, 20))[:, None]; y = sum(svf(x, f * np.exp(.12 * wander(d, 2)), 7, 'bp') * g for f, g in ((390, 1), (900, .7), (2300, .45), (3600, .25)))
    return verb(sat(mix((E(norm(y), e), 0), (E(norm(rev(verb(hit(6, 200, 5000), 1.2, 1., .5)))[-N(d):], np.ones(1)), max(0., d - 1.25), .25)), 2), 1.6, .26, .6, 1.7)

@snd('Manala', 'Underworld Door F')
def _():
    d = sec(1.2); y = lp(noise(d) * np.exp(.8 * wander(d, 22)), 420) * np.sin(np.pi * u_(d)) ** .8; v = voice(hz(53), 'ou', d, .8, .7) * np.sin(np.pi * u_(d)) ** 2
    return verb(sat(mix((boom(.9, 140, hz(29), .8, 2.6), d * .8, 1), (norm(y), 0, .55), (v, .05, .14), (metal(hz(41), 1.2, .9, 24, 14, 61, .3), d * .8, .35)), 2), 3.2, .34, .75, 2.2)

@snd('Kyyn_Kieli', 'Viper Tongue Hiss')
def _():
    d = sec(.6); e = line(d, (0, 0), (.05, 1), (.3, .5), (.6, .8), (1, 0)) * (.5 + .5 * lp((np.sin(2 * np.pi * phase(eline(d, (0, 55), (1, 24)))) > 0) * 1., 200, 1)); y = steam(d, e, 7200, 1.2, .3); z = svf(noise(d), 5200 * np.exp(.2 * wander(d, 10)), 9, 'bp') * e
    return verb(sat(mix((norm(y), 0), (pan(norm(z), np.linspace(-.9, .9, N(d))), 0, .6)), 1.8), .5, .12, .25, .7)

@snd('Vipunen', 'Giant Stomach Gulp')
def _():
    d = sec(.45); f = eline(d, (0, 82), (.4, 190), (.55, 70), (1, 130)); y = sine(f) + .5 * svf(noise(d), f * 4, 9, 'bp'); o = [(pan(bubble(rn(90, 330), .14, rn(.5, 1.4)), rn(-.5, .5)), .12 + U.rng.random() * sec(.6), rn(.3, .7)) for _ in range(rep(7, 2))]
    return verb(sat(mix((norm(y) * np.sin(np.pi * u_(d)) ** .7, 0), *o), 2.4), 1.8, .34, .85, 1.1)

# --------------------------------------------------------------- gold, silver, spells
@snd('Kultaneito', 'Cold Golden Bride C')
def _():
    d = sec(1.6); o = []
    for s, p in ((-1, -.6), (1, .6)): f = hz(72) * (1 + s * .0014); o.append((pan(np.sin(2 * np.pi * phase(f, d) + 1.8 * dec(d, sec(.9)) * np.sin(2 * np.pi * phase(f * 2.001, d)) + .9 * dec(d, .15) * np.sin(2 * np.pi * phase(f * 7.07, d))) * dec(d, sec(1.5)), p), 0, .6))
    v = voice(hz(72), 'aey', d, 1.2, .3) * line(d, (0, 0), (.2, 1), (1, 0)); return verb(mix(*o, (v, .03, .3), (hit(.5, 2500, 12000), 0, .2)), 2.6, .34, .25, 1.6)

@snd('Kyllikin_Koru', 'Brooch and Necklace Tinkle')
def _():
    o = [(pan(strike([f, f * 1.63, f * 2.41, f * 3.7], [.12, .09, .06, .03], [1, .7, .6, .4], .2, .3, 3500, 16000, .5), rn(-.8, .8)), abs(U.rng.normal(0, 1)) * sec(.16), rn(.15, 1)) for f in U.rng.uniform(2600, 6200, rep(20, 6))]; return verb(mix(*o), .9, .18, .15, .9)

@snd('Kuutar', 'Moon Daughter Silver Thread C')
def _():
    d = sec(1.9); y = bowed(hz(84), d, .25, .25) * .5 + sine(hz(96) * 2 ** (.12 * wander(d, 4) / 12)) * .4 + sine(hz(103) * 2 ** (.1 * wander(d, 4) / 12)) * .25; e = line(d, (0, 0), (.35, 1), (.6, .8), (1, 0)) ** 1.4
    return verb(chorus(mix((pan(hp(norm(y), 700) * e, .4 * wander(d, 1.5)), 0)), .35, .003, .009, .6), 3.4, .44, .1, 1.9)

@snd('Paivatar', 'Sun Daughter Weaving Gold Fm')
def _():
    n = rep(16, 5); o = [(pan(bell(hz(m), .8, .5, 'glass', 2).mean(1), .8 * np.sin(i * 2.6)), i * .031, .25 + .75 * i / n) for i, m in zip(range(n), (65, 72, 77, 68, 80, 84, 72, 89, 77, 92, 84, 96, 80, 101, 89, 104) * 3)]; return verb(mix(*o), 2.4, .34, .15, 1.5)

@snd('Vakoinen_Taika', 'Backwards Spell Flick Fm')
def _():
    s = verb(mix((raw('Kantele'), 0), (raw('Sammon_Siru'), 0, .5)), 1., .5, .3); r = rev(cut(s, sec(.5))); return verb(mix((E(r, u_(len(r) / SR)[:len(r)] ** 1.4), 0), (raw('Halla'), sec(.5) - .004, .7), (pan(bubble(hz(77), .08, .6), .3), sec(.5), .4)), 1.5, .24, .25, 1.2)

@snd('Taikarumpu', 'Magic Drum Skin F')
def _():
    y = drum(hz(41), .8, .5, .7, .5); r = strike([1150, 1990, 3100], [.03, .02, .012], [1, .7, .4], .06, .4, 800, 11000, 1); return verb(sat(mix((y, 0), (pan(r, .4), .013, .22), (pan(r, -.5), .031, .14)), 2), 1.4, .22, .65, 1.5)
