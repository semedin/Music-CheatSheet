"""Ten kits. Side one, Kulta (gold): tech house. Side two, Rauta (iron): techno. No voices: the bass and the sampled bands do the talking.
Each kit has two basslines and two hooks, so that a track has a first drop and a second one."""
from sampo_crate import *
from hxb_kits import aurora, hoover, organ, stabb
KITS = []
class SK(Kit):
    def __call__(s, fn): s.fn = fn; KITS.append(s); return fn
    def tops(s, sel, kit, **k): return tops(sel, s.bpm, s.n, kit, swing=k.pop('swing', 0.), **k)
    def rex(s, no, only=None, start=0, beats=32, pitch=0., mask=None, div=.5, drums=False, gate=.97, shift=0):
        """A record cut in small pieces on its own beat and put back together on ours, like the slices of a REX loop."""
        r = REC[no]; q = []; st_ = int(div * 4); n = s.steps // st_
        for i in range(n):
            c = mask[i % len(mask)] if mask else 'x'
            if c == '.': continue
            g = {'x': 1., 'o': .6, '-': .35}[c]; q.append((i * st_, st_, start + ((i + shift) * div) % beats, 0, g))
        return flip(r.vinyl(only, drums), r.bpm, q, s.bpm, s.n, pitch, s.swing, gate=gate)
    def flip(s, no, seq_, only=None, bars=2, **k):
        r = REC[no]; q = [(i + b * 16, *e) for b in range(0, s.bars, bars) for i, *e in seq_]; return flip(r.vinyl(only, k.pop('drums', False)), r.bpm, q, s.bpm, s.n, swing=s.swing, **k)
def sampled(no, beat, base, only=None, lo=300, hi=6000, dk=.09, res=.25, drive=2.5, lead=0.):
    """One moment of a record as an instrument: pitched like a sampler does it, so higher notes are shorter and brighter."""
    r = REC[no]; a = N(beat * 60 / r.bpm + lead)
    def f(m, d, v): x = r.vinyl(only, False)[a:a + N(3.)]; y = semis2(x, m - base)[:N(d + .08)]; t = np.arange(len(y)) / SR; c = lo + hi * v * np.exp(-t / (dk + d * .4)); y = np.stack([ladder(norm(y[:, k]), c, res, 1.2) for k in (0, 1)], 1); return sat(norm(y), drive) * (ar(len(y), .001, .07) * (.45 + .55 * v))[:, None]
    return f
# ---- drums, made of recorded and synthetic halves
def H(v, d=.05): return norm(lay(real(42, v, rn(-.5, 1.), .5, 1.6, .09, 3000) * .7, hat(d, 'hel') * .55))
def OH(v, d=.2): return norm(lay(real(46, v, 0, .3, 1.8, d * 1.2, 2500) * .65, hat(d, 'hel', True) * .6))
def TH(v, d=.05): return norm(lay(real(42, v, 2, .6, 2., .07, 4000) * .35, hat(d, 'ber') * .8))
def TO(v, d=.2): return norm(lay(real(46, v, 1, .3, 2., d * 1.2, 3500) * .4, hat(d, 'ber', True) * .8))
def CL(v, p=0): return norm(lay(clap(.26, 'hel'), real(39, 1., p, .4, 1.8) * .6, real(40, v, 2 + p, .5, 1.8, .16, 180) * .45))
def TC(v, p=0): return norm(lay(clap(.3, 'ber'), real(39, 1., p - 2, .5, 2.6) * .5, snare(.18, 53, 'ber') * .45))
def SH_(v): return norm(lay(real(70, v, 0, .2, 1.4, .1, 3500) * .6, shaker(.08) * .6))
R = lambda n, p=0, s=.3, d=1.6, c=None, lo=90: (lambda v: real(n, v, p, s, d, c, lo))
TB = lambda name, p=0, c=None: (lambda v: cc0(name, p, v, c))
def congas(p=0): return dict(t1=(R(63, p), .8, .35), t2=(R(64, p), .9, -.3), t3=(R(64, p - 4), .9, -.1), s=(R(62, p, .5), .55, .2), r=(R(75, 0, .4), .3, -.5), k=(R(64, p - 7, .1), .5, 0))
def latin(p=0): return dict(congas(p), d=(R(70, 0, .3, 1.4, .1, 3000), .45, .3), h=(R(70, 2, .4, 1.4, .08, 4000), .4, -.35), p=(R(54, 0, .3, 1.4, .12, 3000), .3, .5), b=(R(67, p, .3, 1.5, .2), .3, .5), o=(R(69, 0, .3, 1.4, .12, 3000), .5, -.4))
def hats_(h=H, o=OH, g=.7): return dict(h=(h, g, .15), p=(lambda v: h(v, .035), g * .6, -.2), o=(o, g * .9, 0), d=(lambda v: h(v, .06), g * .8, .3), b=(R(54, 0, .3, 1.5, .1, 3000), .35, .4), s=(R(37, 3, .5, 1.6, .06, 300), .5, -.25), r=(R(37, 0, .5), .5, .25))
LAT, SOU, AFR, CAL, SAM, DIS, BOM, SONGO, HIGH = 'drummer8/session2/7', 'drummer7/eval_session/3', 'drummer8/session2/13', 'drummer1/session3/17', 'drummer1/session1/28', 'drummer8/session2/27', 'drummer1/session3/12', 'drummer8/session2/35', 'drummer8/session2/42'
def moving(k, x, lo, hi, cyc=1, res=.2, ph=-1.57): u = np.arange(k.n) / k.n; c = lo * (hi / lo) ** (.5 + .5 * np.sin(2 * np.pi * cyc * u + ph)); return circ_l(x, c, res)
def circ_l(x, c, res=.2, dr=1.): return np.stack([ladder(x[:, i] / (np.abs(x).max() + 1e-9), c, res, dr) for i in (0, 1)], 1)
def fillers(k, *xs, at=((62, .8), (94, .6), (126, 1.))):
    y = np.zeros((k.n + N(8), 2))
    for i, (s, g) in enumerate(at): x = norm(st(xs[i % len(xs)]())) * g; e = xs[i % len(xs)].__name__ == 'pre'; a = N(s * k.q); a = max(0, N((s + 2) * k.q) - len(x)) if e else a; y[a:a + len(x)] += x[:len(y) - a]
    return cverb(dsp_fold(y, k.n), 1.8, .25)
