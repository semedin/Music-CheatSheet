"""Eramaa, part 3: grooves, chords, intros, outros and beds. Everything here is played with the sounds of parts 1 and 2."""
import eramaa2
from eramaa2 import *


def C_(c): eramaa2.C_(c)
# =============================================================== 11 LOOPS
C_('11 Loops')
def groove(d, *parts, g=1.7, t=.45, m=.09): return room(sat(mix(*parts), g), t, m)
@loop('Puuseppa', 'Wood Percussion Top Loop 2bar', 8, 126)
def _(): return groove(8 * H, (grid(h, ('Kapula', 'x..x..x...x..x..x..x..x...x.x..o', .7, .2), ('Runkotomi', '......o....x..........o.....x...', .5, -.3), ('Raksahdus', '..o...-...o..-....o..-....o...-o', .5, .5), ('Lehtihelistin', '-.x.-.x.-.x.-.x.-.x.-.x.-.x.-.xo', .5, -.2), ('Halkolaimays', '....x.......x.......x.......x...', .6, 0)), 0))
@loop('Kivipaja', 'Rock Percussion Top Loop 2bar', 8, 135)
def _(): return groove(8 * Q, (grid(q, ('Piikivi', 'x.ox.x.ox.ox.x.xx.ox.x.ox.oxo.xo', .6, .3), ('Kivilaimaus', '....x.......x..-....x.......x.o.', .7, 0), ('Soratahti', 'o-x-o-x-o-x-o-x-o-x-o-x-o-x-o-xx', .5, -.3), ('Liuske', '...........x..............o....x', .4, -.5)), 0), g=2.1)
@loop('Tippuva', 'Water Drip Percussion Loop {k}m 2bar', 8, 126)
def _(): P = raw('Pisaratomi'); return groove(8 * H, (dub(grid(h, (P, 'x.........o.....x.........o.....', .7, 0, 4), (semis(P, 7), '...o.......x.......o......x.....', .55, .4, 4), (semis(P, 15), '......x.......-.......x......o..', .45, -.4, 4), ('Kuplaklik', '-.o.x.-o-.o.x.-.-.o.x.-o-.o.x.oo', .5, .3)), h * 3, .35, 4, .2, .9, .14), 0), (grid(h, ('Liekkihattu', '..x...x...x...x...x...x...x...xo', .35, 0)), 0))
@loop('Rovio', 'Fire Crackle Hat Loop 2bar', 8, 135)
def _(): d = 8 * Q; f = E(sat(crackle(d, 60, 1500, 12000), 2.), pat(d, q, 'o.xo.oxoo.xo.xxo', .003, .7)); return groove(d, (norm(f), 0, .6), (grid(q, ('Liekkihattu', 'oxoxoxoxoxoxoxoxoxoxoxoxoxoxoxxx', .5, .2), ('Loimuhattu', '..x...x...x...x...x...x...x...x.', .5, 0), ('Kipuna', '.......o.....x.........o....x...', .55, -.4)), 0), g=2.)
@loop('Kaislikko', 'Air Shuffled Shaker Loop 1bar', 4, 126)
def _(): return groove(4 * H, (grid(h, ('Lehtihelistin', 'x...x...x...x...', .8, .2), ('Lehtihelistin', '..x...x...x...x.', .6, -.2)), 0), (grid(h, ('Lehtihelistin', '.o.-.o.-.o.-.o.x', .5, 0)), h * .16))
@loop('Peruskivi', 'Rock Full Techno Drum Loop 2bar', 8, 135)
def _(): return groove(8 * Q, (grid(q, ('Lohkarepotku', 'x...x...x...x...x...x...x...x...', 1., 0), ('Loimuhattu', '..x...x...x...x...x...x...x...x.', .42, .1), ('Kivilaimaus', '....x.......x.......x.......x..o', .55, 0), ('Piikivi', '...x..x....x.x.....x..x....x.xo.', .35, .4)), 0), g=2.2, m=.06)
@loop('Pihapiiri', 'Wood Full House Drum Loop 2bar', 8, 126)
def _(): return groove(8 * H, (grid(h, ('Kantopotku', 'x...x...x...x...x...x...x...x...', 1., 0), ('Halkolaimays', '....x.......x.......x.......x..-', .6, 0), ('Loimuhattu', '..x...x...x...x...x...x...x...x.', .34, .1), ('Lehtihelistin', 'o-o-o-o-o-o-o-o-o-o-o-o-o-o-o-oo', .4, -.3), ('Kapula', '...x..x....x..o....x..x....x..xo', .42, .3)), 0), g=1.8, m=.06)
@loop('Jyry', 'Storm Rumble Kick Loop {k} 1bar', 4, 135)
def _(): d = 4 * Q; k = grid(q, ('Lohkarepotku', 'x...x...x...x...', 1., 0)); r = lp(verb(mix((k, 0), (cut(thunder(1.5, .8, .2), 1.5), 0, .3)), 1.2, .95, .7, 1.6, locut=30), 135, 2); return mix((k, 0, .85), (E(sat(norm(r), 3.), pump(len(r), Q, 1., .55)), 0, .5))
@loop('Kivipuro', 'Water Sixteenth Brook Texture Loop 2bar', 8, 135)
def _(): d = 8 * Q; return groove(d, (E(norm(stream(d, None, 2600, .8, .3)), pat(d, q, 'ooxoo.xoooxoo.xx', .004, .75)), 0, .8), (grid(q, ('Kuplaklik', '...x..o.x..o..x....x..o.x..o.xxo', .4, .3)), 0))
@loop('Tuulimylly', 'Air Gated Wind Chop Loop {k}m 2bar', 8, 126)
def _(): d = 8 * H; w = wind(d, None, 250, 1500, .2); return dub(E(sat(mix((sing(w, F9, .988), 0, .8), (hp(w, 900), 0, .4)), 1.8), pat(d, h, 'x.xx.x.xx.x.xx.o', .004, .75)), h * 3, .4, 4, .22, 1.2, .18)
@loop('Rumpumetsa', 'Wood Tribal Tom Loop {k}m 2bar', 8, 126)
def _(): R = raw('Runkotomi'); return groove(8 * H, (grid(h, (R, 'x.....x...x.....x.....x...x...x.', .8, 0), (semis(R, 7), '...x........x......x........x...', .6, .4), (semis(R, 10), '.......x......xo.......x......oo', .5, -.4), ('Lehtihelistin', 'o.x.o.x.o.x.o.x.o.x.o.x.o.x.o.xo', .4, .2), ('Raksahdus', '....x.......x.......x.......x...', .5, 0)), 0))
@loop('Viitonen', 'Rock Five Against Four Pebble Loop {k} 5beat', 5, 135)
def _(): R = raw('Kvartsi'); return dub(sat(grid(q, ('Piikivi', 'x..x..x..x.xo.x..x..', .6, .3), ('Kuplaklik', '.o...o...o..x....o.o', .4, -.4), (cut(semis(raw('Kivirumpu'), 0), .12), 'x....x....x....x....', .7, 0)), 1.7), q * 3, .35, 3, .18, .7, .1)
@loop('Hallayo', 'Ice Minimal Click Loop 2bar', 8, 126)
def _(): return groove(8 * H, (grid(h, ('Pakkashattu', '..x...x...x...xo..x...x...x..ox.', .5, 0), ('Piikivi', 'x....o..x..o....x....o..x..o..o.', .35, .5), ('Raksahdus', '.......x............x......o....', .4, -.5)), 0), t=.8, m=.16)
@loop('Metsapolku', 'Wood Minimal House Tick Loop {k}m 4bar', 16, 126)
def _(): K = cut(raw('Kelonkolo'), .22); return groove(16 * H, (dub(grid(h, (K, 'x.....o.........x..o............x.....o.....x...x..o......o.....', .55, 0), (semis(K, 3), '..........x...............x...............x...............x.....', .4, .4), (semis(K, -2), '.............o................o..............o................oo', .4, -.4)), h * 3, .5, 6, .3, 1.4, .2), 0, .8), (grid(h, ('Lehtihelistin', '-.o.-.o.-.o.-.oo' * 4, .35, .2), ('Kapula', '....o.......o..-' * 4, .4, 0)), 0))
@loop('Tuhkahattu', 'Fire Ride Style Loop 1bar', 4, 135)
def _(): return groove(4 * Q, (grid(q, ('Loimuhattu', 'x.o.x.o.x.o.x.o.', .5, 0), ('Pakkashattu', 'xoxoxoxoxoxoxoxx', .4, .2)), 0), (E(norm(crackle(4 * Q, 50, 2500, 13000)), pat(4 * Q, q, '..x...x...x...x.', .003)), 0, .3), g=2.4)

