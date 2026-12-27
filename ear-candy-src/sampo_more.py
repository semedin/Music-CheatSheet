"""SAMPO, everything around the kits. The mill ground flour, salt and gold: flour is the drums, salt is the ear candy, gold is what you hum afterwards."""
from sampo_kits import *
SH = []      # (folder, name, kind, key, bpm, beats, function, loudness, push). kind: shot | loop | to (ends on the downbeat) | from (starts on it)
def reg(folder, name, fn, kind='shot', key='', bpm=0, beats=0, lufs=-8., push=7., mid=None): SH.append((folder, name, kind, key, bpm, beats, fn, lufs, push, mid))
def S_(*a, **k):
    def d(fn): reg(a[0], a[1], fn, *a[2:], **k); return fn
    return d
KEYS = dict(E=28, F=29, G=31, A=33); MIN = (0, 2, 3, 5, 7, 8, 10)
def L_(beats, bpm): return 2 * int(round(beats * 60 / bpm * OUT))
def fit(x, n): x = st(x)[:n]; return np.concatenate([x, np.zeros((n - len(x), 2))])
def place(n, *ev):
    y = np.zeros((n, 2))
    for t, x, g in ev:
        a = N(t); x = st(x); b = max(0, -a); a = max(0, a)
        if a < n: x = x[b:b + n - a]; y[a:a + len(x)] += x * g
    return y
def climb(n): return np.arange(n) / n
def loopy(n): LOOP.add(n); return n
J, B_, V, G, O_, S__, M = '2 Jauho - Live Grooves', '3 Rauta - Basslines', '4 Vinyylit - The Crate', '5 Kulta - Stabs And Chords', '6 Takomo - One-Shots', '7 Suola - Ear Candy', '8 Myrsky - FX And Fills'


# ================================================================== live grooves
USED = set()
def pickg(style, lo=0, hi=1, n=1):
    """The best windows of a style that nobody has used yet."""
    o = []
    for i, g in enumerate(GR):
        if len(o) == n: break
        if g['id'] in USED or not any(q in g['style'] for q in style) or not lo <= g['off'] <= hi: continue
        USED.add(g['id']); o.append(g['id'])
    return o
def kit_house(): return dict(hats_(g=.7), k=(R(64, -3, .2), .5, 0), s=(R(37, 2, .5), .6, .2), t1=(R(63), .6, .3), t2=(R(64), .7, -.3), t3=(R(64, -4), .7, 0))
def kit_latin(): return latin(0)
def kit_tabla(): return dict(t1=(TB('tabla_na', 0), .8, .3), t2=(TB('tabla_te1', 0), .8, -.3), t3=(TB('tabla_ghe3', 0), 1., 0), s=(TB('tabla_ke1', 0), .7, .3), k=(TB('tabla_ghe8', 0), .9, 0), d=(TB('tabla_te2', 3), .55, -.4), h=(TB('tabla_ke3', 4), .5, .4), p=(TB('tabla_ke2', 2), .5, 0), r=(TB('tabla_na_s', 3), .5, -.2), b=(TB('tabla_na_o', 0), .5, .2), o=(TB('tabla_te_ne', 0), .5, .1))
def kit_techno(): return dict(hats_(TH, TO, .75), k=(R(45, -3, .3, 2.6), .7, 0), s=(R(37, -2, .5, 3.), .7, -.2), t1=(R(77, -4, .4, 2.4), .6, .4), t2=(R(76, -7, .4, 2.4), .6, -.4), t3=(R(41, 0, .3, 2.6), .8, 0))
def kit_iron(): m = lambda f, d=.12: (lambda v: norm(sat(metal(f * (1 + rn(-.01, .01)), d, d * .7, 30, 5., 2, 1.) * v, 2.6))); return dict(h=(m(5200, .05), .5, .3), p=(m(6400, .04), .35, -.3), o=(m(4100, .2), .5, 0), d=(m(3300, .1), .5, .2), b=(m(1900, .16), .5, -.2), s=(m(900, .14), .8, .1), r=(m(1300, .08), .6, -.4), k=(R(41, -5, .3, 3.), .8, 0), t1=(m(760, .2), .7, .4), t2=(m(600, .22), .7, -.4), t3=(R(43, -5, .3, 3.), .8, 0))
def kit_break(): return dict(k=(R(36, 0, .5, 2.4), 1., 0), s=(lambda v: norm(lay(real(38, v, 1, .5, 2.4), real(40, v, 0, .4, 2.) * .5)), 1., 0), h=(R(42, 0, .4, 1.8, .08, 2000), .6, .2), o=(R(46, 0, .2, 1.8, .3, 1500), .6, .2), p=(R(44, 0, .3, 1.8, .08, 2000), .4, .2), d=(R(51, 0, .2, 1.6, .5, 1500), .5, -.3), b=(R(53, 0, .2, 1.6, .5, 1000), .5, -.3), r=(R(37, 0, .4), .7, 0), t1=(R(48, 0, .3, 2.), .9, .3), t2=(R(47, 0, .3, 2.), .9, 0), t3=(R(43, 0, .3, 2.), .9, -.3), c=(R(49, 0, .1, 1.6, 1.2, 600), .5, .3))
def mk_groove(sel, kit, bpm, tight_, swing, wet, crush_=0):
    def f():
        n = loopy(L_(8, bpm)); y = tops(sel, bpm, n, kit(), tight_, swing); y = norm(tame(y, 13)); y = sat(y, 1.5 + crush_)
        if wet: y = cverb(y, .6, wet, .4, .9)
        e = env(np.abs(np.concatenate([y[-N(.5):], y])).max(1), .004, .09)[N(.5):]; y = y / np.maximum(e / (.35 * e.max()), 1)[:, None] ** .45; return circ(lambda z: hp(z, 45 if kit is kit_break else 95, 2), y, .3)
    return f