def tr(bar, *steps):
    """One bar of a bassline carried along with the chords: tr(bar, 0, 0, 5, -5) -> four bars."""
    o = []
    for q in steps: o += [''.join([str(int(t.rstrip("!~'g")) + q), t[len(t.rstrip("!~'g")):]]) if t not in '.-' else t for t in bar.split()]
    return ' '.join(o)
def back(fn, d):
    def pre(): return swell(fn(), d)
    return pre
def tomfill(k, notes_=(48, 48, 47, 45, 45, 43), st_=(0, 1, 2, 3, 4, 5)):
    def f(): return lay(*[np.concatenate([np.zeros((N(s * k.q), 2)), real(n, .7 + .05 * i, -2, .4, 2.4)]) for i, (n, s) in enumerate(zip(notes_, st_))])
    return f


# ================================================================== KULTA, tech house
K = SK('1', 'Hieho', 'KULTA', 'Latin Tech House', 128, 'Am', 33, .1)
@K
def _(k):
    """The heifer with golden horns: a salsa band that never was, a cowbell, and a bass that pushes ahead of the beat."""
    A = ". . 0! . . 0' 12' . . . 0 . 7' . 10' 12' . . 0! . . 0' 12' . . . 3 - 2' . 3' 4' . . 5! . . 5' 17' . . . 5 . 12' . 8' 5' . . -5! . . -5' 7' . . . 7 - 5' . 2' -1'"
    B = "0! - . 0' . . 3' . 0 - . 12' . 10' 7' . 0! - . 0' . . 3' . 7 - 5' . 3' . 4' . 5! - . 5' . . 8' . 5 - . 12' . 8' 5' . -5! - . -5' . . 2' . -5 - 7' . 5' . 2' -1'"
    S = dict(kick=k.drums((lambda v: kick3(33, .34, 1., 2.2, 1.1, .22), 'x...', 1., 0), human=0)); S['bass A'] = k.duck(k.play(A, 33, pluckbass), .5, .3); S['bass B'] = k.duck(k.play(B, 33, lambda m, d, v: talkbass(m, d, v, 'waw' if v > .9 else 'ue')), .5, .3)
    S['clap'] = cverb(k.drums((CL, '....x.......x...', 1., 0, '....x.......x..o')), .5, .1); S['hats'] = k.drums((OH, '..x.', .9, 0), (H, '-.o.-.oo-.o.-.o-', .5, .2), (SH_, 'o-x-o-x-o-x-o-xo', .5, -.3))
    S['tops'] = k.tops(BOM, dict(latin(2), h=(R(56, 3, .3, 1.8, .18, 300), .5, .3))); S['perc'] = cverb(k.drums((R(56, 0, .2, 2., .3, 250), 'x..x..x.x..x.xx.', .7, .15), (R(65, 0, .4, 2.), '..............o...............xx', .7, -.4), (R(73, 0, .2, 1.4, .3), '........x...............x.......', .35, .5)), .5, .12)
    S['crate'] = k.duck(k.flip(4, [(b * 16 + i * 2, 2, src * 4 + i * .5, 0, 1. if i != 7 else .5) for b, src in enumerate((0, 1, 2, 7)) for i in range(8)], ('piano',), bars=4, gate=.9), .45, .35); S['crate'] = hp(S['crate'], 180)
    br = [(b * 16 + i, 1, src * 4 + i * .25, 0, 1.) for b, src in ((0, 0), (2, 2), (3, 4)) for i in range(5, 16)] + [(16 + i, 1, i * .25, 0, .55) for i in (6, 8)]
    S['hook A'] = k.duck(cverb(cecho(sat(norm(k.flip(4, br, ('brass',), bars=4, gate=1.02)), 1.8), k.t(.75), .35, 4, .18), .9, .16), .35)
    hb = "0! . 0' . . 3 . . 0' . 3 . 5' . 7 . . 7' . 5 . 3' . . 0! . . 3' . . -2 ."; S['hook B'] = k.duck(cverb(k.play(hb, 57, lambda m, d, v: lay(st(talkbass(m - 12, d, v, 'wa', 1.3)), organ(m, d, v) * .5)), .7, .14), .4)
    S['candy'] = fillers(k, back(lambda: real(49, 1.), k.t(1)), lambda: real(58, 1., 0, .2), tomfill(k, (65, 65, 66, 65, 66, 66)))
    k.mid = {'bass A': (A, 33), 'bass B': (B, 33), 'hook B': (hb, 57)}; k.gr = BOM; return S
