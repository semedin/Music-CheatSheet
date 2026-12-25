"""python3 talk4.py PREACHER VOICE_LESSON SPOT JFK LSD TEENS LOOKS RUSSELL GROVE SIXTIES OUTDIR [--keys] [names]
Fourth batch: teenagers interviewed in 1966 (SIXTIES), and what the other voices answer them. Built with the tools of talk3.py.
The recordings are not in this repository."""
import sys, zlib
import numpy as np
import dsp, talk, talk3
from talk3 import *

talk.W['Y'] = dict(tworld=(3.74, 4.58), teenage=(3.8, 4.2), worldw=(4.2, 4.58), toughluck=(9.46, 10.54), toughw=(10.02, 10.54), different=(10.98, 11.62), diffw=(11.2, 11.62), change=(11.66, 13.46), changew=(12.42, 12.92), happen=(13.76, 15.64), yn=(13.76, 14.34), next=(15.3, 15.64), clothes=(15.66, 17.92), yn2=(15.66, 16.2),
    records=(18.16, 20.0), yn3=(18.16, 18.74), recordsw=(19.3, 19.64), stack=(20.06, 22.24), larger=(21.46, 21.85), larger2=(21.85, 22.24), sudden=(22.6, 23.12), sudfeel=(22.6, 24.92), feeling=(23.38, 24.92), genw=(24.26, 24.92), bond=(25.68, 28.88), feeldiff=(28.88, 31.4), something=(34.28, 35.64),
    splash=(35.9, 38.82), gig=(36.66, 37.82), gigw=(36.74, 37.3), splashw=(37.28, 37.82), tocome=(38.0, 38.82), scared=(39.4, 40.32), future=(40.78, 42.12), futurew=(41.76, 42.12), cant=(45.3, 46.02), life=(55.6, 57.92), outlife=(57.38, 57.88), goof=(58.1, 58.86), another=(31.4, 33.1), whynot=(59.9, 60.32),
    take=(69.4, 70.3), seven=(70.26, 71.74), sevenw=(70.86, 71.74), parents=(72.2, 73.3), parentsw=(72.52, 73.06), bug=(73.26, 74.08), bugw=(73.7, 74.08), where=(74.06, 74.7), when=(74.9, 75.74), who=(75.74, 76.5), time=(76.54, 77.66), phone=(77.96, 79.52), phonew=(78.68, 79.02), toolong=(79.0, 79.52),
    whatdo=(79.86, 80.37), youdo=(80.02, 80.37), tryout=(80.4, 81.14), ownphone=(81.18, 82.12), bills=(82.12, 83.12), owncar=(84.6, 85.6), carw=(85.13, 85.6), free=(85.7, 86.62), freew=(85.92, 86.2), bit=(86.18, 86.62), rope=(86.86, 88.18), decide=(94.56, 95.68), telling=(98.0, 99.32), onlyway=(100.76, 103.26), learn=(102.52, 103.26), learnw=(102.9, 103.26), ownexp=(106.34, 107.5), stopus=(107.8, 108.72), stopw=(108.32, 108.72))
REG = []; SETS = ['25 Kullervon Nuoruus - Teenagers 1966', '26 Nuotiopiiri - Cross Talk 4']


def snd(name, desc, kind='shot', **k):
    def d(fn): REG.append(dict(name=name, desc=desc, kind=kind, fn=fn, set=SET, **k)); return fn
    return d
def dry(*rows):
    for nm, de, k in rows: snd(nm, de + ' dry')(lambda k=k: w(k))
def tele(x): return sat(bp(x, 380, 3100, 3) * 2, 2.6)
def ringer(d, f=(440, 480)):
    """An old bell telephone, two gongs and a clapper."""
    n = int(d * 21); return mix(*[(pan(modal(np.array((1, 1.51, 2.32, 3.1)) * (1180 if i % 2 else 1395), (.5, .4, .25, .15), (1, .5, .4, .25), .5), .15 * (-1) ** i), i / 21, .5 + .3 * (i % 2)) for i in range(n)])


