"""The Night Line: eight drops between 22:47 and 07:20, four in Helsinki and four in Berlin. One hook per stop, played by both cities.
Every stem is a circle: it is written, echoed, reverberated and ducked around its own loop point."""
import zlib
from hxb_core import *

KITS = []
CLS = dict(kick=0., bass=-3.5, rumble=-6., clap=-8.5, hats=-12.5, perc=-11.5, chords=-13.5, hook=-7.5, vox=-7.5, candy=-16.)
class Kit:
    def __init__(s, time, name, city, style, bpm, key, root, swing=0., bars=8, words_=''):
        s.time, s.name, s.city, s.style, s.bpm, s.key, s.root, s.swing, s.bars, s.words_ = time, name, city, style, bpm, key, root, swing, bars, words_
        s.n = 2 * int(round(bars * 240 / bpm * OUT)); s.b = 60 / bpm; s.q = 15 / bpm; s.steps = bars * 16; s.seed = zlib.crc32(name.encode()); LOOP.add(s.n)
    def __call__(s, fn): s.fn = fn; KITS.append(s); return fn
    def drums(s, *rows, human=.0012):
        """rows: (sound(velocity), pattern, gain, pan[, last-bars pattern]). A fresh take of every hit, so no two are the same."""
        y = np.zeros((s.n + N(4), 2))
        for r in rows:
            fn, p, g, pn = r[:4]; p = p.replace(' ', ''); p = (p * (s.steps // len(p) + 1))[:s.steps]
            if len(r) > 4: e = r[4].replace(' ', ''); p = p[:-len(e)] + e
            for i, c in enumerate(p):
                if c == '.': continue
                v = {'x': 1., 'o': .62, '-': .34}[c] * dsp.rng.uniform(.93, 1.); x = st(fn(v))
                if human == 0: m = next((j for j in range(i + 1, len(p)) if p[j] != '.'), None); L = N((m - i) * s.q) if m else len(x); x = x[:L] * ar(min(L, len(x)), .0001, .006)[:, None]      # a kick cuts off the one before it
                x = x * np.array([1 - max(0, pn), 1 + min(0, pn)]); a = N(i * s.q + (s.swing * s.q if i % 2 else 0) + abs(dsp.rng.normal(0, human)))
                y[a:a + len(x)] += x[:len(y) - a] * g * v ** 1.2
        return fold(y, s.n)
    def play(s, score, root, inst, **k): return play(score, root, s.bpm, s.n, inst, k.pop('swing', s.swing), **k)
    def duck(s, x, depth=.8, back=.5, hits=None): return duck(x, s.bpm, depth, back, hits)
    def say(s, line, **k): return words(line, s.bpm, s.n, **k)
    def t(s, beats): return beats * s.b
def seq(kit): dsp.reseed(kit.seed); return kit.fn(kit)
def handover(h, b, k, plan='hbhbhbxx'):
    """The two cities take turns: one letter a bar, h, b or x for both."""
    bar = k.n // k.bars; g = lambda c: smooth(np.repeat([1. if p in c else 0. for p in plan], bar)[:k.n] if bar * k.bars == k.n else np.interp(np.arange(k.n), np.arange(0, k.n, 1), np.array([1. if plan[min(k.bars - 1, int(i))] in c else 0. for i in np.arange(k.n) / k.n * k.bars])), 2.)[:, None]
    return h * g('hx') + b * g('bx')
def candy(k, items, at=((30, .7), (47, .5), (62, .9), (95, .6), (110, .5), (126, 1.))):
    y = np.zeros((k.n + N(8), 2))
    for i, (s, g) in enumerate(at): x = st(items[i % len(items)]()); x = norm(x) * g; x = x * np.array([1, .45] if i % 2 else [.45, 1.]); a = N(s * k.q); y[a:a + len(x)] += x[:len(y) - a]
    return fold(y, k.n)


# ------------------------------------------------------------------ small sounds of the two cities, shared by the kits
def bottle(m=84, d=.16): f = hz(m); return norm(strike([f, f * 1.86, f * 2.93, f * 4.1, f * 5.6], [.12, .09, .06, .04, .03], [1, .7, .6, .5, .3], d, .3, 2500, 15000, .5))
def can(d=.09): return norm(sat(metal(1450, d, .06, 30, 6., int(dsp.rng.integers(9)), 1.) + .5 * norm(bp(ns(d), 1800, 9000, 1)) * dec(d, .05)[:, None], 2.))
def spray(d=.1): return norm(E(hp(ns(d), 4200, 2) + .4 * bp(ns(d), 1500, 5000, 1), ar(N(d), .004, d * .3)))
def vihta(d=.2): return norm(sat(mix(*[(pan(leaves(.09, np.exp(-np.linspace(0, 6, 64)), 2600, 1200, 9000)[:, 0], p), t, g) for p, t, g in ((-.5, 0, .7), (.5, .007, .8), (0, .015, 1.))], (E(bp(ns(.1), 700, 5000, 1), dec(.1, .06)), .013, .6)), 2.4))[:N(d)]
def loyly(d=1.2): return norm(steam(d, eline(d, (0, .05), (.03, 1), (.2, .55), (1, .003)), 5200, .5))
def beep(m=81, n=3, gap=.11): return mix(*[(st(sat(sine(np.full(N(.06), hz(m))) + .4 * sine(np.full(N(.06), hz(m) * 2)), 2.) * ar(N(.06), .002, .006)), i * gap, 1.) for i in range(n)])
def joint(d=.3): return norm(mix((thud(110, .12), 0, 1.), (st(strike([310, 740, 1290, 2250], [.09, .07, .05, .03], [1, .7, .5, .4], .15, .5)), .002, .6), (thud(98, .12), .085, .8), (st(strike([290, 700, 1230], [.08, .06, .04], [1, .7, .5], .15, .5)), .087, .5)))
def zap(m=77, d=.22): t = T(d); return norm(sat(st(np.sin(2 * np.pi * np.cumsum(hz(m) * 2 ** (2.6 * np.exp(-t / .03))) / SR)) * np.exp(-t / .05)[:, None] + .4 * norm(hp(ns(d), 3000)) * np.exp(-t / .02)[:, None], 2.6))
def swell(x, d): y = verb(st(x), d * 1.4, 1., .35, 1.8); y = y[:N(d)]; y = np.concatenate([y, np.zeros((max(0, N(d) - len(y)), 2))]); return norm(rev(y) * (u_(d) ** 1.2)[:, None])
def squeal(m=88, d=.8): f = hz(m) * (1 + .004 * wander(d, 9)) * 2 ** (-.3 * u_(d) ** 3 / 12); return norm(st(sum(sine(f * r) * a for r, a in ((1, 1.), (1.502, .5), (2.01, .4), (3.03, .2))) * (.5 + .5 * np.abs(wander(d, 23)))) * (np.sin(np.pi * u_(d)) ** 1.3)[:, None] + .15 * norm(bp(ns(d), 3000, 9000, 1)) * (np.sin(np.pi * u_(d)) ** 2)[:, None])
def deepvox(name, **k): return dict(dict(scale=.86, shift=-5, flat=.75, tilt=2.), **k)
D = dict(scale=.86, shift=-5, flat=.75, tilt=2.); PA = dict(flat=.35, tilt=2.2)
def pa(x): x = bp(x, 420, 3600, 2); return norm(sat(norm(peakeq(x, 1500, 5, 1.)), 3.))
def line_eq(x): return peakeq(peakeq(hp(x, 140), 350, -3, .9), 3200, 3, .8)


# ------------------------------------------------------------------ 22:47
K = Kit('22.47', 'Kallio', 'HEL', 'Tech House', 128, 'Fm', 29, .16)
@K
def _(k):
    bass = '. . 0 - . 0 . 0 . . 0 - . 12\' . 10\' . . 0 - . 0 . 0 . . 3 - . 5\' . 3\''
    hook = '0! . . 0 . . 3 . . 0\' . -2 . . 0 . 0! . . 0 . . 5 . . 3\' . 0 . . -2 . 0! . . 0 . . 3 . . 0\' . -2 . . 0 . 0! . . 0 . . 7 . . 5\' . 3 . 0 -2 .'
    S = dict(kick=k.drums((lambda v: kick(29, .36, 'hel', 1.1, 1.3), 'x...', 1., 0), human=0))
    S['bass'] = k.duck(k.play(bass, 29, rubber), .55, .35)
    S['clap'] = cverb(k.drums((lambda v: clap(.26, 'hel'), '....x.......x...', 1., 0, '....x.......x.-o'), (lambda v: snare(.14, 58, 'hel'), '....x.......x...', .5, 0)), .5, .12)
    S['hats'] = k.drums((lambda v: hat(.05, 'hel'), '-.o.-.o.-.o.-.oo', .6, .15), (lambda v: hat(.2, 'hel', True), '..x...x...x...x.', .9, 0, '..x...x...x.x.x.'), (lambda v: shaker(.085), 'o-x-o-x-o-x-o-x-', .55, -.25))
    S['perc'] = cverb(k.drums((lambda v: conga(62, .24, 0), '......x..o....x.......x..x..o...', .9, .3), (lambda v: conga(57, .3, 0), '...o.......x.......o.......x..x.', .9, -.3), (lambda v: conga(65, .1, 1.), '.-..-.....-..-...-..-.....-..--.', .7, .15), (lambda v: bottle(89), '..........x.............x.......', .4, -.5), (lambda v: rim(81), '.x.....x.....x...x.....x....x..x', .5, .4)), .45, .16)
    ch = lambda m, d, v: juno(m, d, v)
    S['chords'] = k.duck(cverb(cecho(k.play('. . . . . . 0/3/7/10/14\' . . . . . . . . . . . . . . . 0/3/7/10/14\' . . . . . . . . .', 53, ch), k.t(.75), .5, 7, .5), 1.8, .35), .7)
    h = k.play(hook, 53, lambda m, d, v: lay(organ(m, d, v) * .8, organ(m + 7, d, v) * .35, glass(m + 12, d, v) * .3)); S['hook HEL'] = k.duck(cverb(cecho(hp(h, 130), k.t(.75), .35, 5, .18), .9, .2), .45)
    b = k.play(hook, 41, lambda m, d, v: lay(.8 * stabb(m, d, v), .5 * stabb(m + 12, d * .7, v))); S['hook BER'] = k.duck(cverb(clip(peakeq(hp(norm(b), 130), 1600, 3), 1.3), .5, .14, .5), .5)
    f = lambda y: st(sat(norm(line_eq(st(y))), 2.)); v = [(4, 'ff_ala'), (7, 'ff_pysahdy'), (36, 'ff_ala'), (39, 'ff_pysahdy'), (68, 'ff_ala'), (71, 'ff_pysahdy'), (100, 'ff_ala'), (102, 'ff_ala'), (104, 'ff_ala'), (105, 'ff_ala'), (106, 'ff_ala'), (107, 'ff_ala'), (110, 'ff_pysahdy')]
    S['vocal HEL'] = cverb(cecho(k.say([(a, n, dict(len=2.4) if 'ala' in n and a < 100 else dict(len=1.2) if 'ala' in n else {}) for a, n in v], fx=f, scale=.95, shift=-3, flat=.7), k.t(.75), .4, 4, .16), .7, .14)
    v = [(4, 'de_nicht'), (7, 'de_aufhoeren'), (36, 'de_nicht'), (39, 'de_aufhoeren'), (68, 'de_nicht'), (71, 'de_aufhoeren'), (100, 'de_nicht'), (102, 'de_nicht'), (104, 'de_nicht'), (105, 'de_nicht'), (106, 'de_nicht'), (107, 'de_nicht'), (110, 'de_aufhoeren')]
    S['vocal BER'] = cverb(cecho(k.say([(a, n, dict(len=1.8) if 'nicht' in n and a < 100 else dict(len=1.) if 'nicht' in n else {}) for a, n in v], fx=f, **D), k.t(.75), .4, 4, .16), .6, .14)
    S['candy'] = cverb(cecho(candy(k, [lambda: bottle(96, .3), lambda: swell(glass(77, .2, 1.), .6), lambda: zap(77), can, lambda: spray(.3), lambda: swell(clap(), .45)]), k.t(.75), .4, 4, .3), 1.4, .25)
    k.mid = dict(bass=(bass, 29), hook=(hook, 53), chords=('. . . . . . 0/3/7/10/14\' . . . . . . . . .', 53)); return S


# ------------------------------------------------------------------ 23:30
K = Kit('23.30', 'Merikaapeli', 'HEL', 'Melodic House', 124, 'Am', 33)
@K
def _(k):
    lead = ('7 - - . 5 - 3 - - - . . 2 - 3 - 5 - - - - - 3 - 2 - - - 0 - - - 7 - - . 8 - 7 - - - . . 5 - 3 - 3 - - - - - 5 - 7 - - - . . . . '
            '10 - - . 8 - 7 - - - . . 5 - 7 - 3 - - - - - 5 - 7 - - - 10 - - - 10 - - . 8 - 7 - - - 5 - - - 2 - 2 - - - 3 - 5 - - - 2 - -2 - - -')
    ar_ = ' '.join(' '.join([f'{r + x}' + ('!' if j % 8 in (0, 3, 6) else '') for j, x in enumerate((0, 7, 12, q, 19, q, 12, 7) * 4)]) for r, q in ((0, 15), (-4, 16), (3, 16), (-2, 16)))
    bass = ' '.join(f". . {r} . . {r}g {r} . . . {r} . . {r}g {r} {r + 12}'" for r in (0, 0, -4, -4, 3, 3, -2, -2))
    S = dict(kick=k.drums((lambda v: kick(33, .4, 'hel', 1., 1.4), 'x...', 1., 0), human=0)); S['bass'] = k.duck(k.play(bass, 33, italo, legato=1.3) + .8 * k.play(bass, 33, lambda m, d, v: st(sine(np.full(N(d), hz(m))) * ar(N(d), .004, .03))), .75, .5)
    S['clap'] = cverb(k.drums((lambda v: clap(.3, 'hel'), '....x.......x...', 1., 0), (lambda v: rim(76), '.......-..o....-', .4, .3)), 1.2, .2)
    S['hats'] = cverb(k.drums((lambda v: hat(.045, 'hel'), '-o-.-o-.-o-.-o-o', .5, .2), (lambda v: hat(.22, 'hel', True), '..x...x...x...x.', .9, 0), (lambda v: ride(.4), '................................................................x.x.x.x.x.x.x.x.x.x.x.x.x.x.x.x.', .25, .1)), .5, .08)
    S['perc'] = cverb(k.drums((lambda v: shaker(.09), '-.o--.o--.o--.oo', .6, -.3), (lambda v: conga(69, .2), '...x......x..............x..o...', .5, .4), (lambda v: tom(45, .35), '..............................x.', .6, -.2, '......................o...x.x.xx')), 1.4, .22)
    P = [(57, 60, 64, 71), (53, 57, 60, 67), (55, 60, 64, 67), (55, 59, 62, 69)]; q = k.n // 4; pd = np.concatenate([st(pad_(c, q / SR, 1. + .25 * i))[:q] for i, c in enumerate(P)]); pd = pd[:k.n] if len(pd) >= k.n else np.concatenate([pd, np.zeros((k.n - len(pd), 2))])
    for i in range(4): a = i * q; m = N(.012); w = np.ones(k.n); idx = (np.arange(-m, m) + a) % k.n; w[idx] = np.abs(np.arange(-m, m)) / m; pd = pd * w[:, None]
    arp = k.play(ar_, 57, lambda m, d, v: juno(m, .07, v)[:N(.3)] * ar(N(.3), .0005, .2)[:, None], vel=.9); op = .5 - .5 * np.cos(2 * np.pi * np.arange(k.n) / k.n); arp = np.stack([ladder(arp[:, c], 700 + 6500 * op ** 1.5, .3, 1.) for c in (0, 1)], 1)
    S['chords'] = k.duck(cverb(norm(pd) * .8 + .8 * norm(cecho(arp, k.t(.75), .5, 6, .4)), 2.6, .35, .4, 1.8), .8, .6)
    H_ = k.play(lead, 69, lambda m, d, v: add(aurora(m, d, v) * .75, glass(m, d, v) * .5), legato=1.); S['hook HEL'] = k.duck(cverb(cecho(hp(H_, 220), k.t(.75), .45, 6, .25), 2.4, .3, .3, 1.7), .4)
    B_ = k.play(lead, 57, lambda m, d, v: lay(hoover(m, d, v * .8) * .6, steel(m + 12, min(d, .3), v) * .4), legato=1.); S['hook BER'] = k.duck(cverb(cecho(hp(B_, 150), k.t(.5), .35, 4, .15), 1.1, .2, .5), .55)
    f = lambda y: st(line_eq(st(y)))
    S['vocal HEL'] = cverb(cecho(k.say([(0, 'ff_valo', dict(note=76, len=10)), (24, 'ff_yo', dict(note=72, len=6)), (32, 'ff_valo', dict(note=72, len=12)), (64, 'ff_valo', dict(note=76, len=10)), (88, 'ff_yo', dict(note=79, len=6)), (96, 'ff_valo', dict(note=74, len=14))], fx=f, breath=.35, scale=1.04), k.t(.75), .5, 7, .3), 3., .5, .3, 2.)
    S['vocal BER'] = cverb(cecho(k.say([(0, 'de_licht', dict(note=64, len=7)), (24, 'de_nacht', dict(note=60, len=6)), (32, 'de_licht', dict(note=60, len=8)), (64, 'de_licht', dict(note=64, len=7)), (88, 'de_nacht', dict(note=67, len=6)), (96, 'de_licht', dict(note=62, len=10))], fx=f, breath=.25, scale=.93), k.t(.75), .5, 7, .3), 2.4, .4, .4, 2.)
    S['candy'] = cverb(cecho(candy(k, [lambda: glass(93, .2, .8), lambda: swell(glass(81, .3, 1), 1.2), lambda: disperse(hit(1., 500, 14000), 5., .5), lambda: swell(aurora(69, .4, 1), 1.), lambda: bubbles(.6, 60, .002, .006)]), k.t(.75), .55, 7, .4), 3., .4)
    k.mid = dict(bass=(bass, 33), hook=(lead, 69), arp=(ar_, 57), chords=(' '.join('/'.join(str(x - 57) for x in c) + ' -' * 31 for c in P), 57)); return S


# ------------------------------------------------------------------ 00:58
K = Kit('00.58', 'Nachtlinie', 'BER', 'Peak Time Techno', 136, 'Gm', 31)
@K
def _(k):
    hook = '0! . . 0 . . 0 . 1! . . 0 . . -2\' . 0! . . 0 . . 0 . 3! . . 1 . . -2\' . 0! . . 0 . . 0 . 1! . . 0 . . -2\' . 0! . . 0 . . 5 . 3! . 1 . 0 . -2 .'
    bass = '. 0g 0 0g . 0g 0 0g . 0g 0 0g . 0g 0 1g'
    kd = k.drums((lambda v: kick(31, .4, 'ber', 1.1, 1.2), 'x...', 1., 0), human=0); S = dict(kick=kd); S['rumble'] = rumble(kd, 31, k.bpm, k.n, 3.2); S['bass'] = k.duck(monolow(np.stack([circ(lambda z: ladder(z, 900 + 500 * np.sin(2 * np.pi * np.arange(len(z)) / k.n * 2), .3, 3.), x) for x in k.play(bass, 31, roller, legato=.8).T], 1)), .5, .3)
    S['clap'] = cverb(k.drums((lambda v: clap(.32, 'ber'), '....x.......x...', 1., 0, '....x.......x..x')), .9, .22, .6)
    S['hats'] = k.drums((lambda v: hat(.045, 'ber'), 'o-o-o-o-o-o-o-o-', .45, .1), (lambda v: hat(.2, 'ber', True), '..x...x...x...x.', 1., 0), (lambda v: ride(.45, 2), '................................................................o.x.o.x.o.x.o.x.o.x.o.x.o.x.o.x.', .35, -.1))
    S['perc'] = cverb(k.drums((lambda v: joint(), '........................x.......', .8, 0), (lambda v: tom(43, .22), '...o..x....o..x....o..x....o.xx.', .6, .25), (lambda v: rim(88), '.-..x..-..x..-.o.-..x..-..x..--.', .5, -.4), (lambda v: can(), '...........x..............x.....', .35, .5)), .8, .2, .6)
    S['chords'] = k.duck(cverb(norm(circ(lambda z: np.stack([ladder(z[:, c], 500 + 1500 * (.5 - .5 * np.cos(2 * np.pi * np.arange(len(z)) / k.n)), .5, 2.) for c in (0, 1)], 1), k.play('0/7/12 ' + '- ' * 31 + '1/7/13 ' + '- ' * 31, 43, lambda m, d, v: supersaw(np.full(N(d), hz(m)), 7, .22) * ar(N(d), .05, .2)[:, None], legato=1.))), 3., .5, .6, 2.), .85, .7)
    b = k.play(hook, 55, lambda m, d, v: lay(inverter(m, d, v) * .8, inverter(m - 12, d, v) * .5)); S['hook BER'] = k.duck(cverb(cecho(clip(norm(hp(b, 120)), 1.5), k.t(.75), .3, 4, .12), .8, .16, .6), .55)
    h = k.play(hook, 79, lambda m, d, v: add(glass(m, d, v), aurora(m - 12, d, v * .8) * .5)); S['hook HEL'] = k.duck(cverb(cecho(hp(h, 260), k.t(.75), .5, 7, .3), 2.2, .35, .3, 1.8), .45)
    v = [(0, 'de_naechste'), (24, 'de_tanzflaeche'), (64, 'de_naechste'), (88, 'de_tanzflaeche'), (100, 'de_tueren')]; S['vocal BER'] = cverb(cecho(k.say(v, fx=lambda y: st(pa(y)), **PA), k.t(.75), .4, 5, .2), 1.6, .35, .5, 1.8)
    v = [(0, 'ff_seuraava'), (24, 'ff_tanssilattia'), (64, 'ff_seuraava'), (88, 'ff_tanssilattia'), (100, 'ff_ovet')]; S['vocal HEL'] = cverb(cecho(k.say(v, fx=lambda y: st(pa(y)), **PA), k.t(.75), .4, 5, .2), 1.6, .35, .4, 1.8)
    S['candy'] = cverb(cecho(candy(k, [lambda: beep(79, 3, k.q), lambda: zap(74), lambda: squeal(91, .7), lambda: swell(clap(.3, 'ber'), .5), joint, lambda: beep(86, 4, k.q / 2)]), k.t(.75), .4, 4, .25), 1.8, .3, .5)
    k.mid = dict(bass=(bass, 31), hook=(hook, 55)); return S


# ------------------------------------------------------------------ 02:15
K = Kit('02.15', 'Wedding', 'BER', 'Hard Groove', 142, 'Em', 28, .1)
@K
def _(k):
    a, b_, c = '0/3/7', '3/7/10', '-2/2/5'; hook = f". . {a}! . . {a} . . {b_}! . . . {a}' . . . . . {a}! . . {a} . . {c}! . . . {c}' . {a}' . . . {a}! . . {a} . . {b_}! . . . {a}' . . . . . {a}! . . {b_} . . 5/8/12! . . {b_} . {a}' . ."
    bass = '. 0g 0 0g . 0 . 0g . 0g 0 . . 3 . -2 . 0g 0 0g . 0 . 0g . 0g 0 . . 5\' 3 .'
    S = dict(kick=k.drums((lambda v: kick(28, .34, 'ber', 1.2, 1.5), 'x...', 1., 0, 'x...x...x...x.x.'), human=0)); S['bass'] = k.duck(k.play(bass, 28, donk, legato=.85), .55, .35)
    S['clap'] = cverb(k.drums((lambda v: clap(.24, 'ber'), '....x.......x...', 1., 0), (lambda v: snare(.16, 55), '...............-....x.......x.o.', .6, 0)), .4, .14)
    S['hats'] = k.drums((lambda v: hat(.04, 'ber', False, 1.05), 'o.-.o.-.o.-.o.--', .5, .2), (lambda v: hat(.15, 'ber', True), '..x...x...x...x.', 1., 0), (lambda v: shaker(.075, 1.1), 'x-oox-oox-oox-oo', .6, -.2))
    S['perc'] = cverb(k.drums((lambda v: conga(64, .2), 'x..x..x...x.x...x..x..x...x.xx..', .9, .3), (lambda v: conga(59, .26), '..x....x.x.....x..x....x.x..o..x', .9, -.3), (lambda v: conga(71, .09, 1.), '.-..o-..-..-.-o..-..o-..-..-.-.-', .7, .1), (lambda v: bottle(88, .2), '....o.....x.........o.....x...x.', .45, .55), (lambda v: strike([hz(83), hz(83) * 1.51, hz(83) * 2.6], [.12, .1, .05], [1, .8, .4], .15, .4), 'x.x..x.x.x..x.x.x.x..x.x.xx..x.x', .32, -.55), (lambda v: tom(40, .3), '..........................x..x..', .8, 0)), .35, .14)
    S['chords'] = k.duck(cverb(k.play('0/7 ' + '- ' * 15 + '. ' * 16 + '-2/5 ' + '- ' * 15 + '. ' * 16, 52, lambda m, d, v: organ(m, d, v), legato=1.), 2., .4), .85, .6)
    B_ = k.play(hook, 52, lambda m, d, v: stabb(m, min(d, .16), v)); S['hook BER'] = k.duck(cverb(clip(norm(hp(B_, 170)), 1.4), .45, .2, .5), .35)
    H_ = k.play(hook, 64, lambda m, d, v: add(juno(m, min(d, .14), v)[:N(.45)] * ar(N(.45), .0005, .2)[:, None], glass(m, .1, v)[:N(.5)] * .35)); S['hook HEL'] = k.duck(cverb(cecho(hp(H_, 200), k.t(.75), .4, 5, .2), 1.2, .25), .35)
    f = lambda y: st(sat(norm(line_eq(st(y))), 2.6)); R = [(6, 0), (14, 0), (38, 0), (46, 0), (70, 0), (78, 0), (102, 0), (104, 0), (106, 0), (110, 1)]
    S['vocal BER'] = cverb(k.say([(s, 'de_tiefer', dict(len=2.6 if not q else 5)) for s, q in R], fx=f, **dict(D, shift=-7)), .4, .15); S['vocal HEL'] = cverb(k.say([(s, 'fm_syvemmalle' if q else 'ff_syvemmalle', dict(len=4.6)) for s, q in R if s not in (104, 106)], fx=f, scale=.92, shift=-3, flat=.7), .5, .15)
    S['candy'] = cverb(cecho(candy(k, [lambda: zap(76), lambda: swell(conga(64, .2, 1.), .4), lambda: spray(.25), lambda: bottle(95, .3), lambda: beep(88, 4, k.q / 2), lambda: swell(snare(), .4)]), k.t(.5), .4, 4, .25), 1., .2)
    k.mid = dict(bass=(bass, 28), hook=(hook, 52)); return S


# ------------------------------------------------------------------ 03:33
K = Kit('03.33', 'Betoni', 'BER', 'Hypnotic Techno', 138, 'Fm', 29)
@K
def _(k):
    hook = '0! . . 7 . . 1 . . 0 . . 8! . . . 0! . . 7 . . 1 . . 0 . . 10! . 8 .'
    bass = '. . 0 . . 0g 0 . . 0 . 0g . . 0 1g'
    kd = k.drums((lambda v: kick(29, .46, 'deep', 1.2, 2.), 'x...', 1., 0), human=0); S = dict(kick=kd); S['rumble'] = rumble(kd, 29, k.bpm, k.n, 2.6, 105, 1.6); S['bass'] = k.duck(k.play(bass, 29, roller, legato=.7), .5, .35)
    S['clap'] = cverb(k.drums((lambda v: sat(st(stone(900, 1., d=.12)) * .5 + clap(.2, 'ber')[:N(.12)] * ar(N(.12), .0002, .03)[:, None], 2.), '............x...............x..-', .9, 0)), 2.2, .35, .6, 2.)
    S['hats'] = k.drums((lambda v: hat(.035, 'ber', False, .92), '-o-o-o-o-o-o-o-o', .5, 0), (lambda v: hat(.16, 'ber', True, .9), '..o...x...o...x.', .8, .05), (lambda v: ride(.4, -3, 5), '..-...-...-...-.', .5, -.15))
    S['perc'] = cverb(cecho(k.drums((lambda v: st(stone(1500, .9, d=.09)), 'x....o....x....o....x....o....x....o....x....o....x....o....x....o....x....', .5, .4), (lambda v: tom(41, .3), '...x.........x.....x.........x..', .6, -.2), (lambda v: st(timber(380, 14, ms=.8)), '.......o..............o.........', .5, -.5), (lambda v: metal(520, .3, .2, 20, 7., 4), '..............................o.', .3, .3)), k.t(.75), .4, 5, .22), 1.8, .28, .6, 2.)
    S['chords'] = k.duck(cverb(norm(wrap(lambda d: sing(bp(ns(d), 150, 2500, 1), (41, 48, 53, 56, 65), .985), k.n)), 3., .3, .6, 2.), .9, .75)
    B_ = k.play(hook, 41, lambda m, d, v: lay(steel(m, .12, v), .4 * steel(m + 12, .06, v))); lf = 1500 + 1300 * np.sin(2 * np.pi * np.arange(k.n) / k.n * 1 - 1.5); B_ = np.stack([ladder(B_[:, c], lf * 1.6, .4, 2.) for c in (0, 1)], 1); S['hook BER'] = k.duck(cverb(cecho(clip(norm(hp(B_, 110)), 1.4), k.t(.75), .45, 6, .2), 1.4, .22, .6), .45)
    H_ = k.play(hook, 65, lambda m, d, v: add(glass(m, .1, v * .9), st(drip(hz(m + 12), .09)) * .4)); S['hook HEL'] = k.duck(cverb(cecho(hp(H_, 220), k.t(.75), .55, 8, .35), 2.8, .4, .35, 2.), .45)
    w = dict(whisper=True, tilt=1.); S['vocal BER'] = cverb(cecho(k.say([(0, 'de_keinelichter', dict(g=1.)), (0, 'de_keinelichter', dict(whisper=False, shift=-9, scale=.8, flat=.8, g=.6)), (64, 'de_keinelichter', dict(g=.9)), (64, 'de_keinelichter', dict(whisper=False, shift=-9, scale=.8, flat=.8, g=.7))], fx=lambda y: st(line_eq(st(y))), **w), k.t(1.5), .35, 4, .2), 2., .3, .6, 2.)
    S['vocal HEL'] = cverb(cecho(k.say([(0, 'fm_eikelloja', dict(whisper=True)), (0, 'fm_eikelloja', dict(shift=-4, scale=.88, flat=.8, g=.7)), (64, 'fm_eikelloja', dict(whisper=True)), (64, 'fm_eikelloja', dict(shift=-4, scale=.88, flat=.8, g=.8))], fx=lambda y: st(line_eq(st(y))), tilt=1.), k.t(1.5), .35, 4, .2), 2., .3, .6, 2.)
    S['candy'] = cverb(cecho(candy(k, [lambda: metal(700, .8, .6, 26, 8., 2), lambda: swell(stone(500, 1.5), .9), lambda: squeal(84, 1.), lambda: disperse(hit(1.5, 200, 9000), 6., .5)]), k.t(.75), .5, 6, .3), 3.4, .45, .6, 2.4)
    k.mid = dict(bass=(bass, 29), hook=(hook, 53)); return S


# ------------------------------------------------------------------ 04:44
K = Kit('04.44', 'Rauch', 'BER', 'Acid Rave', 145, 'Am', 33)
@K
def _(k):
    ac = '0! . 0 12~ . 0 3! . 0 0 . 10~ 12! . 7 3 0! . 0 12~ . 0 3! . 5~ 3 . 0 -2! . 0 .'
    hook = '0 - - . 0\' . 3 - - . 2\' . -2 - . . 0 - - . 0\' . 5 - - . 3\' . 7 - . . 0 - - . 0\' . 3 - - . 2\' . -2 - . . 8 - - . 7\' . 5 - - . 3\' . 2 - -2 -'
    bass = '. . 0 . . . 0 . . . 0 . . . 0 .'
    S = dict(kick=k.drums((lambda v: kick(33, .32, 'hard', 1., .9), 'x...', 1., 0, 'x...x...x.x.x.xx'), human=0)); S['bass'] = k.duck(k.play(bass, 33, lambda m, d, v: st(sat(rubber(m, d, v), 3.)), legato=1.6), .6, .4)
    bk = lambda v: snare(.18, 57, 'ber'); S['clap'] = cverb(k.drums((lambda v: clap(.26, 'ber'), '....x.......x...', 1., 0), (bk, '....x..-.-..x..-....x..-.-..x.oo', .7, 0)), .5, .15)
    S['hats'] = k.drums((lambda v: hat(.04, 'ber'), 'x-o-x-o-x-o-x-oo', .5, .15), (lambda v: hat(.14, 'ber', True), '..x...x...x...x.', 1., 0), (lambda v: ride(.4, 4), 'x.o.x.o.x.o.x.o.', .3, -.15))
    S['perc'] = cverb(k.drums((lambda v: tom(45, .2), '..x..x....x..x....x..x..x.x..x.x', .6, .3), (lambda v: tom(52, .16), '.......x.......x.......x...x....', .6, -.3), (lambda v: strike([hz(81), hz(81) * 1.48], [.2, .16], [1, .8], .22, .4), '..x.x...x.x...x...x.x...x.x..x..', .35, .5)), .5, .16)
    op = (np.arange(k.n) / k.n) ** 1.4; op = np.where(op > .97, (1 - op) / .03 * .97, op); A = acid(ac, 45, k.bpm, k.n, 230, 3200, .97, 5.5, op); S['acid'] = k.duck(cverb(cecho(hp(st(A), 110), k.t(.75), .4, 5, .2), .7, .16, .5), .4)
    S['chords'] = k.duck(cverb(k.play('0/3/7 ' + '- ' * 31 + '-4/3/8 ' + '- ' * 15 + '-2/2/5 ' + '- ' * 15, 57, lambda m, d, v: supersaw(np.full(N(d), hz(m)), 7, .2) * ar(N(d), .02, .05)[:, None], legato=1.), 1.6, .3), .9, .65)
    B_ = k.play(hook, 57, hoover, legato=1.); S['hook BER'] = k.duck(cverb(clip(norm(hp(B_, 150)), 1.4), .8, .2, .5), .45)
    H_ = k.play(hook, 69, lambda m, d, v: add(aurora(m, d, v), aurora(m + 12, d, v) * .35), legato=1.); S['hook HEL'] = k.duck(cverb(cecho(hp(H_, 220), k.t(.75), .4, 5, .2), 1.8, .28), .45)
    f = lambda y: st(clip(norm(sat(norm(line_eq(st(y))), 4.)), 1.5)); S['vocal BER'] = cverb(k.say([(14, 'de_lauter', dict(len=4)), (46, 'de_lauter', dict(len=4)), (78, 'de_lauter', dict(len=4)), (108, 'de_lauter', dict(len=2)), (110, 'de_lauter', dict(len=2)), (112, 'de_strom', dict(len=6)), (120, 'de_strom', dict(len=6))], fx=f, scale=.95, shift=1, flat=.5, tilt=3.), .9, .24, .5)
    S['vocal HEL'] = cverb(k.say([(14, 'fm_kovempaa', dict(len=5)), (46, 'fm_kovempaa', dict(len=5)), (78, 'fm_kovempaa', dict(len=5)), (106, 'fm_kovempaa', dict(len=4)), (112, 'fm_sahko', dict(len=5)), (120, 'fm_sahko', dict(len=5))], fx=f, scale=1., shift=5, flat=.5, tilt=3.), .9, .24, .5)
    S['candy'] = cverb(cecho(candy(k, [lambda: zap(81, .3), lambda: swell(hoover(57, .3, 1.), .4), lambda: beep(93, 6, k.q / 2), lambda: spray(.4), lambda: swell(clap(.3, 'ber'), .4)]), k.t(.5), .4, 4, .25), 1.2, .22)
    k.mid = dict(bass=(bass, 33), acid=(ac, 45), hook=(hook, 57), chords=('0/3/7 ' + '- ' * 31 + '-4/3/8 ' + '- ' * 15 + '-2/2/5 ' + '- ' * 15, 57)); return S


# ------------------------------------------------------------------ 06:10
K = Kit('06.10', 'Loyly', 'HEL', 'Dub Techno', 126, 'Em', 28, .06)
@K
def _(k):
    c = '0/3/7/10/14'; d_ = '-2/2/5/9/12'; hook = f". . . {c}! . . . . . . {c}' . . . . . . . . {c}! . . . . . . {c}' . . {c}' . . . . . {c}! . . . . . . {c}' . . . . . . . . {d_}! . . . . . . {d_}' . . . . {c}'"
    bass = '0 - - . . . . 0g . . 3 - . . . . 0 - - . . . . 0g . -2 - - . . . .'
    kd = k.drums((lambda v: kick(28, .46, 'deep', .9, 1.3), 'x...', 1., 0), human=0); S = dict(kick=kd); S['bass'] = k.duck(subline(bass, 28, k.bpm, k.n, .35) + .3 * k.play(bass, 40, lambda m, d, v: st(ladder(saw(np.full(N(d), hz(m))), 420, .2, 1.)) * ar(N(d), .008, .05)[:, None]), .6, .5)
    S['clap'] = cverb(cecho(k.drums((lambda v: vihta(.2), '....x.......x...', 1., 0)), k.t(.75), .35, 4, .15), 1.4, .28)
    S['hats'] = cverb(k.drums((lambda v: hat(.04, 'hel', False, .95), '..o...o...o...o-', .6, .1), (lambda v: hat(.16, 'hel', True, .9), '..x...x...x...x.', .7, 0), (lambda v: shaker(.09, .9), '-o-o-o-o-o-o-o-o', .5, -.2)), .8, .12)
    S['perc'] = cverb(cecho(k.drums((lambda v: st(timber(hz(64), 22, ms=1.2)), '...x...............x......o.....', .7, .3), (lambda v: st(timber(hz(59), 24, ms=1.4)), '.........o..............x.......', .7, -.35), (lambda v: st(drip(hz(88), .07)), '......o....................o....', .4, .5)), k.t(.75), .55, 8, .4), 2., .3)
    bed_ = wrap(lambda d: steam(d, np.ones(N(d)), 4200, .5) * .3 + norm(st(crackle(d, 30, 1500, 11000)))[:N(d)] * .5, k.n)
    S['chords'] = k.duck(cverb(wrap(lambda d: pad_((52, 55, 59, 62), d, .7, .5), k.n, .8), 3.6, .5, .5, 2.2), .7, .7)
    def chord_(inst, r, lo, hi): y = k.play(hook, r, inst); lf = lo + hi * (.5 - .5 * np.cos(2 * np.pi * np.arange(k.n) / k.n + .6)); y = np.stack([ladder(y[:, c], lf, .35, 1.) for c in (0, 1)], 1); return cverb(cecho(cecho(hp(norm(y), 160), k.t(.75), .62, 10, .5, 400, 3000), k.t(1.), .4, 4, .15), 3.4, .45, .5, 2.2)
    S['hook HEL'] = k.duck(chord_(lambda m, d, v: juno(m, .16, v), 52, 900, 3600), .5); S['hook BER'] = k.duck(sat(norm(chord_(lambda m, d, v: stabb(m, .12, v), 52, 500, 2300)), 2.2), .6)
    f = lambda y: st(line_eq(st(y))); S['vocal HEL'] = cverb(cecho(k.say([(8, 'ff_kylma', dict(len=5)), (40, 'ff_kuuma', dict(len=6)), (72, 'ff_kylma', dict(len=5)), (104, 'ff_kuuma', dict(len=7))], fx=f, breath=.5, shift=-2, flat=.6), k.t(.75), .6, 9, .45), 3., .5, .4, 2.2)
    S['vocal BER'] = cverb(cecho(k.say([(8, 'de_kalt', dict(len=4)), (40, 'de_heiss', dict(len=5)), (72, 'de_kalt', dict(len=4)), (104, 'de_heiss', dict(len=6))], fx=f, breath=.4, shift=-5, scale=.9, flat=.7), k.t(.75), .6, 9, .45), 3., .5, .5, 2.2)
    S['candy'] = bed_ / rms(bed_) * .05 + cverb(cecho(candy(k, [loyly, lambda: st(timber(hz(76), 30, ms=1.)), lambda: swell(juno(64, .3, 1.), 1.2), lambda: bubbles(.5, 70, .002, .007)]), k.t(.75), .6, 8, .4), 3., .4)
    k.mid = dict(bass=(bass, 28), hook=(hook, 52)); return S


# ------------------------------------------------------------------ 07:20
K = Kit('07.20', 'Morgen', 'HEL', 'Progressive Sunrise', 130, 'Gm', 31)
@K
def _(k):
    lead = ('0 - - 0 - - 7 - - - 5 - 3 - 2 - 3 - - 2 - - 0 - - - - - -2 - 0 - 3 - - 3 - - 7 - - - 8 - 7 - 5 - 7 - - 5 - - 3 - - - - - 2 - 3 - '
            '7 - - 7 - - 10 - - - 8 - 7 - 5 - 3 - - 5 - - 7 - - - - - 5 - 7 - 5 - - 5 - - 10 - - - 8 - 7 - 5 - 5 - - 3 - - 2 - - - - - 2 - -2 -')
    bass = ' '.join(f"{r}g . {r + 12} {r}g " * 4 for r in (0, 0, -4, -4, 3, 3, -2, -2)); P = [(55, 58, 62, 69), (51, 55, 58, 65), (53, 58, 62, 65), (53, 57, 60, 67)]
    ch = ' '.join(('/'.join(str(x - 55) for x in c) + "' . . ") * 10 + '. .' for c in P)
    S = dict(kick=k.drums((lambda v: kick(31, .36, 'hel', 1.1, 1.8), 'x...', 1., 0), human=0)); S['bass'] = k.duck(k.play(bass, 31, italo, legato=.9), .7, .4)
    S['clap'] = cverb(k.drums((lambda v: clap(.32, 'hel'), '....x.......x...', 1., 0, '....x.......x.oo'), (lambda v: snare(.18, 55, 'hel'), '....x.......x...', .5, 0)), 1., .2)
    S['hats'] = k.drums((lambda v: hat(.045, 'hel'), 'o-o-o-o-o-o-o-o-', .45, .15), (lambda v: hat(.2, 'hel', True), '..x...x...x...x.', 1., 0), (lambda v: ride(.45, 1), 'o...o...o...o...', .35, -.1))
    S['perc'] = cverb(k.drums((lambda v: shaker(.085), '-oxo-oxo-oxo-oxo', .5, -.25), (lambda v: conga(67, .2), '...x..x....x..x....x..x....x.xx.', .5, .35), (lambda v: tom(43, .3), '..............................x.', .6, 0, '..........................x.x.xx')), .8, .18)
    S['chords'] = k.duck(cverb(cecho(k.play(ch, 55, lambda m, d, v: aurora(m, min(d, .1), v)[:N(.4)] * ar(N(.4), .001, .2)[:, None]), k.t(.75), .4, 4, .2), 2.2, .3), .7, .5)
    H_ = k.play(lead, 67, lambda m, d, v: lay(aurora(m, d, v), .45 * aurora(m + 12, d, v), .3 * aurora(m - 12, d, v)), legato=1.); S['hook HEL'] = k.duck(cverb(cecho(hp(H_, 200), k.t(.75), .42, 6, .22), 2.6, .3, .3, 1.8), .5)
    B_ = k.play(lead, 55, lambda m, d, v: add(hoover(m, d, v) * .8, st(inverter(m + 12, d, v)) * .5), legato=.95); S['hook BER'] = k.duck(cverb(clip(norm(hp(B_, 140)), 1.4), 1., .2, .5), .5)
    f = lambda y: st(line_eq(st(y))); q = dict(breath=.3, scale=1.02)
    S['vocal HEL'] = cverb(cecho(k.say([(0, 'ff_valo', dict(note=74, len=12)), (32, 'ff_valo', dict(note=70, len=12)), (64, 'ff_valo', dict(note=77, len=12)), (96, 'ff_valo', dict(note=72, len=8)), (108, 'ff_kaksi', dict(note=74, len=4)), (114, 'ff_helsinki', dict(note=70, len=8))], fx=f, **q), k.t(.75), .45, 6, .25), 2.6, .4, .3, 2.)
    S['vocal BER'] = cverb(cecho(k.say([(0, 'de_noch', dict(note=62, len=3)), (4, 'de_eine', dict(note=62, len=4)), (8, 'de_nacht', dict(note=58, len=7)), (32, 'de_noch', dict(note=58, len=3)), (36, 'de_eine', dict(note=58, len=4)), (40, 'de_nacht', dict(note=55, len=7)), (64, 'de_noch', dict(note=65, len=3)), (68, 'de_eine', dict(note=65, len=4)), (72, 'de_nacht', dict(note=62, len=7)), (96, 'de_noch', dict(note=60, len=3)), (100, 'de_eine', dict(note=60, len=4)), (104, 'de_nacht', dict(note=57, len=7)), (114, 'de_berlin', dict(note=58, len=8))], fx=f, breath=.2, scale=.92), k.t(.75), .4, 5, .2), 2., .32, .4, 1.8)
    S['candy'] = cverb(cecho(candy(k, [lambda: glass(91, .3, .9), lambda: swell(aurora(67, .4, 1.), 1.), lambda: swell(cymbal(.8), 1.2), lambda: beep(86, 3, k.q)]), k.t(.75), .5, 6, .35), 2.6, .35)
    k.mid = dict(bass=(bass, 31), hook=(lead, 67), chords=(ch, 55)); return S


# ------------------------------------------------------------------ the desk
MIXES = dict(HEL=('hook HEL', 'vocal HEL'), BER=('hook BER', 'vocal BER'), X=('hook X', 'vocal X'))
def cls(n): return {'hook': 'hook', 'vocal': 'vox', 'acid': 'hook'}.get(n.split(' ')[0], n)
def desk(k, S):
    """Balance the stems by measured loudness against the kick, then print three masters: Helsinki, Berlin, and the collision."""
    S['hook X'] = handover(S['hook HEL'] / 10 ** (lloud(S['hook HEL']) / 20), S['hook BER'] / 10 ** (lloud(S['hook BER']) / 20), k); S['vocal X'] = handover(S['vocal HEL'] / 10 ** (lloud(S['vocal HEL']) / 20), S['vocal BER'] / 10 ** (lloud(S['vocal BER']) / 20), k, 'hhbbhhbb')
    o = {}
    for n, x in S.items():
        x = st(x) if n in ('kick', 'bass', 'rumble') else hp_c(x, 95 if cls(n) != 'hats' else 300)
        if n in ('kick', 'rumble'): x = st(x.mean(1))
        x = narrow(x, .75 if n == 'chords' else .55); x = tame(x, 10 if n in ('kick', 'bass', 'rumble') else 13.5) if n != 'candy' else tame(x, 17); o[n] = level(monolow(x - x.mean(0), 120), CLS[cls(n)] + k.trim.get(n, 0))
    return o
def hp_c(x, f): return circ(lambda z: hp(z, f, 2), x, .5)
def master_(k, o, which):
    h, v = MIXES[which]; y = sum(x for n, x in o.items() if not n.startswith(('hook', 'vocal'))); y = y + o[h] + o[v]
    if which == 'BER': y = y - .5 * o['chords']; y = norm(y); y = .8 * y + .2 * hp_c(sat(y, 5.), 180)
    y = gluebus(norm(y)); y = balance(y, .55, 4.); return limit(norm(y), k.lufs)
for k in KITS: k.trim = {}; k.lufs = -8.5