# =============================================================== 12 STABS
C_('12 Stabs')
def chordstab(notes, d, f0, f1, res=1.6, g=2.2, n=5): t = T(d); return sat(svf(sum(supersaw(np.full(N(d), hz(m)), n, .14) for m in notes), f1 + (f0 - f1) * np.exp(-t / (d * .22)), res) * 1., g) * dec(d, d * .9)[:, None]
def mat(notes, d, fn, fb=.985): return norm(sing(pad(st(fn), d), notes, fb))
@snd('Sammalkivi', 'Rock Mossy Dub Chord Stab {k}m')
def _(): return dub(mix((norm(chordstab((53, 56, 60, 63), .32, 2200, 260)), 0, .9), (stone(700, 1., d=.06), 0, .3)), H * .75, .62, 10, .5, 2.6, .26)
@snd('Kelohirsi', 'Wood Log Resonator Stab {k}m')
def _(): return dub(sat(mix((mat((41, 53, 60, 63, 68), 1., splinter(.06, 14, bodies=2)), 0, .9), (timber(hz(53), 20, ms=1.4), 0, .4)), 1.7), Q * .75, .5, 7, .36, 1.8, .22)
@snd('Koskikala', 'Water Bubble Chord Stab {k}m')
def _(): return dub(sat(mix(*[(pan(add(bubble(hz(m), .28, .03), bubble(hz(m + 12), .12, .1), .35), p), .004 * i, .9) for i, (m, p) in enumerate(((53, 0), (60, -.5), (63, .5), (68, -.3), (72, .3)))], (norm(chordstab((53, 60, 63), .2, 1500, 300)), 0, .35)), 1.8), H * .75, .56, 8, .44, 2.2, .26)
@snd('Nuotiokivi', 'Fire Burning Saw Stab {k}m')
def _(): c = chordstab((41, 53, 60, 63, 68), .42, 7000, 500, 2., 3.4, 7); return dub(mix((norm(c), 0, .9), (E(crackle(.4, 140), dec(.4, .4)), 0, .25)), Q * .75, .45, 5, .3, 1.3, .18)
@snd('Tuulenhenki', 'Air Breathy Organ Stab {k}m')
def _(): d = .5; y = sum((sine(np.full(N(d), hz(m))) + .4 * sine(np.full(N(d), hz(m + 12))) + .3 * norm(svf(noise(d), hz(m + 12), 25, 'bp'))) for m in (53, 60, 63, 67)); return dub(sat(st(norm(y)) * (ar(N(d), .006, .1) * dec(d, .7))[:, None], 2.), H * .75, .5, 6, .36, 1.8, .24)
@snd('Louhikko', 'Rock Industrial Granite Stab {k}m')
def _(): return verb(sat(mix((mat((41, 48, 53, 56), .7, stone(500, 2., hard=1., d=.2), .975), 0, .9), (hp(raw('Halkio'), 220), 0, .5)), 3.6), 1.2, .18, .5, 1.6)
@snd('Aarniometsa', 'Wood Old Forest Minor Ninth Stab {k}m')
def _(): return dub(sat(mix(*[(pan(timber(hz(m), 85, modes=PLANK, ms=2.2, dull=1.2, hard=.2), p), .003 * i) for i, (m, p) in enumerate(((41, 0), (53, 0), (60, -.5), (63, .5), (67, -.3), (68, .3)))], (norm(chordstab((53, 60, 67), .35, 1400, 220)), 0, .4)), 1.7), H * .75, .52, 7, .38, 2.4, .26)
@snd('Pyorreaukko', 'Water Whirlpool Reese Stab {k}m')
def _(): d = .7; y = chordstab((41, 53, 56, 60), d, 3000, 300, 2.5, 2.6, 7); return dub(chorus(mix((norm(y), 0, .9), (E(stream(d), dec(d, .5)), 0, .25)), 1.6, .006, .008, .8), Q * .75, .5, 6, .32, 1.6, .2)
@snd('Ukonvaaja', 'Storm Thunder Rave Stab {k}m')
def _(): return verb(sat(mix((norm(chordstab((41, 53, 56, 60, 65), .36, 9000, 900, 1.8, 3.8, 7)), 0, .9), (cut(sat(thunder(1.2, 2.5, 1.2), 2), 1.2), 0, .5)), 2.4), 2., .24, .45, 2.)
@snd('Hiiltynyt', 'Fire Charred Detroit Chord {k}m')
def _(): return dub(sat(mix((norm(chordstab((53, 56, 60, 63, 67), .7, 3800, 700, 1.3, 1.8, 5)), 0, .9), (E(crackle(.5, 60), dec(.5, .5)), 0, .16)), 1.6), H, .4, 4, .24, 2., .24)