# =============================================================== the teenagers
SET = 0
dry(('Teinien Maailma', 'A Teenage World', 'Y.tworld'), ('Huono Tuuri', 'Thats Their Tough Luck', 'Y.toughluck'), ('Se On Erilaista', 'Its Different', 'Y.different'), ('Aina Muutos', 'Theres Always a Change Going On', 'Y.change'), ('Ikina Tieda', 'You Never Know Whats Gonna Happen Next', 'Y.happen'), ('Uudet Vaatteet', 'You Never Know What New Clothes Youre Gonna Have', 'Y.clothes'), ('Uudet Levyt', 'You Never Know What the New Records Are Gonna Be', 'Y.records'),
    ('Levypino', 'My Stack of Records Keeps Getting Larger Larger', 'Y.stack'), ('Sukupolvi', 'A Feeling of Being a Generation', 'Y.feeling'), ('Side', 'Some Sort of Bond with Every Other Teenager on the Street', 'Y.bond'), ('Jotain Sanottavaa', 'Well Have Something to Say', 'Y.something'), ('Valtava Loiskahdus', 'Well Make a Gigantic Splash in the World to Come', 'Y.splash'), ('Pelottaa', 'I Get Scared', 'Y.scared'), ('Kaukana Edessa', 'Too Far Ahead in the Future', 'Y.future'),
    ('Kaikki Irti', 'I Want to Get as Much as I Can Out of Life', 'Y.life'), ('Pelleilen', 'I Goof Around a Lot', 'Y.goof'), ('Toinen Polvi', 'Ive Never Experienced Another Generation', 'Y.another'), ('Miksi Ei', 'Why Not', 'Y.whynot'), ('En Kesta', 'I Just Cant Take It', 'Y.take'), ('Seitseman Vanha', 'They Act Like Im Seven Years Old', 'Y.seven'), ('Vanhemmat', 'You Know How Parents Are', 'Y.parents'), ('Aina Kimpussa', 'They Always Bug You', 'Y.bug'), ('Minne Menet', 'Where Youre Going', 'Y.where'), ('Mihin Aikaan', 'What Time Youre Going to Be Back', 'Y.time'),
    ('Puhelimessa', 'Dont Stay on the Phone Too Long', 'Y.phone'), ('Mita Teet', 'So What Do You Do', 'Y.whatdo'), ('Yrita Paasta', 'You Try to Get Out of It', 'Y.tryout'), ('Oma Auto', 'Then You Get Your Own Car', 'Y.owncar'), ('Vahan Vapaa', 'Youre Free a Little Bit', 'Y.free'), ('Koysi', 'Hes Still Holding on the Rope', 'Y.rope'), ('Mita Tehda', 'Theyre Telling Us What to Do', 'Y.telling'), ('Me Opimme', 'Were Gonna Learn', 'Y.learn'), ('Pysayttaa Meidat', 'Theyre Trying to Stop Us', 'Y.stopus'))

@snd('Ikina Tieda Koukku', 'You Never Know House Hook 4bar', 'loop', **H4)
def _(): return out(grv(h, ('Y.happen', 4, 1., -.2), ('Y.yn', 20, .8, .5), ('Y.yn2', 26, .7, -.5), ('Y.records', 36, 1., .2), ('Y.yn3', 52, .85, -.4), ('Y.yn', 57, .8, .4), ('Y.next', 60, .9, -.3, 0, 1.4), ('Y.next', 61.5, .8, .3, 3, 1.4), ('Y.next', 63, .7, 0, 5, .95)))

@snd('Ikina Tieda Laulu', 'You Never Know Vocoder Fm 2bar', 'loop', keyed=True, **H2)
def _():
    a = talkbox('Y.yn', (53, 56, 60), (41, 53, 60, 63, 68), .7, 1.); b = talkbox('Y.yn2', (60, 58, 56), (39, 51, 58, 63, 67), .7, 1.); c = talkbox('Y.yn3', (63, 60, 58), (44, 56, 60, 63, 67), .7, 1.); n = talkbox('Y.next', (60,), (37, 53, 56, 60, 68), .7, 1.1)
    return out(seqw(8 * H, (a, 4 * h, 1.), (b, 12 * h, .95), (c, 20 * h, 1.), (pan(n.mean(1), -.4), 26 * h, .8), (pan(n.mean(1), .4), 29 * h, .7)), wet=.24, mix_=.18, room=1.3)