K = SK('2', 'Jousi', 'KULTA', 'Deep Tech', 126, 'Em', 28, .14)
@K
def _(k):
    """The bow: an upright bass, a Rhodes caught between two chords, and a lot of air."""
    A = "0! . . 0' . . 12' . . 0 . 10' . 7 . . 0! . . 0' . . 12' . . 3 . 5' . 6' 7' . 0! . . 0' . . 12' . . 0 . 10' . 7 . . -5! . . -5' . . 7' . . -2 . -1' . 2' 3' ."
    B = "0! - - . . . 0' 0' . . 12 . 10' . . 0' 0! - - . . . 0' 0' . . 15 . 14' . 12' ."
    S = dict(kick=k.drums((lambda v: kick3(28, .4, .85, 1.7, .9, .27), 'x...', 1., 0), human=0)); S['bass A'] = k.duck(k.play(A, 28, lambda m, d, v: fingerbass(m, d, v, 32, 2.2, .9)), .5, .3); S['bass B'] = k.duck(k.play(B, 28, millbass), .5, .3)
    S['clap'] = cverb(k.drums((lambda v: norm(lay(real(37, 1., 0, .6, 2.), clap(.2) * .5)), '....x.......x...', 1., 0, '....x.......x-.o')), .6, .14); S['hats'] = k.drums((OH, '..x...x...x...x.', .7, 0), (H, 'o-.oo-.oo-.oo-oo', .5, .2))
    S['tops'] = k.tops(SOU, dict(hats_(g=.6), k=(R(63, -5, .2), .5, -.2)), swing=.06); S['perc'] = cverb(cecho(k.drums((R(76, 0, .4, 1.6), '...x......x.....', .6, .4), (R(77, 0, .4, 1.6), '......x......x..', .6, -.4), (R(80, 0, .2, 1.2, .2), '..............x...............x.', .3, .6), (TB('tabla_na', 0), '.......x...............x..x.....', .5, 0)), k.t(.75), .4, 4, .2), .8, .14)
    S['crate'] = k.duck(cverb(moving(k, k.flip(3, [(3, 5, .5, 0, 1.), (13, 4, 1.75, 0, .9), (19, 5, 16.5, 0, 1.), (26, 1.5, 17.75, 0, .7), (28, 1.5, 17.75, 3, .8)], ('rhodes',)), 900, 5200, 1), 1.6, .22), .5)
    S['hook A'] = k.duck(cverb(cecho(k.flip(3, [(0, 3, 0, 0, 1.), (6, 2, 1.5, 0, .9), (9, 2, .75, 0, .8), (16, 3, 8., 0, 1.), (22, 2, 9.5, 0, .9), (25, 3, 10.75, 0, .9), (30, 1.5, 0, 12, .6)], ('vibes',)), k.t(.75), .5, 7, .4), 2., .24), .4)
    hb = "7! . . 7' . . 10 . . 7' . 5 . . 3' . 7! . . 7' . . 12 . . 10' . 7 . 5' . 3'"; S['hook B'] = k.duck(cverb(cecho(k.play(hb, 52, lambda m, d, v: lay(organ(m, d, v), organ(m + 7, d, v) * .4)), k.t(.75), .45, 6, .25), 1.2, .18), .4)
    S['candy'] = fillers(k, back(lambda: REC[3].vinyl(('rhodes',), False)[N(.26):N(1.2)], k.t(2)), lambda: cc0('perc_door', 0), tomfill(k, (77, 76, 77, 76, 76, 76)))
    k.mid = {'bass A': (A, 28), 'bass B': (B, 28), 'hook B': (hb, 52)}; k.gr = SOU; return S
K = SK('3', 'Kirjokansi', 'KULTA', 'Disco Tech House', 128, 'Gm', 31, .08)
@K
def _(k):
    """The bright-coloured lid of the Sampo: a string section from 1975 in a filter, and a bass guitar in a hurry."""
    A = "0! . 12' 0 . 0' 12' . 0 . 12' . 10' . 12' 0' 0! . 12' 0 . 0' 12' . 0 . 3' . 7' . 10' 12' " + "5! . 17' 5 . 5' 17' . 5 . 17' . 15' . 17' 5' 5! . 17' 5 . 5' 12' . 5 . 4' . 2' . 0' -2' " + "-4! . 8' -4 . -4' 8' . -4 . 8' . 7' . 8' -4' -4! . 8' -4 . -4' 8' . -4 . 0' . 3' . 5' 7' " + "-5! . 7' -5 . -5' 7' . -5 . 7' . 5' . 7' -5' -5! . 7' -5 . -1' 2' . 7 . 5' . 2' . -1' -2'"
    B = tr("0! - . . 0 . . 0' . . 0 - . . 3' 5'", 0, 0, 0) + " 0! - . . 0 . . 0' . . 7 - . 5' . 3' " + tr("0! - . . 0 . . 0' . . 0 - . . 3' 5'", 0, 0) + " -2! - . . -2 . . -2' . . -2 - . . 2' 3' -4! - . . -4 . . -4' . . -5 - . -5' -1' 2'"
    S = dict(kick=k.drums((lambda v: kick3(31, .34, 1., 2.2, 1.15, .22), 'x...', 1., 0), human=0)); S['bass A'] = k.duck(k.play(A, 31, lambda m, d, v: fingerbass(m, d, v, 33, 3.), legato=.8), .5, .28); S['bass B'] = k.duck(k.play(B, 31, lambda m, d, v: talkbass(m, d, v, 'wA' if d > .15 else 'o')), .5, .3)
    S['clap'] = cverb(k.drums((CL, '....x.......x...', 1., 0, '....x..-....x.xx')), .5, .12); S['hats'] = k.drums((OH, '..x.', 1., 0), (H, 'o-o-o-o-o-o-o-oo', .45, .2), (R(54, 0, .3, 1.5, .12, 3000), 'x-o-x-o-x-o-x-o-', .4, -.3))
    S['tops'] = k.tops(DIS, dict(hats_(g=.5), k=(R(64, 0, .2), .5, -.2), s=(R(62, 2, .5), .6, .3))); S['perc'] = cverb(k.drums((R(56, 5, .3, 1.8, .2, 300), '..x...x...x..xx.', .4, .35), (R(63, 0), '...x..x....x..x.', .6, -.3), (R(64, 0), '.......xx......x', .6, -.1)), .5, .12)
    st_ = hp(k.rex(1, ('strings', 'keys', 'guitar'), pitch=-2, gate=.98), 200); S['crate'] = k.duck(moving(k, st_, 500, 9000, 1, .35), .65, .45)
    S['hook A'] = k.duck(cverb(sat(norm(k.flip(1, [(b * 32 + a, l, b * 8 + q, 0, g) for b in range(4) for a, l, q, g in ((0, 2.5, 0, 1.), (3, 1.5, .75, .8), (6, 3, 1.5, 1.), (11, 1.5, .75, .8), (14, 2, 1.5, .9), (16, 2.5, 0, 1.), (19, 1.5, .75, .8), (22, 5, 1.5, 1.), (28, 1.5, 0, .7), (30, 2, .75, .9))], ('brass', 'strings'), bars=8, pitch=-2)), 1.8), .8, .14), .5)
    hb = "7! . 10' . 12 . 10' 7 . 5' . 7 . 3' . 5' 7! . 10' . 12 . 15' 14 . 12' . 10 . 7' . 5'"; S['hook B'] = k.duck(cverb(k.play(hb, 55, lambda m, d, v: lay(sampled(5, 0, 53, ('clav',), 600, 7000, .08)(m, d, v), organ(m, d, v) * .45)), .6, .12), .4)
    S['candy'] = fillers(k, back(lambda: REC[1].vinyl(('strings', 'brass'), False)[:N(.6)], k.t(2)), lambda: cc0('vinyl_rewind', 0), tomfill(k))
    k.mid = {'bass A': (A, 31), 'bass B': (B, 31), 'hook B': (hb, 55)}; k.gr = DIS; return S