# =============================================================== 13 INTROS
C_('13 Intros')
def grow(d, a, b=1.): u = u_(d); return np.clip((u - a) / max(b - a, 1e-6), 0, 1) ** 1.2
def tail(d, a, b=0.): return grow(d, a, b)
def tile(name, d): x = raw(name); r = next(r for r in REG if r['name'] == name); n = N(r['beats'] * 60 / r['bpm']); x = dsp.st(np.concatenate([x, np.zeros((max(0, n - len(x)), 2))])); w = x[:n].copy(); k = len(x) - n; w[:min(k, n)] += x[n:n + min(k, n)]; return np.tile(w, (int(np.ceil(N(d) / n)) + 1, 1))[:N(d)]
@to('Aamunkoi', 'Air Dawn over the Lake Intro {k}m', (32, 64))
def _():
    d = bt(64) * H; w = wind(d, .5 + .3 * wander(d, .3), 160, 900, .2); p = sing(w, F9, .992); return mix((E(svf(p, eline(d, (0, 350), (1, 5200)), 1.1), .25 + .75 * grow(d, 0, .8)), 0, .7), (w, 0, .3), (E(tile('Tippuva', d), grow(d, .25, .7)), 0, .45), (E(tile('Kaislikko', d), grow(d, .5, .9)), 0, .35), (raw('Huuhkaja'), 4 * H, .3), (raw('Huuhkaja'), (bt(64) / 2 + 4) * H, .25), (E(noisebed(d, eline(d, (0, 200), (.75, 300), (1, 9000)), 2), grow(d, .75) ** 2), 0, .4))