NAMES = iter('Kaura Ohra Ruis Vehna Hirssi Tattari Lese Akana Tahka Lyhde Riihi Aitta Myllynkivi Siivet Ratas Hihna Seula Sakki Sorvi Pajavasara Alasin Palje Hiili Kuona Karkaisu Teras Malmi Valimo Harkko Takki Niitti Nasta'.split())
for style, kit, desc, bpms, t_, sw, wet, cr in ((('soul', 'hiphop'), kit_house, 'Ghosted Hats', (124, 126, 128), .6, .1, .05, 0), (('latin', 'afrocuban'), kit_latin, 'Conga And Shaker', (126, 128, 128, 129), .55, .06, .08, 0), (('afrobeat', 'highlife'), kit_latin, 'Afro Percussion', (124, 127), .55, .04, .1, 0), (('dance', 'funk'), kit_house, 'Rolling Tops', (127, 128, 130), .55, .06, .05, 0), (('latin', 'funk', 'jazz'), kit_tabla, 'Tabla', (125, 128, 134), .45, .04, .1, 0),
        (('funk', 'soul', 'neworleans', 'hiphop'), kit_break, 'Dusty Break', (126, 128, 130, 138), .7, 0., .06, 1.2), (('rock', 'funk'), kit_techno, 'Techno Tops', (132, 134, 136, 138, 140), .4, 0., .06, .8), (('latin', 'afrocuban', 'afrobeat'), kit_techno, 'Hard Groove Tops', (138, 140, 142), .45, .03, .06, 1.), (('rock', 'jazz', 'punk'), kit_iron, 'Struck Metal', (130, 136, 145, 150), .4, 0., .12, .5)):
    for bpm, g in zip(bpms, pickg(style, .22, .62, len(bpms))): nm = next(NAMES); reg(J, f'{nm} - {desc}', mk_groove(g, kit, bpm, t_, sw, wet, cr), 'loop', '', bpm, 8, -8., 7., ('drums', g, t_))


# ================================================================== basslines
def bl(name, desc, key, bpm, score, inst, side=0., legato=.9, swing=.06, post=None, oct_=0):
    L = len(score.split())
    def f():
        n = loopy(L_(L / 4, bpm)); y = play(score, KEYS[key] + oct_, bpm, n, inst, swing, legato); y = monolow(st(y), 180); y = post(y, n, bpm) if post else y; y = tame(y, 11); return duck(y, bpm, side, .3) if side else y
    reg(B_, f'{name} - {desc}', f, 'loop', key + 'm', bpm, L / 4, -6.5, 9., ('bass', score, KEYS[key] + oct_))