K = SK('4', 'Kulta', 'KULTA', 'Main Room Tech House', 129, 'Fm', 29, .06)
@K
def _(k):
    """Gold. The bassline is the hook and it knows it."""
    A = "0! - . 0' . . 12' 0 . 0' . 3 - 2' . 0' 0! - . 0' . . 12' 0 . 0' . 7 - 6' . 5' 0! - . 0' . . 12' 0 . 0' . 3 - 2' . 0' -2! - . -2' . . 10' -2 . -4' . -4 - 3' . -2'"
    B = "0! . 0' 0' . . 0! . . 0' . 0 . 3' . 5' 0! . 0' 0' . . 0! . . 12' . 10 . 7' . 3' 0! . 0' 0' . . 0! . . 0' . 0 . 3' . 5' 6! . 6' 6' . . 5! . . 3' . 0 . -2' . -1'"
    S = dict(kick=k.drums((lambda v: kick3(29, .36, 1.1, 2.6, 1.25, .24, .3), 'x...', 1., 0), human=0)); S['bass A'] = k.duck(k.play(A, 29, lambda m, d, v: talkbass(m, d, v, 'wao' if d > .15 else 'ea', 1.5)), .5, .3); S['bass B'] = k.duck(k.play(B, 29, lambda m, d, v: millbass(m, d, min(1., v * 1.1))), .5, .3)
    S['clap'] = cverb(k.drums((lambda v: CL(v, 1), '....x.......x...', 1., 0, '....x.......xoxx')), .5, .12); S['hats'] = k.drums((OH, '..x.', 1., 0), (H, '-.oo-.oo-.oo-.oo', .5, .2), (SH_, 'x-o-x-o-x-o-x-o-', .5, -.3))
    S['tops'] = k.tops(AFR, dict(hats_(g=.55), k=(R(64, 0, .2), .5, 0))); S['perc'] = cverb(k.drums((R(56, -2, .3, 2.2, .15, 300), 'x.....x...x.....', .5, .3), (R(39, 4, .6, 2.), '.......-......o.......-....o..o.', .4, -.4), (R(76, 2, .5), '...x..x....x..x.', .4, .4)), .5, .12)
    S['crate'] = k.duck(cverb(k.flip(5, [(4, 2, 0, 0, .9), (12, 1.6, 2.5, 0, .8), (15, 1, 3., 0, .7), (20, 2, 0, 0, .9), (27, 1.6, 2.5, 0, .8), (30, 2, 3., 0, 1.)], ('clav', 'brass')), .8, .14), .45)
    ha = "0/3/7! . . 0/3/7' . . 0/3/7 . . 0/3/7' . . -2/2/5! . 0/3/7' . 0/3/7! . . 0/3/7' . . 0/3/7 . . 3/7/10' . . 5/8/12! . 3/7/10' ."; S['hook A'] = k.duck(cverb(cecho(k.play(ha, 53, lambda m, d, v: lay(stabb(m, d, v) * .8, organ(m, d, v) * .4)), k.t(.75), .35, 4, .16), .8, .14), .5)
    hb = "12! . . 12' . 10 . 12' . . 15 . 12' . 10' . 12! . . 12' . 10 . 7' . . 5 . 7' . 3' ."; S['hook B'] = k.duck(cverb(k.play(hb, 53, lambda m, d, v: lay(sampled(5, 0, 65, ('brass',), 700, 7000, .1)(m, d, v), st(donk(m - 12, d, v)) * .6)), .7, .14), .45)
    S['candy'] = fillers(k, back(lambda: stabb(53, .4, 1.), k.t(2)), lambda: zap(77), tomfill(k, (50, 50, 48, 47, 45, 43)))
    k.mid = {'bass A': (A, 29), 'bass B': (B, 29), 'hook A': (ha, 53), 'hook B': (hb, 53)}; k.gr = AFR; return S
K = SK('5', 'Vene', 'KULTA', 'Organ And Tabla House', 127, 'Gm', 31, .12)
@K
def _(k):
    """The boat that wanted to go to war: a church piano, a rolling organ bass, and tabla."""
    a_ = "0! . . 0' 0 . . 12' . 0 . . 10' . 12' ."; z_ = "0! . . 0' 0 . . 12' . 0 . . 7' . 0' {}"
    A = ' '.join(tr(a_, q) + ' ' + tr(z_.format("0'"), q)[:-len(tr("0'", q))] + n for q, n in ((0, "-2'"), (-4, "3'"), (5, "3'"), (-5, "-1'"))); B = ". . 0! 0' . . 0 . . . 0! 0' . 10' 12' . . . 5! 5' . . 5 . . . -5! -5' . -1' 2' -2'"
    S = dict(kick=k.drums((lambda v: kick3(31, .36, .95, 2., 1., .24), 'x...', 1., 0), human=0)); S['bass A'] = k.duck(k.play(A, 31, donk), .5, .3); S['bass B'] = k.duck(k.play(B, 31, lambda m, d, v: fingerbass(m, d, v, 35, 3.2, 1.2)), .5, .3)
    S['clap'] = cverb(k.drums((CL, '....x.......x...', 1., 0, '....x.......x.o.')), .6, .14); S['hats'] = k.drums((OH, '..x.', .9, 0), (SH_, 'x-oox-oox-oox-oo', .7, .2))
    tb = dict(t1=(TB('tabla_na', -2), .8, .3), t2=(TB('tabla_te1', 0), .8, -.3), t3=(TB('tabla_ghe3', -2), 1., 0), s=(TB('tabla_ke1', 0), .7, .3), k=(TB('tabla_ghe5', -2), .9, 0), d=(TB('tabla_te2', 3), .5, -.4), h=(TB('tabla_ke3', 4), .45, .4), p=(TB('tabla_tas1', 2), .5, 0), r=(TB('tabla_na_s', 3), .5, -.2), b=(TB('tabla_na_o', -2), .5, .2), o=(TB('tabla_re', 0), .5, .1))
    S['tops'] = k.tops(SONGO, tb); S['perc'] = cverb(k.drums((R(76, 5, .4), 'x..x...x..x.x...', .4, .4), (R(67, 0, .2, 1.4, .2), '..............x.......x.......x.', .3, -.5), (lambda v: conga(55, .3), '...o..o....o..oo', .6, 0)), .6, .14)
    S['crate'] = k.duck(hp(k.rex(2, ('piano', 'organ'), mask='xxxxxxx.', gate=.95), 160), .5, .35)
    ha = "12! . 7' 10 . 7' 12 . . 15' . 14 . 12' 10' . 12! . 7' 10 . 7' 12 . . 7' . 5 . 3' 2' . " * 3 + "14! . 7' 11 . 7' 14 . . 17' . 15 . 14' 11' . 14! . 7' 11 . 7' 14 . . 9' . 7 . 5' 2' ."; S['hook A'] = k.duck(cverb(k.play(ha, 55, lambda m, d, v: lay(organ(m, d, v), organ(m + 12, d, v) * .3, organ(m - 5, d, v) * .25)), .8, .16), .4)
    S['hook B'] = k.duck(cverb(cecho(k.flip(2, [(0, 3, 0, 0, 1.), (4, 2, 0, 0, .7), (7, 4, .75, 0, .9), (12, 3, 1.5, 0, 1.), (16, 3, 16, 0, 1.), (20, 2, 16, 0, .7), (23, 4, 24, 0, .9), (28, 3.5, 25.5, 0, 1.)], ('piano',)), k.t(.75), .3, 3, .14), .9, .14), .4)
    S['candy'] = fillers(k, back(lambda: REC[2].vinyl(('piano',), False)[:N(.6)], k.t(2)), lambda: cc0('tabla_tun1', -2), lambda: lay(*[np.concatenate([np.zeros((N(i * k.q * .5), 2)), cc0(('tabla_na', 'tabla_te1', 'tabla_ke1', 'tabla_ghe3')[i % 4], i * .4)]) for i in range(8)]))
    k.mid = {'bass A': (A, 31), 'bass B': (B, 31), 'hook A': (ha, 55)}; k.gr = SONGO; return S