@snd('Suurempi Suurempi', 'Larger Larger Larger Growing Build 2bar', 'to', **H2)
def _():
    o = []; d = 8 * H; t = 0.; i = 0
    while t < 31.9:
        v = t / 32; g = 4 if t < 8 else 2 if t < 24 else 1; x = tight(('Y.larger', 'Y.larger2')[i % 2], .45, .03); s = -9 + 14 * v; o += [(pan(semis(x, s)[:N(h * g * .96)], p * v), t * h + .006 * j, (.35 + .65 * v) * (1 if j == 0 else .5 * v)) for j, p in enumerate((0, -.9, .9))]; t += g; i += 1
    y = pad(mix(*o), d)[:N(d)]; u = np.linspace(0, 1, len(y)); return cut(sat(verb(mix((svf(y, 500 * 28 ** u, 1.1), 0), (norm(E(svf(ns(d), 400 * 24 ** u, 1.8, 'bp')[:len(y)], u ** 2.5)), 0, .2)), 1., .16), 2.2), d)

@snd('Levypino Kasvaa', 'Stack of Records Scratched Up 2bar', 'loop', **H2)
def _():
    r_ = w('Y.recordsw'); u = np.linspace(0, 1, N(2.8 * h)); sc = lambda k, a: (warp(np.concatenate([r_, rev(r_), r_]), 1.3 + a * np.sin(2 * np.pi * u * k)) * ar(len(u), .003, .01))[:len(u)]
    return out(grv(h, ('Y.stack', 14, 1.), (sc(2, 1.1), 17, .8, .4), (sc(3, 1.2), 20, .8, -.4), ('Y.recordsw', 23, .9, .2, 0, 2.6), ('Y.larger', 26, .85, -.4, 0, 2.7), ('Y.larger2', 29, .9, .4, 3, 2.7)), wet=.14)

@snd('Valtava Laiske', 'Gigantic Splash with Real Water Weight')
def _():
    x = w('Y.gig'); t = .62; s = st(raw('Avanto')); m = st(raw('Ahti')); b = sine(eline(1.8, (0, 120), (.1, 50), (1, hz(29)))) * dec(1.8, 1.5) * ar(N(1.8), .004, .2); z = E(svf(ns(2.4), eline(2.4, (0, 9000), (.2, 3500), (1, 300)), 1., 'lp')[:N(2.4)], np.minimum(1, T(2.4) / .01)[:N(2.4)] * dec(2.4, 1.5))
    return verb(sat(mix((x, 0, 1.), (norm(s)[:N(2.6)], t, .4), (norm(m)[:N(2.4)], t + .25, .3), (norm(z), t, .5), (b, t, .7)), 1.9), 3., .3, .45, 2.2)

@snd('Loiskahdus Koukku', 'Gigantic Splash Techno 2bar', 'loop', **T2)
def _(): return dub(sat(grv(q, ('Y.gigw', 4, 1., 0, -3), ('Y.splashw', 8, 1., .3, -3, 3.8), ('Y.splashw', 13, .5, -.7, -5, 1.8), ('Y.gigw', 20, 1., 0, -3), ('Y.splashw', 24, 1., -.3, -3, 2.8), ('Y.splashw', 27, .8, .5, -5, 1.4), ('Y.splashw', 28.5, .8, -.5, -7, 1.4), ('Y.splashw', 30, .8, 0, -8, 1.8)), 2.4), Q * .75, .5, 6, .3, 1.8, .5)

@snd('Hyttysvanhemmat', 'They Always Bug You with Insects')
def _():
    x = w('Y.bug'); a = st(raw('Hyttynen')); b = w('Y.bugw'); return verb(sat(mix((x, 0, 1.), (norm(a)[:N(3.)], .45, .3), *[(pan(ring(semis(b, 3 + 2 * i), 90 + 40 * i), .8 * np.sin(2 * i)), .82 + .11 * i, .6 * .86 ** i) for i in range(9)]), 1.8), 1.4, .18, .4)