@to('Kaivoskuilu', 'Rock Mine Shaft Techno Intro {k}', (32, 64), 135)
def _():
    d = bt(64) * Q; o = [(verb(cut(raw('Halkio'), .8), 4.5, .7, .6, 3.), t * Q, g) for t, g in [(i * 8, .45) for i in range(bt(64) // 8)]]; dr = svf(saw(np.full(N(d), hz(29))) + .3 * noise(d), 90 + 900 * grow(d, .1, 1.) * (.7 + .3 * np.sin(2 * np.pi * T(d) / (8 * Q))), 2.5); return sat(mix((st(norm(dr)), 0, .4), *o, (E(tile('Kivipaja', d), grow(d, .25, .85)), 0, .45), (E(tile('Jyry', d), np.where(u_(d) > .5, .9, 0.)), 0, .55), (E(noisebed(d, eline(d, (0, 200), (.75, 300), (1, 9000)), 2), grow(d, .75) ** 2), 0, .4)), 1.6)[:N(d)]
@to('Nuotiopaikka', 'Fire Campfire Deep House Intro {k}m', (32, 64))
def _():
    d = bt(64) * H; f = fire(d, None, 60, 1., .25); c = mix(*[(raw('Aarniometsa'), (i * 8 + 3.5) * H, .5) for i in range(bt(64) // 8)]); return mix((E(f, line(d, (0, .9), (1, .35))), 0, .5), (fence(c, d), 0, .8), (E(tile('Metsapolku', d), grow(d, .2, .6)), 0, .5), (E(tile('Kivijono', d), np.where(u_(d) > .5, .8, 0.)), 0, .5), (E(tile('Kaislikko', d), grow(d, .5, .8)), 0, .35))
@to('Suma', 'Water Log Drive Percussion Intro', (32,), 126)
def _(): d = 32 * H; return mix((E(norm(stream(d, None, 3600)), .5 - .3 * u_(d)), 0, .5), (E(tile('Puuseppa', d), .15 + .85 * grow(d, .1, .6)), 0, .8), (E(tile('Kaislikko', d), grow(d, .5, .9)), 0, .4), (raw('Tukkilautta'), 0, .6), (raw('Halkopino'), 28 * H, .7))
@to('Myrskyrintama', 'Storm Front Techno Intro {k}', (32, 64), 135)
def _():
    d = bt(64) * Q; r = bp(ns(d), 1400, 10000, 1); T_ = [(thunder(5., .3 + 1.4 * v, v), v * d, .3 + .5 * v) for v in (0, .25, .5, .72)]; return sat(mix((E(norm(r), .1 + .5 * grow(d, .1)), 0, .45), *T_, (E(tile('Jyry', d), np.where(u_(d) > .5, 1., 0.)), 0, .6), (E(tile('Tuhkahattu', d), grow(d, .5, .9)), 0, .35), (E(wind(d, .4 + .9 * u_(d), 140, 1000, .3), grow(d, 0)), 0, .4)), 1.5)[:N(d)]
# =============================================================== 14 OUTROS
C_('14 Outros')
@fro('Iltarusko', 'Air Sunset Dissolving Outro {k}m', (32, 64))
def _():
    d = bt(64) * H; w = wind(d, .8 - .4 * u_(d), 160, 900, .2); return E(mix((E(svf(sing(w, F9, .992), eline(d, (0, 6000), (1, 260)), 1.1), 1 - .5 * u_(d)), 0, .7), (w, 0, .35), (E(tile('Tippuva', d), 1 - grow(d, .2, .7)), 0, .5), (E(tile('Kaislikko', d), 1 - grow(d, 0, .45)), 0, .4), (raw('Kurki'), bt(64) * .55 * H, .2), (raw('Huuhkaja'), bt(64) * .75 * H, .25)), line(d, (0, 1), (.7, .8), (1, 0)))
@fro('Tuhka', 'Fire Embers Going Out Outro {k}m', (32, 64))
def _():
    d = bt(64) * H; f = crackle(d, 45, env=np.linspace(1, .15, 64)); c = mix(*[(lp(raw('Sammalkivi'), 5000 * .8 ** i), i * 8 * H, .7 * .88 ** i) for i in range(bt(64) // 8)]); return E(mix((norm(f), 0, .4), (fence(c, d), 0, .8), (E(tile('Metsapolku', d), 1 - grow(d, .1, .6)), 0, .5), (E(tile('Pohjavesi', d), np.where(u_(d) < .5, .9, 0.)), 0, .5)), line(d, (0, 1), (.8, .7), (1, 0)))
@fro('Sortuma', 'Rock Cave In Techno Outro {k}', (32, 64), 135)
def _():
    d = bt(64) * Q; r = rubble(d, np.interp(np.linspace(0, 1, 256), (0, .02, .1, 1), (1, .5, .12, .02)), 40); return E(sat(mix((raw('Louhinta'), 0, .8), (r, 0, .5), (E(tile('Jyry', d), np.where(u_(d) < .5, 1., 0.)), 0, .6), (E(tile('Kivipaja', d), 1 - grow(d, .25, .75)), 0, .4), (st(svf(saw(np.full(N(d), hz(29))), eline(d, (0, 900), (1, 60)), 2.)), 0, .35)), 1.6)[:N(d)], line(d, (0, 1), (.75, .8), (1, 0)))
@fro('Sateen_Jalkeen', 'Water After the Rain Outro {k}m', (32,))
def _():
    d = 32 * H; r = bp(ns(d), 1500, 11000, 1); dr = [(raw('Lampi'), t, rn(.15, .4)) for t in d * np.sort(dsp.rng.random(9)) * .85]; return E(mix((E(norm(r), eline(d, (0, .8), (1, .02))), 0, .4), (E(norm(stream(d)), eline(d, (0, .9), (1, .1))), 0, .4), *dr, (sing(wind(d, .5 + 0 * T(d)), F9, .992), 0, .45), (E(tile('Tippuva', d), 1 - grow(d, .3, .8)), 0, .5)), line(d, (0, 1), (.7, .8), (1, 0)))

# =============================================================== 15 ATMOSPHERES
C_('15 Atmospheres')
def atm(name, desc, bpm=126, beats=32): return loop(name, desc, beats, bpm)
@atm('Kosken_Humina', 'Water Pumped Rapids Bed {k}m 8bar')
def _(): d = 32 * H; s = bed(stream(d + 1), d); p = bed(sing(stream(d + 2), F9, .991), d); return mix((E(norm(p), pump(N(d), H, .85)), 0, .8), (E(norm(s), pump(N(d), H, .6)), 0, .3))
@atm('Hongikko', 'Air Pine Forest Drone {k}m 8bar')
def _(): d = 32 * H; e = d + 2.5; w = wind(e, None, 150, 800, .1); y = sing(w, (41, 53, 60, 63, 67), .994); return mix((bed(norm(chorus(y, .3, .004, .01, .5)), d), 0, .8), (bed(w, d), 0, .25))
@atm('Luolan_Syke', 'Rock Cave Pulse Drone {k} 8bar', 135)
def _():
    d = 32 * Q; e = d + 2; b = svf(ns(e), 90 + 260 * (.5 + .5 * np.sin(2 * np.pi * T(e) / (8 * Q))), 3.); s = bed(sing(b, (29, 41, 48), .985), d); p = mix(*[(verb(lp(cut(raw('Rumpukivi'), .3), 1500), 4., .8, .6, 3.), t * Q, .3) for t in (3, 11.5, 19, 27.5)]); return mix((E(norm(s), pump(N(d), Q, .7)), 0, .8), (p, 0, .7), (gravel(d, 5, heavy=1.6), 0, .08))
@atm('Hiillosyo', 'Fire Embers and Chord Haze {k}m 8bar')
def _():
    d = 32 * H; e = d + 2; c = sum(supersaw(np.full(N(e), hz(m)), 5, .15) for m in (53, 56, 60, 63, 67)); c = svf(norm(c), 520 * np.exp(.35 * wander(e, .4)), 1.1); return mix((E(bed(chorus(c, .4, .004), d), pump(N(d), H, .6)), 0, .75), (norm(crackle(d, 26)), 0, .5), (bed(flames(e, None, 1., 0), d), 0, .15))
@atm('Ukkosyo', 'Storm Distant Thunder and Rain 8bar', 135)
def _(): d = 32 * Q; e = d + 1; r = bed(np.stack([lp(bp(noise(e), 1200, 11000, 1), 8000, 1) for _ in (0, 1)], 1), d); t = [(thunder(5., rn(.25, .6), 0.), x, rn(.4, .9)) for x in (.4, d * .3, d * .55, d * .8)]; return mix((norm(r), 0, .35), (norm(bursts(d, dsp.rng.random(int(90 * d)), dsp.rng.random(int(90 * d)) ** 3, dsp.rng.uniform(1500, 7000, int(90 * d)), 2., .006)), 0, .3), *t)
@atm('Lintukoto', 'Life Night Forest with Crickets 8bar')
def _():
    d = 32 * H; e = d + 1; w = bed(wind(e, .45 + .1 * wander(e, .4), 200, 1100, .08), d); s = [(raw('Sirkka') * .3, t * H, rn(.5, 1)) for t in (0, 4, 8, 12, 16, 20, 24, 28)]; return mix((w, 0, .5), *s, (raw('Huuhkaja'), 6 * H, .3), (raw('Huuhkaja'), 22 * H, .2), (raw('Korppi'), 15 * H, .12), (bed(leaves(e, .4 + .5 * np.abs(wander(e, .5)), 500), d), 0, .15))