# ================================================================== RAUTA, techno
def rmbl(k, root, drive=3., dark=130, t=1.1, pat_='x...'): return rumble(k.drums((lambda v: kick3(root, .3, 1., 2., .3, .2), pat_, 1., 0), human=0), root, k.bpm, k.n, drive, dark, t, .95, .62)
K = SK('6', 'Aura', 'RAUTA', 'Hard Groove', 138, 'Am', 33, .06)
@K
def _(k):
    """The plough: congas by a real pair of hands, one horn stab, and a bass that behaves like a drum."""
    A = ". 0' 0! . . 0' 0 . . 0' 0! . . 12' 0' . . 0' 0! . . 0' 0 . . 3' 0! . . -2' 0' ."; B = ". . 0! . 0' . 0! . . . 0! . 7' . 10! . . . 0! . 0' . 0! . . . 3! . 2' . -2! ."
    S = dict(kick=k.drums((lambda v: kick3(33, .32, 1.15, 3., 1.1, .2, .4), 'x...', 1., 0), human=0)); S['bass A'] = k.duck(k.play(A, 33, lambda m, d, v: lay(st(tom(m + 12, .22)) * .5, st(pluckbass(m, d, v)))), .65, .35); S['bass B'] = k.duck(k.play(B, 33, millbass), .6, .32)
    S['rumble'] = rmbl(k, 33, 3., 140, .9); S['clap'] = cverb(k.drums((TC, '....x.......x...', 1., 0, '....x.......x..x')), .5, .12); S['hats'] = k.drums((TO, '..x.', 1., 0), (TH, 'x-x-x-x-x-x-x-x-', .45, .2), (lambda v: ride(.4), '..x...x...x...x.', .4, -.1))
    S['tops'] = k.tops(CAL, dict(latin(3), d=(R(70, 0, .5, 1.6, .08, 3500), .5, .3)), tight_=.45); S['perc'] = cverb(k.drums((R(66, 0, .4, 2.2), '...x..x.....x...', .6, .3), (R(63, 5, .5, 2.), 'x.xx.x.xx.xx.x.x', .45, -.35), (R(56, 7, .4, 2.4, .1, 400), '..x..x..x..x..x.', .3, .5)), .5, .12)
    s_ = "0! . . 0' . . 0! . . 0' . . 0! . . ." ; ha = s_ + " " + "0! . . 0' . . 0! . . 3' . . 1! . . 0'"; stb = sampled(7, 28, 55, ('brass',), 400, 7000, .07, .3, 3.); S['hook A'] = k.duck(cverb(cecho(k.play(ha, 57, stb), k.t(.75), .4, 5, .22), 1., .16), .5)
    S['crate'] = k.duck(moving(k, cverb(k.flip(4, [(2, 1.5, 0, 0, .8), (5, 1.5, .75, 0, .8), (10, 1.5, 2.25, 0, .8), (13, 2, 2.75, 0, 1.)], ('piano',), bars=1), .8, .16), 700, 5500, 2, .3), .6)
    hb = "0! 0' . 0! . 0' 12 . 0! . 0' 10' . 7! . 0' " * 3 + "0! 0' . 0! . 0' 12 . 13! . 12' 10' . 7! . 6'"; S['hook B'] = k.duck(cverb(k.play(hb, 45, lambda m, d, v: stabb(m, min(d, .09), v)), .6, .12), .5); S['hook B'] = moving(k, S['hook B'], 900, 8000, 1, .3)
    S['candy'] = fillers(k, back(lambda: real(49, 1., -3), k.t(2)), lambda: real(66, 1., 0, .3, 2.6), tomfill(k, (62, 63, 62, 63, 64, 64)))
    k.mid = {'bass A': (A, 33), 'bass B': (B, 33), 'hook A': (ha, 57), 'hook B': (hb, 45)}; k.gr = CAL; return S
def forge(m, d, v):
    """A lead cast in three metals: a sampled horn section, a wide saw, and a fifth in the top."""
    a = aurora(m, d, v); b = sampled(6, 0, 65, ('horn', 'strings'), 900, 8000, .3, .1, 2.)(m, d, v); return lay(a, b * .5 * np.abs(a).max(), hoover(m, d, v) * .35)