@snd('Kuulustelu Kotona', 'Where When Who What Time Rolling Interrogation 4bar', 'loop', **T4)
def _(): return out(grv(q, ('Y.bug', 6, 1., 0, -2), ('Y.where', 18, .95, -.6, -2), ('Y.when', 26, .95, .6, -2), ('Y.who', 34, .95, -.6, -2), ('Y.time', 44, 1., .6, -2), ('Y.bugw', 52, .8, 0, -3, 1.8), ('Y.bugw', 54, .8, -.5, -3, 1.8), ('Y.bugw', 56, .85, .5, -5, 1.4), ('Y.bugw', 57.5, .85, -.5, -5, 1.4), ('Y.bugw', 59, .85, .5, -7, 1.4), ('Y.bugw', 60.5, .85, -.5, -7, 1.4), ('Y.bugw', 62, .9, 0, -8, 1.4)), 135, drive=2.2, dark=.5)

@snd('Luuri Korvalla', 'Dont Stay on the Phone Too Long Telephone FX')
def _(): x = tele(w('Y.phone')); return verb(sat(mix((ringer(.75), 0, .4), (hit(3, 400, 5000), 1.02, .5), (x, 1.15, .95), *[(pan(lp(tele(w('Y.toolong')), 3000 * .8 ** i), .7 * (-1) ** i), 2.72 + .36 * i, .55 * .7 ** i) for i in range(6)]), 1.7), 1.6, .16, .5, 1.3)

@snd('Puhelinluuppi', 'Phone Phone Too Long House 2bar', 'loop', **H2)
def _(): t = lambda k: tele(w(k)); return out(grv(h, (t('Y.phone'), 6, 1.), (t('Y.phonew'), 14, .7, -.6, 0, 1.8), (t('Y.phonew'), 16, .7, .6, 0, 1.8), (t('Y.toolong'), 20, .9, 0), ('Y.phonew', 24, .85, -.4, 3, 1.8), ('Y.phonew', 26, .85, .4, 3, 1.8), ('Y.phonew', 28, .85, -.4, 5, 1.4), ('Y.phonew', 29.5, .85, .4, 7, 1.8), (ringer(.18).mean(1), 31, .25)), wet=.18)

@snd('Mita Teet Koukku', 'What Do You Do You Try to Get Out of It 2bar', 'loop', **H2)
def _(): return out(grv(h, ('Y.youdo', 2, 1., -.3), ('Y.youdo', 6, .85, .3, 0, 2.8), ('Y.tryout', 12, 1.), ('Y.youdo', 18, 1., -.3), ('Y.youdo', 21, .8, .3, 3, 2.6), ('Y.youdo', 24, .8, -.3, 5, 2.6), ('Y.tryout', 29, 1.)))

@snd('Koysi Venyy', 'Holding on the Rope Stretched Till It Snaps')
def _():
    x = w('Y.rope'); i = N(.98); s = x[i:]; n = N(3.); u = np.linspace(0, 1, n); z = stretch(s, 3., .16)[:n]; z = E(warp(pad(z, 3.6), 1 + .5 * u ** 3)[:n], np.minimum(1, u / .05) * (.6 + .4 * u)); return verb(sat(mix((x[:i + N(.1)], 0, .95), (norm(comb(z, 90 * 2 ** (2.6 * u), .8)), .95, .55), (norm(z), .95, .4), (norm(st(raw('Railo')))[:N(1.8)], 3.75, .7)), 2.), 2., .24, .4, 1.8)

@snd('Seitseman', 'Seven Years Old Shrinking to a Child')
def _():
    x = w('Y.sevenw'); return verb(sat(mix((w('Y.seven'), 0, .95), *[(pan(retune(x, (55 + 3 * i, 53 + 3 * i), .92 ** i, 1 + .07 * i), .6 * (-1) ** i), 1.5 + .62 * sum(.9 ** j for j in range(i)), .8 * .9 ** i) for i in range(6)]), 1.7), 1.6, .2, .35)

@snd('Vapaa', 'Free Sung in Harmony Fm', keyed=True)
def _(): return verb(echo(sat(sung('Y.freew', (60, 63, 65, 63), 3.4, ((2, .45, -.7), (4, .45, .7), (7, .25, .2), (-7, .35, 0))), 1.6), H * .75, .5, 6, .28, 450, 5000), 3.4, .38, .3, 2.)