tk = lambda s, b=1.4: (lambda m, d, v: talkbass(m, d, v, s if d > .13 else s[-2:], b)); fb = lambda p, dr=2.8, b=1.1: (lambda m, d, v: fingerbass(m, d, v, p, dr, b)); lo8 = lambda f, g=.5: (lambda m, d, v: lay(st(f(m, d, v)), st(f(m + 12, d, v)) * g))
def sweepf(lo, hi, cyc=1, res=.3): return lambda y, n, bpm: lay(st(lp(y.mean(1), 120, 2)), circ_l(hp(y, 120, 2), lo * (hi / lo) ** (.5 - .5 * np.cos(2 * np.pi * cyc * np.arange(n) / n)), res) * np.abs(y).max())
bl('Sampo', 'Talking Roller', 'F', 128, "0! . 0' 0' . 3! - 0' . 0' 12' . 10 - 7' . 0! . 0' 0' . 3! - 0' . 5' 3' . 2' . -2' .", tk('wao')); bl('Kultapoika', 'Rubber Bounce', 'G', 127, "0! . . 12' . 0 . 0' . . 12' . 10 . 0' . 0! . . 12' . 0 . 3' . . 5' . 3 . -2' .", rubber)
bl('Pohjan Akka', 'Growl Hook', 'A', 129, "0! - - . 0' 0' . 12! - . 10' . 7' . 3' . 0! - - . 0' 0' . 15! - . 14' . 12' . 7' .", millbass); bl('Tuomi', 'Slap Funk', 'E', 126, "0! . 12' . 0' 10' 12' . 0 . . 12' 3' . 5' 6' 7! . 12' . 0' 10' 12' . 5 . 3' . 0' . -2' .", fb(36, 3.))
bl('Marjatta', 'Picked And Dirty', 'G', 128, "0! 0' . 0 . 0' 3 . 0! 0' . 0 . 5' 3' . 0! 0' . 0 . 0' 7 . 6! . 5' . 3' . 1' .", fb(34, 4.)); bl('Joukahainen', 'Offbeat Pump', 'F', 128, ". . 0! . . . 0! 12' . . 0! . . . 3! 5' . . 0! . . . 0! 12' . . -2! . . . -4! 7'", pluckbass)
bl('Antero', 'Two Note Question', 'A', 128, "0! . . 0' . . 7! - . 0' . . 5' . 3' . 0! . . 0' . . 10! - . 7' . . 5' . 2' .", tk('ow')); bl('Kyllikki', 'Octave Runner', 'E', 127, "0! 12' 0' . 12' 0 . 12' 0! 12' 0' . 10' 12' . 7' 0! 12' 0' . 12' 0 . 12' 3! 15' 3' . 2' 14' . -2'", italo)
bl('Untamo', 'Deep Fretless', 'G', 124, "0! - - . . 0' . 3 - . 2' . 0 - . . -5! - - . . -5' . -2 - . -1' . 2 - . .", fb(35, 2., .9)); bl('Kullervo', 'Broken Growl', 'F', 130, "0! . 0' . . 1! . 0' . . 12! - 10' . 6' . 0! . 0' . . 1! . 0' . 5! - 3' . 1' . -2'", lambda m, d, v: norm(tube(millbass(m, d, v), 3.)) * (.5 + .5 * v))
bl('Lempi', 'Organ Bass', 'A', 126, "0! . . 0' 0 . 12' . . 0' . 10 . 7' . . 0! . . 0' 0 . 12' . . 15' . 14 . 12' . 7'", lambda m, d, v: donk(m, d, v)); bl('Hiiden Hirvi', 'Triplet Push', 'E', 128, "0! . . 0! . . 0! . . 0! . . 3' . 2' . 0! . . 0! . . 0! . . 7! . . 5' . 3' .", tk('uA', 1.6))
bl('Vesi', 'Acid Undertow', 'G', 128, "0! . 0' . 12~ . 0' . 3! . 0' 10~ . 7' . . 0! . 0' . 12~ . 15' . 14! . 12' 10~ . 5' . 3'", rubber, post=sweepf(400, 5000)); bl('Panu', 'Percolator', 'A', 129, ". 0' 0! . 0' . 0! . . 0' 0! . 12' . 10! . . 0' 0! . 0' . 0! . . 3' 5! . 3' . 2! .", lo8(pluckbass))
bl('Osmo', 'Lazy Upright', 'F', 125, "0! - . 0' . . 12' . 10 - . 7' . 3' . . 0! - . 0' . . 12' . 5 - . 3' . 2' . -2'", fb(32, 2.4)); bl('Rahvas', 'Festival Stomp', 'G', 129, "0! . 0! . 0' 0' . 3! . 3! . 0' . 5' 3' . 0! . 0! . 0' 0' . 7! . 6! . 5' . 3' 1' .", tk('wAo', 1.8))
bl('Rautahammas', 'Sixteenth Roller', 'F', 134, "0g . 0! 0' " * 7 + "0g . 3! 1'", italo, .6, swing=0.); bl('Kalma', 'Offbeat Sub Stab', 'E', 136, ". . 0! . . . 0! . . . 0! . . . 0! 0' . . 0! . . . 0! . . . 1! . . . -2! -2'", lambda m, d, v: tube(roller(m, d * 1.4, v), 3.), .3, swing=0.)
bl('Tuonen Tytti', 'Reese Undertow', 'G', 138, "0! - - - - . 0' . 0 - - - . 3' - . 0! - - - - . 0' . -2 - - - . 1' - .", lambda m, d, v: norm(sat(ladder2(np.stack([saw(np.full(N(d + .05), hz(m) * (1 + .012 * s))) + saw(np.full(N(d + .05), hz(m) * (1 - .009 * s))) for s in (1, -1)], 1), 500 + 1800 * v, .3), 4.)) * aenv(d, .004, .4, .8, .05)[:, None] * (.5 + .5 * v) + st(np.sin(2 * np.pi * hz(m) * T(d + .05)) * aenv(d, .004, .4, .8, .05)) * .6, .5, swing=0.)
bl('Surma', 'Ground Twice', 'A', 140, "0! . 0' 0' . 0! . 0' . 0' 0! . 12' . 10' . 0! . 0' 0' . 0! . 0' . 0' 1! . 0' . -2' .", lambda m, d, v: norm(tube(millbass(m, d, v), 4.)) * (.5 + .5 * v), .4, swing=0.); bl('Lovetar', 'Hypnotic Fives', 'E', 135, ' '.join("0! . 0' 3' ." .split()[i % 5] for i in range(32)), lambda m, d, v: pluckbass(m, d, v), .5, swing=0.)
bl('Vetehinen', 'Dub Sub', 'G', 130, "0! - - . . . 0' . . . 0 - . . . . 0! - - . . . 0' . . . -2 - . . 3' .", lambda m, d, v: tube(np.sin(2 * np.pi * hz(m) * T(d + .08)), 3.) * aenv(d, .003, .5, .8, .08) * (.5 + .5 * v), .3, swing=0.); bl('Ajatar', 'Tom Bass', 'A', 142, "0! . 0' 0! . 0' 0! . 0' 0! . 0' 3! . 0' . 0! . 0' 0! . 0' 0! . 0' 5! . 3' 0! . -2' .", lambda m, d, v: lay(st(tom(m + 12, .2)) * .6, st(pluckbass(m, d, v))), .4, swing=.04)
bl('Kipula', 'Overdriven Offbeats', 'F', 150, ". . 0! . . . 0! . . . 0! . . . 0! . . . 0! . . . 0! . . . 3! . . . 1! .", lambda m, d, v: norm(tube(roller(m, d * 1.5, v), 5.)) * (.5 + .5 * v), .3, swing=0.); bl('Tursas', 'Rave Octaves', 'G', 140, "0! . 12' 0 . 12' 0' 12! . 0' 12' . 0! . 12' 10' 0! . 12' 0 . 12' 0' 12! . 0' 13' . 12! . 10' 7'", italo, .3, swing=0.)
bl('Louhikaarme', 'Electro Slap', 'F', 133, "0! . . 0' . . 12' 0 . . 0' . 3! . 0' . 0! . . 0' . . 12' 0 . 6! . 5' . 3' . 1'", fb(36, 4.5, 1.4), .3, swing=0.); bl('Hornanen', 'Knocking Dark', 'E', 138, "0! 0' . 0' 0! . 0' . 0! 0' . 0' 1! . 0' . 0! 0' . 0' 0! . 0' . 6! 5' . 3' 1! . -2' .", millbass, .4, swing=0.)
def acidl(name, desc, key, bpm, score, a, b, res, dr):
    def f(): L = len(score.split()); n = loopy(L_(L / 4, bpm)); u = np.arange(n) / n; y = st(acid(score, KEYS[key] + 12, bpm, n, a, b, res, dr, .15 + .7 * (.5 - .5 * np.cos(2 * np.pi * u)))); return cverb(lay(y, st(subline(score, KEYS[key], bpm, n)) * .45), .5, .06)
    reg(B_, f'{name} - {desc}', f, 'loop', key + 'm', bpm, len(score.split()) / 4, -7., 9., ('bass', score, KEYS[key] + 12))