K = SK('7', 'Ahjo', 'RAUTA', 'Peak Time Techno', 134, 'Fm', 29)
@K
def _(k):
    """The forge at midnight: a melody for eight thousand people and a chamber orchestra under it."""
    A = tr("0g . 0! 0' 0g . 0! 0' 0g . 0! 0' 0g . 0! 0'", 0, 0, -4, -4, 5, 5, 7, 7); B = tr(". . 0! . . 0' 0! . . . 0! . . 0' 12' .", *[0] * 7) + " . . 0! . . 0' 0! . . . -2! . 10' 7' 5' 3'"
    S = dict(kick=k.drums((lambda v: kick3(29, .38, 1.2, 3.2, 1.2, .25, .4), 'x...', 1., 0), human=0)); S['bass A'] = k.duck(k.play(A, 29, italo), .75, .4); S['bass B'] = k.duck(k.play(B, 29, millbass), .7, .4); S['rumble'] = rmbl(k, 29)
    S['clap'] = cverb(k.drums((TC, '....x.......x...', 1., 0, '....x.......x.xx')), 1.2, .18); S['hats'] = k.drums((TO, '..x.', 1., 0), (TH, 'o-o-o-o-o-o-o-o-', .45, .2), (lambda v: ride(.45), 'x...x...x...x...', .3, 0))
    S['tops'] = k.tops(SAM, dict(hats_(TH, TO, .5), k=(R(41, 5, .2, 2.), .4, 0)), tight_=.4); S['perc'] = cverb(k.drums((lambda v: rim(77), '...x..x....x..x.', .5, .4), (lambda v: tom(41, .35), '..............................xx', .8, -.2)), .9, .16)
    S['crate'] = k.duck(cverb(hp(k.rex(6, ('strings', 'cellos'), div=2., gate=1.), 140), 2.2, .25), .75, .55)
    ha = "0! - - 0 - - 7 - - 5 - - 3 - 2 - 0! - - 0 - - 8 - - 7 - - 5 - 3 - 0! - - 0 - - 7 - - 5 - - 3 - 2 - 3! - - 3 - - 2 - - 0 - - -2 - - - " + "0! - - 0 - - 7 - - 5 - - 3 - 2 - 0! - - 0 - - 12 - - 10 - - 8 - 7 - 7! - - 7 - - 5 - - 4 - - 5 - 7 - 8! - - 7 - - 5 - - 4 - - - 0 - 2 -"
    S['hook A'] = k.duck(cverb(cecho(k.play(ha, 65, forge, legato=.95), k.t(.75), .42, 6, .24), 2.2, .26), .55)
    hb = "0! . . 0' . . 1! . . 0' . . -2! . 0' . " * 3 + "0! . . 0' . . 1! . . 3' . . 1! . -2' ."; S['hook B'] = k.duck(cverb(cecho(k.play(hb, 53, lambda m, d, v: lay(hoover(m, d * 1.3, v), stabb(m, d, v) * .7)), k.t(.75), .35, 4, .18), 1.2, .2), .5)
    S['candy'] = fillers(k, back(lambda: aurora(65, .5, 1.), k.t(4)), lambda: real(47, 1., -5, .2, 2.4), tomfill(k, (43, 43, 41, 41, 41, 41)))
    k.mid = {'bass A': (A, 29), 'bass B': (B, 29), 'hook A': (ha, 65), 'hook B': (hb, 53)}; k.gr = SAM; return S
K = SK('8', 'Louhi', 'RAUTA', 'Hypnotic Techno', 136, 'Em', 28)
@K
def _(k):
    """The mistress of the North: a marimba bent out of shape, in fives against the four."""
    A = ". 0' 0 0' " * 32; B = "0! . . 0 . . 0! . . 0 . . 0! . 0' . " * 7 + "0! . . 0 . . 1! . . 1 . . -2! . -2' ."
    S = dict(kick=k.drums((lambda v: kick3(28, .4, 1.05, 2.6, .8, .27, .2), 'x...', 1., 0), human=0)); S['bass A'] = k.duck(k.play(A, 28, lambda m, d, v: tube(np.sin(2 * np.pi * hz(m) * T(d + .05)), 2.5) * aenv(d, .004, .2, .7, .05)), .8, .45); S['bass B'] = k.duck(k.play(B, 28, lambda m, d, v: millbass(m, d, v * .8)), .75, .4); S['rumble'] = rmbl(k, 28, 3.5, 115, 1.5)
    S['clap'] = cverb(k.drums((lambda v: norm(lay(real(37, 1., -3, .4, 2.6), TC(v) * .35)), '....x.......x...', 1., 0)), 1.6, .22); S['hats'] = k.drums((TH, '..x...x...x...x.', .8, 0), (TH, '-o--o--o--o--o--', .4, .3), (lambda v: ride(.5), '....x.......x...', .35, -.2))
    S['tops'] = k.tops(HIGH, dict(hats_(TH, TO, .45), t1=(R(77, -5, .4), .5, .4), t2=(R(77, -9, .4), .5, -.4), k=(R(64, -8, .1), .5, 0)), tight_=.4); S['perc'] = cverb(cecho(k.drums((TB('tabla_ghe5', -4), '...x............x..x....', .7, .3), (R(76, -7, .3, 2.4), '.......x.....x..', .4, -.4)), k.t(.75), .5, 6, .3), 1.8, .2)
    sq = [0, 7, 3, 10, 5]; ha = ' '.join(f"{sq[i % 5] + (12 if i % 15 == 14 else 0)}{'!' if i % 5 == 0 else chr(39)}" if i % 5 in (0, 1, 3) else '.' for i in range(128)); mar = lambda m, d, v: lay(sampled(8, 0, 64, ('marimba',), 300, 5000, .05, .35, 4.)(m, .16, v), st(ring_mod(m, v)) * .35); S['hook A'] = k.duck(cverb(cecho(k.play(ha, 52, mar), k.t(.75), .5, 7, .3), 1.8, .24), .45); S['hook A'] = moving(k, S['hook A'], 700, 6500, 1, .35)
    hb = "0! . . 0' . . . 1' . . 0! . . . . 3' " * 7 + "0! . . 0' . . . 1' . . 6! . . 5' . 3'"; S['hook B'] = k.duck(cverb(cecho(k.play(hb, 52, lambda m, d, v: steel2(m, d, v)), k.t(.75), .55, 8, .4), 2.4, .3), .45)
    S['crate'] = k.duck(cverb(moving(k, hp(k.rex(6, ('strings', 'horn'), pitch=-1, div=4., gate=1., beats=16), 200), 350, 2600, 1, .3), 3., .35), .7, .55); S['candy'] = fillers(k, back(lambda: REC[8].vinyl(('marimba',), False)[:N(.7)], k.t(4)), lambda: cc0('ambi_swoosh', -5), lambda: cc0('perc_impact1', -4))
    k.mid = {'bass B': (B, 28), 'hook A': (ha, 52), 'hook B': (hb, 52)}; k.gr = HIGH; return S