@snd('Vapaa Riffi', 'Free Soul Chop Riff Fm 2bar', 'loop', keyed=True, **H2)
def _():
    o = []
    for i, (t, m, l, g) in enumerate(((0, 60, 3, 1), (3, 63, 3, .9), (6, 65, 4, 1), (11, 63, 2, .8), (13, 60, 3, .9), (16, 58, 3, 1), (19, 60, 3, .9), (22, 56, 4, .95), (27, 58, 2, .85), (29, 63, 3, .9))): x = tune('Y.freew', m, 1.5, 1.05); s = max(0, N(hitp(x) - .035)); o += [(pan(fit(x[s:], l * h * 1.02), .25 * (-1) ** i), t * h, g), (pan(fit(tune('Y.freew', step(m, 2), 1.5, 1.09)[s:], l * h), -.75 * (-1) ** i), t * h + .009, .32 * g)]
    return out(mix(*o), wet=.27, room=1.4, mix_=.22, dark=.3)

@snd('Sukupolvi Nousee', 'Feeling of Being a Generation Breakdown 8bar Fm', 'loop', keyed=True, **H8)
def _():
    p = pad_('Y.freew', 60, ((53, 60, 68), (56, 63, 67), (49, 60, 65), (51, 58, 67)), 8 * H); y = mix((p, 0, .42), (w('Y.sudfeel'), 6 * h, 1.), (w('Y.bond'), 40 * h, .95), (w('Y.something'), 76 * h, 1.), (w('Y.genw'), 96 * h, .6), (crowd('Y.genw', 7, .05), 108 * h, .45)); return dub(sat(y, 1.5), H * .75, .42, 6, .24, 3., .38)

@snd('Muutos', 'Always a Change Going On Techno 2bar', 'loop', **T2)
def _(): return out(grv(q, ('Y.change', 8, 1., 0, -2), ('Y.changew', 18, .9, -.5, -2, 2.8), ('Y.changew', 21, .85, .5, 0, 2.8), ('Y.changew', 24, .85, -.5, 3, 1.8), ('Y.changew', 26, .85, .5, 0, 1.8), ('Y.changew', 28, .85, -.5, -4, 1.8), ('Y.changew', 30, .85, .5, -7, 1.8)), 135, drive=2.3, dark=.5)

@snd('Erilainen', 'Different Every Time Morphing Repeats')
def _():
    x = w('Y.diffw'); f = (lambda z: z, lambda z: tele(z), lambda z: semis(z, -7), lambda z: rev(z), lambda z: ring(z, 210), lambda z: crush(z, 5, 5200), lambda z: semis(z, 7), lambda z: retune(z, (41, 53), 1.3)); return verb(sat(mix((w('Y.different')[:N(.22)], 0, .9), *[(pan(norm(np.asarray(g(x))), .6 * (-1) ** i * (i > 0)), .22 + .42 * i, .95 * .95 ** i) for i, g in enumerate(f)]), 1.9), 1.8, .2, .4, 1.6)

@snd('Tulevaisuus', 'Too Far Ahead in the Future Tunnel')
def _():
    x = w('Y.future'); y = [(x, 0, .95)] + [(pan(lp(semis(w('Y.futurew'), -1.2 * i), 8000 * .76 ** i), .7 * np.sin(2 * i)), 1.32 + .34 * i * 1.09 ** i, .8 ** i) for i in range(1, 11)]; return verb(sat(mix(*y), 1.8), 4., .38, .5, 2.7, .03)

@snd('Miksi Ei Nousu', 'Why Not Stutter Build 1bar', 'to', **HB)
def _(): return build_(('Y.whynot',), 16, h, 7, 4)

@snd('En Kesta Enaa', 'I Just Cant Take It Predrop 2bar', 'to', **T2)
def _():
    d = 8 * Q; s = tight('Y.take', .13, .02); u = np.linspace(0, 1, N(d)); y = mix((w('Y.take'), 2 * q, 1.), (w('Y.take'), 10 * q, .8), *[(pan(semis(s, i * .6), .7 * (-1) ** i), (18 + i if i < 6 else 24 + (i - 6) * .5) * q, .35 + .035 * i) for i in range(18)]); return cut(sat(verb(mix((st(pad(y, d))[:N(d)], 0), (E(svf(ns(d), 250 * 40 ** u, 2, 'bp')[:N(d)], u ** 3), 0, .3)), .8, .1), 2.2), d)