acidl('Kyykaarme', 'Acid Spiral', 'A', 138, "0! 0' 12~ . 0! 3~ 0' . 0! 0' 10~ 12 . 0' 7~ 5 0! 0' 12~ . 0! 3~ 0' . 13! 12~ 10' 7 . 5' 3~ 1 0! 0' 12~ . 0! 3~ 0' . 0! 0' 10~ 12 . 0' 7~ 5 15! 12~ 10' . 7! 5~ 3' . 1! 0' . 0~ 12 . 10' 7'", 180, 2700, .94, 5.); acidl('Myrkky', 'Acid Squelch', 'E', 130, "0! . 0~ 3 . 0' 5! . 3~ 0 . 0' 7! 5~ 3' . 0! . 0~ 3 . 0' 10! . 7~ 5 . 3' 2! 0~ -2' .", 150, 2200, .95, 4.); acidl('Sihina', 'Acid Whisper', 'F', 134, "0g 0g 0! 0g 12~ 0g 0! 0g 3g 0! 0g 0g 10~ 0! 0g 7' 0g 0g 0! 0g 12~ 0g 0! 0g 1g 0! 0g 0g 13~ 12! 0g 0'", 260, 3200, .92, 3.5)


# ================================================================== the crate
for i, r in REC.items():
    def full(r=r): loopy(r.n); return r.vinyl()
    def nod(r=r): loopy(r.n); return r.vinyl(None, False)
    reg(V + f'/{i} {r.band} - {r.title} ({r.year})', f'{r.title} Full Band', full, 'loop', r.key, r.bpm, 32, -8., 8.); i == 6 or reg(V + f'/{i} {r.band} - {r.title} ({r.year})', f'{r.title} No Drums', nod, 'loop', r.key, r.bpm, 32, -8., 8.)