def ring_mod(m, v): t = T(.2); f = hz(m); return np.sin(2 * np.pi * f * t) * np.sin(2 * np.pi * f * 2.01 * t + 2 * v * np.sin(2 * np.pi * f * 3 * t)) * np.exp(-t / .05)
def steel2(m, d, v): r = .3; t = T(d + r); y = np.stack([fm(np.full(len(t), hz(m) * (1 + .002 * s)), 2., .6 + 3.2 * v * np.exp(-t / .07), None, .25) for s in (1, -1)], 1); return norm(ladder2(sat(norm(y), 2.5), 500 + 5000 * v * np.exp(-t / .12), .3)) * aenv(d, .001, .14, .3, r)[:, None] * (.45 + .55 * v)
def ladder2(y, c, r): return np.stack([ladder(y[:, k], c, r, 1.5) for k in (0, 1)], 1)
K = SK('9', 'Kyy', 'RAUTA', 'Acid Techno', 140, 'Gm', 31)
@K
def _(k):
    """The field of vipers. The machine hisses, and somebody brought a rave piano."""
    A = ". . 0! 0' " * 24 + ". . -4! -4' " * 4 + ". . -5! -5' " * 4; B = tr("0! . 0' 0! . 0' 0! . 0' 0! . 0' 0! . 12' 10'", 0, 0) + " -4! . -4' -4! . -4' -4! . -4' -4! . -4' -4! . 8' 7' -5! . -5' -5! . -5' -5! . -5' -5! . -5' -5! . 7' 5'"
    S = dict(kick=k.drums((lambda v: kick3(31, .34, 1.2, 3.4, 1.2, .21, .5), 'x...', 1., 0), human=0)); S['bass A'] = k.duck(k.play(A, 31, italo), .7, .38); S['bass B'] = k.duck(k.play(B, 31, roller), .75, .38); S['rumble'] = rmbl(k, 31, 3., 130, .9)
    S['clap'] = cverb(k.drums((TC, '....x.......x...', 1., 0, '....x..o....x.xx')), .7, .14); S['hats'] = k.drums((TO, '..x.', 1., 0), (TH, 'o-o-o-o-o-o-o-oo', .5, .2), (lambda v: ride(.4), 'x.x.x.x.x.x.x.x.', .28, 0))
    S['tops'] = k.tops('drummer1/session3/16', dict(hats_(TH, TO, .5), k=(R(45, 0, .3, 2.), .4, 0)), tight_=.4); S['perc'] = cverb(k.drums((R(56, 9, .4, 2.6, .08, 400), 'x..x..x...x.x...', .4, .35), (lambda v: rim(83), '..x..x.x..x..x.x', .35, -.4)), .5, .12)
    ha = "0! 0' 12~ 0' . 3! 0' 12~ 10 0' . 0! 13~ 12 . 0' 0! 0' 12~ 0' . 5! 3~ 0' 0! . 10~ 12! . 0' 3~ 5"; op = .5 - .5 * np.cos(2 * np.pi * np.arange(k.n) / k.n); S['hook A'] = k.duck(cverb(cecho(st(acid(ha, 43, k.bpm, k.n, 190, 2800, .94, 5., .1 + .9 * op)), k.t(.75), .35, 4, .16), .8, .14), .4)
    C = [(55, 58, 62, 65), (55, 58, 62, 65), (51, 55, 58, 62), (50, 54, 57, 62)]; hb = ' '.join('/'.join(str(x - 55) for x in c) + "! . . " + '/'.join(str(x - 55) for x in c) + "' . . " + '/'.join(str(x - 55) for x in c) + "! . . " + '/'.join(str(x - 55) for x in c) + "' . . " + '/'.join(str(x - 55) for x in c) + "! . " + '/'.join(str(x - 55) for x in c) + "' ." for c in C)
    pno = sampled(2, 0, 55, ('piano',), 1200, 9000, .2, .05, 1.8); S['hook B'] = k.duck(cverb(cecho(k.play(hb, 67, lambda m, d, v: lay(aurora(m, d * .8, v) * .6, piano1(m, d, v))), k.t(.75), .35, 4, .18), 1.4, .2), .5)
    S['crate'] = k.duck(cverb(moving(k, k.flip(7, [(0, 3, 0, 0, 1.), (6, 1.5, .5, 0, .7), (19, 2, 7.25, 0, .9), (22, 4, 7.5, 0, 1.)], ('brass', 'strings')), 500, 6000, 2, .3), 1., .18), .55); S['candy'] = fillers(k, back(lambda: hoover(55, .5, 1.), k.t(4)), lambda: squeal(86, .7), tomfill(k, (50, 48, 47, 45, 43, 41)))
    k.mid = {'bass A': (A, 31), 'bass B': (B, 31), 'hook A': (ha, 43), 'hook B': (hb, 67)}; k.gr = 'drummer1/session3/16'; return S
def piano1(m, d, v):
    x = played([(0, d * 2 + .1, m, 70 + int(50 * v))], 1, 120, tail=.2); a = np.argmax(np.abs(x).max(1) > .02 * np.abs(x).max()); x = x[a:a + N(d + .15)]; return sat(norm(hp(peakeq(x, 2200, 4, .7), 150)), 2.2) * ar(len(x), .0008, .1)[:, None] * (.4 + .6 * v)