@snd('Autolla Pois', 'Your Own Car Drive Away')
def _():
    x = mix((w('Y.owncar'), 0), (w('Y.free'), 1.02)); L = len(x) / SR; d = 3.6; f = eline(d, (0, 48), (.18, 95), (.2, 62), (.42, 128), (.44, 84), (1, 210)); e = sat(svf(saw(f) + .5 * saw(f * .5), eline(d, (0, 500), (1, 2600)), 2.) * 1.5, 2.4); u = np.linspace(0, 1, len(e)); return verb(sat(mix((x, 0, 1.), (st(norm(e)) * np.stack([np.cos(u * 1.45), .35 + .65 * np.sin(u * 1.5)], 1) * (np.minimum(1, u / .1) * (1 - u) ** 1.1)[:, None] * ar(len(u), .01, .3)[:, None], L - 1.2, .4)), 1.8), 2., .2, .5, 1.8)

@snd('Oppia Itse', 'Were Gonna Learn Chant with Crowd 4bar', 'loop', **H4)
def _(): c = crowd('Y.learnw', 6, .04).mean(1); return out(grv(h, ('Y.onlyway', 22, 1.), ('Y.learnw', 28, .7, .4, 0, 2.6), ('Y.learn', 36, .95, -.3), (c, 41, .8, 0), ('Y.learn', 44, .95, .3), (c, 49, .8, 0), ('Y.ownexp', 58, 1.), ('Y.learnw', 62, .6, 0, 3, 1.6)))

@snd('Pysayta', 'Trying to Stop Us Tape Stop')
def _(): x = w('Y.stopus'); return verb(sat(mix((tape(x, .62, 1.75), 0, 1.), (semis(w('Y.stopw'), -12), .55, .3)), 2.), 1.4, .18, .5)

# =============================================================== answered by the rest
SET = 1
@snd('Ikina Tieda Syke', 'You Never Know the Beat the Beat 4bar', 'loop', **H4)
def _(): return out(grv(h, ('Y.yn', 4, 1., -.3), ('P.the1', 14, .7), ('P.beat1', 16, 1.), ('P.the2', 19, .7), ('P.beat2', 20, 1.), ('P.the_', 23, .7), ('P.beat', 24, 1.), ('P.beat', 27, .5, .7, 0, .95), ('Y.yn2', 36, 1., -.3), ('Y.yn3', 42, .8, .3), ('P.beatbig', 48, 1.1), ('Y.next', 51, .8, .4, 0, 1.8), ('P.beatbig', 53, 1.), ('Y.next', 55, .8, -.4, 0, 1.8), ('P.beatbig', 58, 1.), ('Y.next', 60, .8, .4, 3, 1.4), ('P.beat', 61.5, .8, 0, 3, 1.), ('P.beat', 63, .8, 0, 5, .9)))

@snd('Ikina Tieda Strutsi', 'You Never Know Whats Gonna Happen an Ostrich')
def _(): return verb(sat(mix((w('Y.happen'), 0, .95), (tape(w('V.ostrich'), .62, 1.5), 2.05, 1.), (semis(w('V.ostrichw'), -12), 2.25, .35)), 1.8), 1.8, .2, .5, 1.6)

@snd('Vanhempien Rakkaus', 'You Know How Parents Are Love Is Wise 4bar', 'loop', **H4)
def _(): return out(grv(h, ('Y.parents', 6, 1., -.3), ('T.yeah', 14, .8, .4, 0, 3), ('R.love', 24, 1., .25), ('Y.parentsw', 34, .8, -.4), ('Y.bug', 42, 1., -.3), ('R.lovew', 52, .9, .3), ('R.lovew', 55, .5, -.6, 0, 1.8), ('R.lovew', 57, .5, .6, 3, 1.8), ('R.wise', 60, .95, 0, 0, 3.6)))

@snd('Mita Teet Happo', 'What Do You Do Love Money Acid Beat 4bar', 'loop', **H4)
def _(): return out(grv(h, ('Y.whatdo', 4, 1., -.3), ('Y.youdo', 10, .7, .5, 0, 3), ('R.lovew', 16, 1.), ('A.moneyw', 20, 1.), ('G.mind', 24, 1., 0, 0, 3.6), ('P.beatbig', 28, 1.1), ('Y.whatdo', 36, 1., .3), ('Y.tryout', 44, .95, .3), ('R.lovew', 48, 1., -.3), ('A.moneyw', 51, .95, .3), ('G.trip', 54, 1.), ('P.beatbig', 57, 1., -.3), ('P.beatbig', 60, 1.1), ('P.beat', 62, .6, .6, 3, .95), ('P.beat', 63, .6, -.6, 5, .9)))