def fl(no, name, key, bpm, bars, only, seq_, pitch=0., fx=None, **k):
    r = REC[no]
    def f():
        n = loopy(L_(bars * 4, bpm)); y = flip(r.vinyl(only, k.get('drums', False)), r.bpm, seq_, bpm, n, pitch, k.get('swing', .06), k.get('cut'), k.get('gate', .96)); y = fx(y, n, bpm) if fx else y; return circ(lambda z: hp(z, 110, 2), sat(norm(y), 1.7), .3)
    reg(V + f'/{no} {r.band} - {r.title} ({r.year})', f'Flip {name}', f, 'loop', key, bpm, bars * 4, -8., 8.)
ec = lambda t=.75, w=.25, rv=.15: (lambda y, n, bpm: cverb(cecho(y, t * 60 / bpm, .45, 5, w), 1.2, rv)); opn = lambda lo, hi, c=1, r=.3: (lambda y, n, bpm: circ_l(y, lo * (hi / lo) ** (.5 - .5 * np.cos(2 * np.pi * c * np.arange(n) / n)), r))
gate16 = lambda p: (lambda y, n, bpm: y * smooth(np.repeat([dict(x=1., o=.5)[c] if c != '.' else 0. for c in (p * 64)[:int(round(n / SR * bpm / 15))]], int(np.ceil(n / round(n / SR * bpm / 15))))[:n], 2.5)[:, None])
st4 = lambda *bs: [(b * 16 + i, 1, s * 4 + i * .25, 0, 1.) for b, s in enumerate(bs) for i in range(16)]
fl(1, 'Filtered Strings', 'Am', 128, 4, ('strings', 'keys'), st4(0, 1, 2, 3), 0, opn(450, 9000)); fl(1, 'Guitar And Brass', 'Gm', 126, 2, ('guitar', 'brass', 'keys'), [(0, 2.5, 0, 0, 1.), (3, 1.5, .75, 0, .8), (6, 3, 1.5, 0, 1.), (11, 1.5, .5, 0, .7), (14, 2, 3.25, 0, .8), (16, 2.5, 0, 0, 1.), (19, 1.5, .75, 0, .8), (22, 2, 1.5, 0, 1.), (25, 2, 1.5, 3, .9), (28, 3, 1.5, 0, 1.)], -2); fl(1, 'Techno Disco', 'Am', 136, 2, ('strings', 'brass'), [(i, 1, 0 if i % 8 < 4 else .75, 0, .5 + .5 * (i % 4 == 2)) for i in range(32)], 0, opn(500, 6000, 1, .4))
fl(2, 'Piano House', 'Gm', 124, 4, ('piano', 'organ'), st4(0, 1, 2, 7)); fl(2, 'Piano Stabs Up', 'Am', 128, 2, ('piano',), [(0, 2.5, 0, 0, 1.), (3, 2.5, .75, 0, .9), (6, 3, 1.5, 0, 1.), (11, 2, 2.75, 0, .9), (14, 1.5, 3.5, 0, .8), (16, 2.5, 8, 0, 1.), (19, 2.5, 8.75, 0, .9), (22, 3, 9.5, 0, 1.), (27, 2, 10.75, 0, .9), (30, 1.5, 11.5, 0, .8)], 2); fl(2, 'Rave Piano', 'Gm', 140, 4, ('piano',), [(b * 16 + i, 1.8 if i != 14 else 1.5, s * 4, 0, 1. - .2 * (j % 2)) for b, s in enumerate((0, 0, 2, 6)) for j, i in enumerate((0, 3, 6, 8, 11, 14))], 0, ec(.75, .2, .15))
fl(3, 'Rhodes In Dub', 'Em', 126, 2, ('rhodes',), [(3, 5, .5, 0, 1.), (13, 4, 1.75, 0, .9), (19, 5, 16.5, 0, 1.), (28, 3, 17.75, 0, .8)], 0, ec(.75, .5, .25)); fl(3, 'Vibes Hook', 'Em', 128, 2, ('vibes',), [(0, 3, 0, 0, 1.), (4, 2, 1.5, 0, .9), (7, 3, .75, 0, .9), (12, 3, 1.5, 0, .9), (16, 3, 0, 0, 1.), (20, 2, 1.5, 3, .9), (23, 3, 1.5, 0, .9), (28, 3, .75, -2, .9)], 0, ec(.75, .35, .2)); fl(3, 'Upright And Rhodes', 'Fm', 125, 4, ('bass', 'rhodes'), st4(0, 1, 0, 6), 1)
fl(4, 'Montuno', 'Am', 128, 4, ('piano', 'brass'), st4(0, 1, 2, 7)); fl(4, 'Brass Call', 'Gm', 127, 2, ('brass',), [(i, 1, i * .25, 0, 1.) for i in range(5, 16)] + [(22, 1.4, 1.5, 0, 1.), (24, 1.4, 2., 0, .9), (27, 3, 2.5, 0, 1.)], -2, ec(.75, .18, .12)); fl(4, 'Timbales And Bell', '', 128, 4, ('perc',), st4(0, 1, 2, 7), 0, None, drums=True); fl(4, 'Montuno In The Warehouse', 'Am', 138, 2, ('piano',), [(i, 1, (0, .75, 1.25, 1.75, 2.25, 2.75)[i % 6], 0, 1. if i % 3 == 0 else .6) for i in range(32)], 0, opn(400, 7000, 1, .45))
fl(5, 'Clavinet Riff', 'Fm', 129, 2, ('clav',), st4(0, 1)); fl(5, 'Slap And Clav', 'Gm', 128, 4, ('bass', 'clav'), st4(0, 1, 0, 1)[:-6] + [(58 + i, 1, 4 + (i % 2) * .25, 0, .9) for i in range(6)], 2); fl(5, 'Synth Brass Stabs', 'Fm', 134, 2, ('brass',), [(0, 1.5, 0, 0, 1.), (3, 1.5, 0, 0, .8), (6, 2, 0, 0, 1.), (11, 1.5, 2.5, 0, .9), (14, 2, 3, 0, 1.), (16, 1.5, 0, 0, 1.), (19, 1.5, 0, 0, .8), (22, 2, 0, 0, 1.), (26, 1.5, 0, 3, .9), (29, 2, 3, 0, 1.)], 0, ec(.75, .2, .15))
fl(6, 'Strings In A Gate', 'Fm', 134, 4, ('strings', 'cellos', 'horn'), [(b * 16, 16, s * 4, 0, 1.) for b, s in enumerate((0, 2, 4, 6))], 0, lambda y, n, bpm: cverb(gate16('x.xx.xx.x.xx.x.x')(y, n, bpm), 1.2, .15), gate=1.); fl(6, 'Orchestra Chord', 'Em', 136, 2, ('strings',), [(i, 2.2, 1., 0, g) for i, g in ((0, 1.), (3, .8), (6, 1.), (11, .8), (14, .9), (19, .8), (22, 1.), (27, .9), (30, .7))], -1, ec(.75, .3, .25)); fl(6, 'Timpani March', '', 140, 2, ('timpani',), [(0, 3, 0, 0, 1.), (4, 2, 2.75, 0, .7), (6, 2, 3, 0, .8), (8, 3, 0, 0, 1.), (12, 2, 3., 0, .8), (14, 2, 3.5, 0, .9), (16, 3, 0, 0, 1.), (20, 2, 2.75, 0, .7), (22, 2, 3, 0, .8), (24, 2, 0, 0, 1.), (26, 2, 3., 0, .8), (28, 2, 3.5, 0, .9), (30, 2, 3.5, 0, 1.)], 0, None, drums=True)
fl(7, 'Chase Brass', 'Gm', 138, 2, ('brass',), [(0, 1.8, 0, 0, 1.), (3, 1.5, .75, 0, .8), (6, 1.8, 0, 0, 1.), (11, 1.5, .75, 0, .8), (14, 1.8, 28, 0, 1.), (19, 1.5, .75, 0, .8), (22, 1.8, 0, 0, 1.), (25, 1.5, 28, 0, .9), (28, 3, 7.25, 0, 1.)], 0, ec(.75, .2, .15)); fl(7, 'Vibes And Panic', 'Am', 134, 2, ('vibes', 'strings'), [(i, 1, (i * .5) % 4, 0, 1. if i % 4 == 0 else .7) for i in range(32)], 2, opn(700, 9000)); fl(7, 'Bongo Pursuit', '', 136, 4, ('drums',), st4(0, 1, 2, 7), 0, None, drums=True)
fl(8, 'Marimba Rolling', 'Em', 124, 4, ('marimba',), st4(0, 1, 2, 3)); fl(8, 'Marimba In Threes', 'Fm', 134, 3, ('marimba',), [(i, 1, (i % 3) * .5, (0, 0, 0, 3)[(i // 12) % 4], 1. if i % 3 == 0 else .6) for i in range(48)], 1, ec(.75, .3, .2)); fl(8, 'Harp And Nylon', 'Gm', 125, 4, ('nylon', 'harp', 'flute'), st4(0, 1, 2, 3), 3, ec(.75, .18, .18))


# ================================================================== stabs and chords, in four keys
def stab_rec(no, beat, only, base, d, root, drive=2., rv=.16, lead=0., t=1.):
    def f(): r = REC[no]; a = N(beat * 60 / r.bpm + lead); x = semis2(r.vinyl(only, False)[a:a + N(d * 2)], root - base)[:N(d)]; x = norm(x) * ar(len(x), .001, d * .35)[:, None]; x = sat(peakeq(x, 2500, 2.5, .7), drive); return verb(hp(x, 90), t, rv, .4, 1.2)
    return f
for ky, r_ in KEYS.items():
    q = {'E': 4, 'F': 5, 'G': 7, 'A': 9}[ky]; near = lambda base: base + (q - base + 6) % 12 - 6
    for nm, no, bt, on, base, d, dr, rv, t_ in (('Kultainen - Disco Brass Hit', 1, 0, ('brass', 'strings', 'keys'), 57, .45, 2.4, .16, 1.), ('Kirkko - House Piano Chord', 2, 0, ('piano',), 55, .55, 2., .14, 1.), ('Vipunen - Rhodes Minor Nine', 3, .5, ('rhodes',), 52, 1.1, 1.8, .25, 1.8), ('Takomo - Synth Brass Punch', 5, 0, ('brass',), 53, .4, 2.6, .16, 1.), ('Tuonela - String Orchestra Chord', 6, .6, ('strings', 'horn'), 53, 1.4, 1.8, .3, 2.4), ('Takaa-Ajo - Thriller Brass', 7, 28, ('brass',), 55, .3, 3., .18, 1.2)):
        reg(G + f'/{ky} minor', nm, stab_rec(no, bt, on, base, d, near(base), dr, rv, 0., t_), 'shot', ky + ('m7b5' if False else 'm'), lufs=-7.5, push=8.)
    m = 48 + q
    def sy(fn, ns_, d, rv=.2, t=1.4, e=None, m=m):
        def f(): y = lay(*[st(fn(m + n, d, 1.)) for n in ns_]); y = np.concatenate([y, np.zeros((N(1.2), 2))]); y = echo(y, e, .5, 6, .3) if e else y; return verb(hp(norm(y), 110), t, rv, .4, 1.3)
        return f
    reg(G + f'/{ky} minor', 'Revontuli - Wide Saw Chord', sy(aurora, (0, 7, 12, 15, 19, 22), .35), 'shot', ky + 'm', lufs=-7.5, push=8.); reg(G + f'/{ky} minor', 'Halla - Warehouse Stab', sy(lambda m, d, v: sat(stabb(m, d, v), 2.5), (0, 3, 7), .14, .28, 1.8), 'shot', ky + 'm', lufs=-7.5, push=8.); reg(G + f'/{ky} minor', 'Hiiden Torvi - Hoover', sy(hoover, (0, 12), .7, .2, 1.6), 'shot', ky + '5', lufs=-7., push=8.); reg(G + f'/{ky} minor', 'Kajo - Dub Chord With Echo', sy(juno, (0, 3, 7, 10, 14), .16, .3, 2.4, .357), 'shot', ky + 'm9', lufs=-8.5, push=8.)
    reg(G + f'/{ky} minor', 'Urkuyo - Organ Chord', sy(organ, (0, 3, 7, 12), .3, .14, .9), 'shot', ky + 'm', lufs=-7.5, push=8.)


# ================================================================== one-shots
K_ = O_ + '/Kicks'
for ky, r_ in KEYS.items():
    for nm, fn in (('Jyva - Tight House', lambda r=r_: kick3(r, .3, 1., 2., 1.1, .2)), ('Myllynkivi - Round And Heavy', lambda r=r_: kick3(r, .5, .85, 1.6, .7, .36)), ('Lekuri - Punchy Tech House', lambda r=r_: kick3(r, .34, 1.25, 2.6, 1.4, .22, .35)), ('Moukari - Warehouse', lambda r=r_: kick3(r, .4, 1.2, 4., 1., .26, .6)), ('Ahjo - Peak Time With Rumble', lambda r=r_: lay(kick3(r, .4, 1.2, 3.2, 1.2, .25, .4), np.concatenate([np.zeros((N(.11), 2)), monolow(norm(lp(verb(st(kick3(r, .3)), 1.2, 1., .9, 1.8, 0., 28), 130, 3))[:N(.34)] * (ar(N(.34), .05, .06) * .5)[:, None], 200)]))), ('Hiisi - Distorted', lambda r=r_: hardkick(r, .38, 7., 1., .25))): reg(K_, nm, fn, 'shot', ky + '1', lufs=-5.5, push=5.)
C_ = O_ + '/Claps And Snares'; W = lambda x, t=.5, m=.12: verb(st(x), t, m, .35, .8)
for nm, fn in (('Kammen - Hand Clap', lambda: CL(1.)), ('Kammen - Bright Clap', lambda: W(CL(1., 3), .3, .08)), ('Halko - Techno Clap', lambda: W(TC(1.), .6, .14)), ('Oksa - Snap', lambda: W(lay(cc0('perc_snap2', 0), real(37, 1., 5, .6) * .5), .3, .1)), ('Parkki - Rimshot', lambda: W(lay(real(37, 1., 0, .6, 2.4), st(rim(81)) * .5), .3, .08)), ('Parkki - Techno Rim', lambda: W(sat(lay(real(37, 1., -4, .5, 3.), TC(1.) * .3), 2.), .9, .2)), ('Kelo - Fat Snare', lambda: W(lay(real(40, 1., -2, .4, 2.4), snare(.24, 50, 'ber') * .7), .4, .1)), ('Kelo - Funk Snare', lambda: W(real(38, 1., 1, .5, 2.6), .35, .1)), ('Kelo - Broken Snare', lambda: W(crush(sat(real(38, 1., -3, .6, 4.), 3.), 8, 16000), .4, .12)), ('Halko - Clap Stack', lambda: W(lay(CL(1.), TC(1., 2) * .7, cc0('elec_hi_snare', 2) * .3), .5, .1))): reg(C_, nm, fn, 'shot', lufs=-8., push=6.)
Hf = O_ + '/Hats And Cymbals'
for nm, fn in (('Huurre - Closed Tight', lambda: H(1., .035)), ('Huurre - Closed Crisp', lambda: H(1., .06)), ('Huurre - Closed Soft', lambda: hp(real(42, .3, 1, 0, 1.2, .08), 3000)), ('Nasta - Closed Techno', lambda: TH(1., .04)), ('Nasta - Closed Dirty', lambda: sat(TH(1., .07), 4.)), ('Huurre - Open House', lambda: OH(1., .24)), ('Huurre - Open Long', lambda: OH(1., .45)), ('Nasta - Open Techno', lambda: TO(1., .24)), ('Nasta - Open Sizzle', lambda: sat(TO(1., .4), 3.)), ('Kello - Ride', lambda: lay(real(51, 1., 0, .2, 1.8, .9, 600), ride(.7) * .4)), ('Kello - Ride Bell', lambda: real(53, 1., 0, .3, 1.8, .9, 500)), ('Kello - Dark Techno Ride', lambda: sat(lay(real(59, 1., -4, .2, 2.4, .8, 700), ride(.6) * .6), 2.)), ('Tahti - Crash', lambda: real(49, 1., 0, .1, 1.6, 2.4, 300)), ('Tahti - Low Crash', lambda: verb(real(57, 1., -5, .1, 1.8, 3., 200), 2.2, .2)), ('Lese - Shaker', lambda: SH_(1.)), ('Lese - Cabasa', lambda: real(69, 1., 0, .4, 1.6, .16, 2000)), ('Lese - Tambourine', lambda: real(54, 1., 0, .3, 1.6, .25, 1500))): reg(Hf, nm, fn, 'shot', lufs=-10., push=6.)
Pf = O_ + '/Percussion'
for nm, fn in (('Karja - Cowbell', R(56, 0, .3, 2., .4, 250)), ('Karja - Cowbell Low', R(56, -5, .3, 2.4, .4, 200)), ('Karja - Agogo', R(67, 0, .3, 1.8, .4, 300)), ('Kannel - Conga Open', R(63, 0, .2, 1.8)), ('Kannel - Conga Low', R(64, -3, .2, 1.8)), ('Kannel - Conga Slap', R(62, 2, .6, 2.)), ('Kannel - Bongo High', R(60, 0, .4, 1.8)), ('Kannel - Bongo Low', R(61, 0, .3, 1.8)), ('Pelti - Timbale High', R(65, 0, .4, 2.2)), ('Pelti - Timbale Low', R(66, 0, .4, 2.2)), ('Kaukaa - Tabla Na', TB('tabla_na', 0)), ('Kaukaa - Tabla Bend', TB('tabla_ghe8', 0)), ('Kaukaa - Tabla Tun', TB('tabla_tun3', 0)), ('Puu - Woodblock', R(76, 0, .5, 1.8)), ('Puu - Claves', R(75, 0, .5, 1.8)), ('Puu - Guiro', R(73, 0, .2, 1.8, .4)), ('Rumpu - Tom Low', lambda v: lay(real(41, v, -2, .3, 2.4), st(tom(41, .4)) * .6)), ('Rumpu - Tom Mid', lambda v: lay(real(45, v, 0, .3, 2.4), st(tom(46, .35)) * .6)), ('Rumpu - Tom High', lambda v: lay(real(48, v, 0, .3, 2.4), st(tom(50, .3)) * .6)), ('Romu - Oil Drum', lambda v: W(sat(lay(real(47, v, -6, .5, 3.), st(metal(410, .4, .25, 26, 6., 4, 1.)) * .5), 2.4), .9, .16)), ('Romu - Anvil', lambda v: W(sat(metal(1250, .5, .4, 24, 7., 1, 1.), 2.4), 1., .15))): reg(Pf, nm, (lambda fn=fn: fn(1.)), 'shot', lufs=-8., push=3.)
Bf = O_ + '/Bass Notes'
for nm, fn, d in (('Sampo - Talking', tk('wao'), .45), ('Pohjan Akka - Growl', millbass, .5), ('Kultapoika - Rubber', rubber, .4), ('Joukahainen - Pluck', pluckbass, .35), ('Tuomi - Slap Guitar', fb(36, 3.), .5), ('Untamo - Fretless', fb(35, 2.), .7), ('Lempi - Organ Donk', donk, .35), ('Kipula - Overdriven', lambda m, d, v: norm(tube(roller(m, d, v), 5.)), .4)):
    for ky in ('F', 'A'): reg(Bf, nm, (lambda fn=fn, d=d, r=KEYS[ky]: monolow(st(fn(r, d, 1.)), 180)), 'shot', ky + '1', lufs=-6.5, push=8.)