K = SK('10', 'Hiisi', 'RAUTA', 'Hard Techno', 150, 'Fm', 29)
@K
def _(k):
    """The demon's elk, at a hundred and fifty. The kick has been through the fire three times."""
    A = ". . 0! . " * 24 + ". . 3! . " * 4 + ". . -2! . " * 4; B = ". 0' 0! 0' " * 24 + ". 1' 1! 1' " * 4 + ". -2' -2! -2' " * 4
    S = dict(kick=k.drums((lambda v: hardkick(29, .36, 6.5, 1., .24), 'x...', 1., 0), human=0)); S['bass A'] = k.duck(k.play(A, 29, lambda m, d, v: norm(tube(roller(m, d * 1.5, v), 4.)) * (.5 + .5 * v)), .6, .35); S['bass B'] = k.duck(k.play(B, 29, lambda m, d, v: millbass(m, d, v)), .7, .4); S['rumble'] = rmbl(k, 29, 5., 170, .7)
    S['clap'] = cverb(k.drums((lambda v: norm(sat(TC(v), 3.)), '....x.......x...', 1., 0, '....x.......xxxx')), .8, .16); S['hats'] = k.drums((TO, '..x.', 1., 0), (TH, 'x-x-x-x-x-x-x-x-', .5, .2), (lambda v: ride(.35), 'x.x.x.x.x.x.x.x.', .3, 0))
    S['tops'] = k.tops(HIGH, dict(hats_(TH, TO, .5), k=(R(45, -3, .3, 3.), .5, 0)), tight_=.35); S['perc'] = cverb(k.drums((lambda v: norm(sat(metal(900, .12, .08, 30, 5., 2, 1.), 3.)), '...x..x....x..x.', .5, .3), (R(56, -5, .5, 4., .12, 300), '.......x.......x', .5, -.4)), .8, .16)
    ha = "0! - . 0' 0! - . 3' 2! - . 0' -2 - . . 0! - . 0' 0! - . 7' 6! - . 5' 3 - 2' ."; S['hook A'] = k.duck(cverb(clip(norm(k.play(ha, 53, lambda m, d, v: hoover(m, d, v))), 1.3), 1., .18), .55)
    hb = "0! 0' 0' 12! 0' 0' 12! 0' 0! 0' 0' 13! 0' 12! 0' 10' " * 3 + "0! 0' 0' 12! 0' 0' 12! 0' 6! 5' 3' 5! 3' 1! 0' -2'"; S['hook B'] = k.duck(cverb(k.play(hb, 53, lambda m, d, v: sat(stabb(m, min(d, .07), v), 3.)), .5, .12), .5); S['hook B'] = moving(k, S['hook B'], 1200, 9000, 2, .4)
    S['crate'] = k.duck(cverb(k.flip(7, [(0, 6, 0, -2, 1.), (24, 3, 7.5, -2, .8), (28, 3, 28, -2, .9)], ('brass', 'strings'), bars=4), 1.6, .25), .6); S['candy'] = fillers(k, back(lambda: hoover(53, .5, 1.), k.t(4)), lambda: norm(sat(cc0('perc_impact2', -3), 3.)), tomfill(k, (45, 45, 43, 43, 41, 41)))
    k.mid = {'bass A': (A, 29), 'bass B': (B, 29), 'hook A': (ha, 53), 'hook B': (hb, 53)}; k.gr = HIGH; return S


# ------------------------------------------------------------------ the desk: a loud one
LV = dict(kick=0., bass=-3., rumble=-7., clap=-7.5, hats=-11., tops=-10.5, perc=-11.5, crate=-10., hook=-6.5, candy=-14.)
HOT = dict(kick=-6., bass=-7.5, rumble=-9., clap=-8., hats=-10., tops=-9., perc=-9.5, crate=-8., hook=-7., candy=-10.)      # loudest 0.4 s, in LUFS, of a stem as it is printed
PUSH = dict(kick=4., bass=7., rumble=7., clap=5., hats=6., tops=6., perc=6., crate=9., hook=9., candy=5.)
from scipy.ndimage import maximum_filter1d, uniform_filter1d
def catch(y, release=.06, W=.0016, loop=True):
    """A limiter that cannot overshoot: it knows the highest peak in the next and the last 1.6 ms, and its gain is an average of values that are all low enough."""
    m = np.maximum(np.abs(y).max(1), 1.); k = min(N(.3), len(m)) if loop else 0; e = env(np.concatenate([m[-k:], m]) if k else m, 1e-9, release)[k:]; w = N(W); q = 'wrap' if loop else 'nearest'; e = uniform_filter1d(maximum_filter1d(e, 2 * w + 1, mode=q), 2 * w + 1, mode=q); return y / e[:, None]
def soft(y, knee, room): a = np.abs(y); return np.where(a < knee, y, np.sign(y) * (knee + room * np.tanh((a - knee) / room)))
def hot(x, target, push=6., ceil=.955, loop=True):
    """Loud, not broken: a soft knee and a look-ahead limiter take off at most `push` dB of peak, and stop there."""
    x = st(x); x = x * ceil / (np.abs(x).max() + 1e-12); g = np.clip(target - lloud(x), 0, push)
    return x if g < .2 else catch(soft(x * 10 ** (g / 20) / ceil, .7, 1.), .08, loop=loop) * ceil
def desk(k, S):
    o = {}
    for n, x in S.items():
        c = n.split(' ')[0]; x = st(x); x = x if c in ('kick', 'bass', 'rumble') else circ(lambda z: hp(z, dict(hats=350, clap=140, tops=110).get(c, 120), 2), x, .5)
        if c in ('kick', 'bass', 'rumble'): x = monolow(x, 200)
        if c in ('kick', 'rumble'): x = st(x.mean(1))
        x = narrow(x, .7); x = tame(x, dict(kick=9, bass=10, rumble=8, candy=16).get(c, 13)); o[n] = level(monolow(x - x.mean(0), 120), LV[c] + k.trim.get(n, 0))
    return o
def mixdown(k, o, names, lufs=None, bal=.55): y = sum(o[n] for n in names if n in o); y = gluebus(norm(y), 2.); y = balance(y, bal, 4.) if bal else y; return limit2(norm(y), lufs or k.lufs)
def limit2(x, target, ceil=.955, loop=True):
    x = norm(x)
    for _ in range(4):
        x = catch(soft(x * 10 ** ((target - loud(x)) / 20), .75, .8), .05, loop=loop)
        if abs(loud(x) - target) < .25: break
    return x * ceil
DRUMS = ('kick', 'clap', 'hats', 'tops', 'perc')
def mixes(k, o): return {'Drop A': DRUMS + ('rumble', 'bass A', 'crate', 'hook A', 'candy'), 'Drop B': DRUMS + ('rumble', 'bass B', 'hook B', 'candy'), 'Drums': DRUMS}
TRIM = {'Louhi': {'bass A': -2., 'rumble': -1.5}, 'Jousi': {'bass A': -1.}}
for k in KITS: k.trim = TRIM.get(k.name, {}); k.lufs = -7.2 if k.city == 'KULTA' else -6.8 if k.bpm < 145 else -6.2