@snd('Kaikki Sukupolvet', 'A Generation in the Beat Vocoder Fm 4bar', 'loop', keyed=True, **H4)
def _():
    a = talkbox('Y.feeling', (53, 56, 58, 60, 63, 60), (41, 53, 60, 63, 68), .6, 1.); b = talkbox('P.inthebeat', (60, 58, 56), (37, 53, 56, 60, 68), .6, 1.); c = talkbox('Y.genw', (65, 63, 60), (44, 56, 60, 63, 67), .62, 1.); e = talkbox('P.beatbig', (60,), (39, 51, 58, 63, 67), .65, 1.)
    return dub(sat(seqw(16 * H, (a, 12 * h, 1.), (b, 24 * h, .95), (c, 36 * h, .95), (b, 44 * h, .9), *[(pan(fit(e, 1.9 * h).mean(1), .45 * (-1) ** i), t * h, .8) for i, t in enumerate((50, 53, 56, 58, 61))]), 1.8), H * .75, .44, 5, .24, 1.5, .38)

@snd('Uudet Aseet Loiske', 'Boundaries Dissolving Gigantic Splash 4bar', 'loop', **T4)
def _(): return dub(sat(grv(q, ('G.bounds', 8, 1., -.25, -2), ('G.dissolve', 16, .5, .7, -5, 3.8), ('Y.gig', 26, 1., .2, -3), ('Y.splashw', 31, .5, -.7, -5, 2), ('G.merging', 44, .95, -.2, -2), ('Y.gigw', 52, 1., 0, -4), ('Y.splashw', 56, 1., 0, -4), ('Y.splashw', 59, .6, .7, -7, 1.8), ('Y.splashw', 61, .55, -.7, -9, 1.8)), 2.2), Q * .75, .5, 7, .3, 2., .52)

@snd('Kullervon Kapina', 'Dark Drone Chant I Just Cant Take It Fm 4bar', 'loop', keyed=True, **T4)
def _(): return sat(over(joik('Kullervo_Laulu', 2, 16 * Q), dub(sat(grv(q, ('Y.take', 10, 1., -.2, -2), ('Y.stopus', 28, 1., .2, -2), ('Y.take', 42, 1., -.2, -2), ('Y.stopw', 54, .8, .5, -4, 3), ('Y.stopw', 57, .8, -.5, -4, 3), ('Y.stopw', 60, .85, 0, -7, 3)), 2.1), Q * .75, .45, 5, .24, 1.6, .55), 16 * Q, .34, .7), 1.6)

@snd('Kaukomielen Vapaus', 'Joik Hook Youre Free a Little Bit Fm 4bar', 'loop', keyed=True, **H4)
def _(): return sat(over(joik('Kaukomieli', 4, 16 * H), out(grv(h, ('Y.owncar', 10, 1., -.2), ('Y.free', 24, 1., .2), ('Y.freew', 33, .6, -.6), ('Y.freew', 36, .6, .6), ('Y.whynot', 43, .95, 0), ('Y.free', 54, 1., 0), ('Y.bit', 61, .6, .4, 3, 2.6)), wet=.2, room=1.1), 16 * H, .36, .7), 1.4)

@snd('Pohjan Neidon Levyt', 'Bright Maiden Hook New Records New Clothes Fm 4bar', 'loop', keyed=True, **H4)
def _(): return sat(over(joik('Pohjan_Neito', 2, 16 * H), out(grv(h, ('Y.records', 14, 1., -.15), ('Y.recordsw', 25, .6, .5, 0, 2.6), ('Y.clothes', 44, 1., .15), ('Y.yn', 58, .85, 0)), wet=.2, room=1.2), 16 * H, .36, .65), 1.35)

@snd('Nuotiopiiri', 'Teenage World Mouth Groove Fm 4bar', 'loop', keyed=True, **H4)
def _():
    o = pots(4, h, False)
    for b, ch in enumerate(((53, 60, 63, 67), (51, 58, 63, 67), (49, 56, 60, 65), (51, 58, 60, 67))):
        for x in (2, 6, 9, 14): z = talkbox('Y.freew', (ch[2],), ch, .92, 1.2); z = z[max(0, N(hitp(z) - .02)):]; o.append((fit(z, 1.3 * h), (16 * b + x) * h, .32))
    y = out(grv(h, ('Y.tworld', 8, 1.), ('Y.yn', 20, .9, -.2), ('Y.next', 28, .8, .3, 0, 2), ('Y.gig', 40, 1.), ('Y.whynot', 52, .95), ('T.yeah', 58, .8, .3, 0, 2.8), ('Y.whynot', 62, .8, 0, 0, 1.9)), wet=.14, room=.5); return sat(mix((wrap(y, 16 * H), 0, .85), *o), 1.8)

@snd('Nuorten Kone', 'Bug You Mouth Techno Machine 4bar', 'loop', **T4)
def _(): y = out(grv(q, ('Y.bug', 10, 1., 0, -3), ('Y.bugw', 18, .7, .5, -3, 1.8), ('Y.bugw', 22, .7, -.5, -5, 1.8), ('Y.where', 28, .9, 0, -3), ('Y.toughw', 40, 1., 0, -4), ('Y.telling', 54, 1., 0, -3), ('Y.bugw', 60, .8, .4, -7, 1.4), ('Y.bugw', 61.5, .8, -.4, -8, 1.4), ('Y.bugw', 63, .8, 0, -9, .95)), 135, .16, .6, .1, 2.4, .5); return sat(mix((wrap(y, 16 * Q), 0, .85), *pots(4, q, True)), 2.3)

@snd('Kaikki Puhelimessa', 'Everybody on the Phone Party Line')
def _():
    K = ('Y.phone', 'A.lookfor', 'L.think', 'T.youknow', 'R.facts', 'V.heard', 'G.turns', 'S.hemust'); return verb(sat(mix((ringer(.6), 0, .3), *[(pan(tele(w(k)), .85 * np.sin(1.9 * i)), .85 + .62 * i, .75) for i, k in enumerate(K)], (tele(w('Y.toolong')), .85 + .62 * 8 + 1.1, 1.)), 1.8), 1., .1, .5)

@snd('Nuorten Nousu', 'Next Larger Free Change Build 4bar', 'to', **T4)
def _(): return build_(('Y.next', 'Y.larger', 'Y.freew', 'Y.changew', 'Y.bugw', 'Y.phonew', 'Y.stopw', 'Y.learnw'), 64, q, 12)

@snd('Taytto Nelja', 'Cut Up Teenager Fill House 1bar', 'to', **HB)
def _(): return fill(h, 8, ('Y.next', 'Y.bugw', 'Y.phonew', 'Y.freew', 'Y.carw', 'P.beat'))
@snd('Taytto Viisi', 'Cut Up Teenager Fill Techno 1bar', 'to', **T1)
def _(): return fill(q, 21, ('Y.changew', 'Y.stopw', 'Y.toughw', 'Y.splashw', 'L.isnt', 'P.beat'), True)
for nm, de, k in (('Vapaaisku', 'Free Word Impact', 'Y.freew'), ('Loiskeisku', 'Splash Word Impact', 'Y.splashw'), ('Muutosisku', 'Change Word Impact', 'Y.changew')): snd(nm, de)(lambda k=k: slam(k))

# more words to play: these continue folder 24
SETS.append('24 Sanojen Synty - Playable Words'); SET = 2
for fi, en, k in (('Vapaa', 'Free', 'Y.freew'), ('Seuraava', 'Next', 'Y.next'), ('Suurempi', 'Larger', 'Y.larger'), ('Muutos', 'Change', 'Y.changew'), ('Puhelin', 'Phone', 'Y.phonew'), ('Levyt', 'Records', 'Y.recordsw'), ('Loiske', 'Splash', 'Y.splashw'), ('Ikina', 'You Never Know', 'Y.yn'), ('Maailma', 'World', 'Y.worldw'), ('Oppia', 'Learn', 'Y.learnw')): word(lambda *a, **b: snd(*a, after=60, **b), fi, en, k)

SRC = {**talk3.SRC, 'Y': (9, 6800)}
if __name__ == '__main__': run(sys.argv[1:], REG, SETS, SRC)
