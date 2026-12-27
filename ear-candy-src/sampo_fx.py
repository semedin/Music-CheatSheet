"""SAMPO, salt and storm: ear candy cut out of the records, and effects made by a mill, a turntable and a drummer."""
from sampo_more import *
from elements import grind, rubble, thunder
def snip(no, only, beat, d, lead=0.): r = REC[no]; a = N(beat * 60 / r.bpm + lead); x = r.vinyl(only, False); return np.concatenate([x, x])[a:a + N(d)].copy()
def play_at(x, pos):
    """A record under a hand: pos is the place of the needle, in seconds, for every sample. Speed gives the treble its friction."""
    i = np.clip(pos * SR, 0, len(x) - 2); j = i.astype(int); w = (i - j)[:, None]; y = x[j] * (1 - w) + x[j + 1] * w; v = np.abs(np.gradient(pos) * SR); g = np.clip(v * 3.5, 0, 1); return y * g[:, None] + .02 * bp(ns(len(pos) / SR + .001)[:len(pos)], 800, 7000, 1) * np.clip(v, 0, 2)[:, None]
def curve(d, *p, soft=.008): t = T(d); y = np.interp(t, [a for a, _ in p], [b for _, b in p]); k = N(soft) | 1; w = np.hanning(k); return np.convolve(np.pad(y, k // 2, 'edge'), w / w.sum(), 'valid')[:len(t)]
def tail(x, d): x = st(x); return np.concatenate([x, np.zeros((N(d), 2))])
SC = {'E': 4, 'F': 5, 'G': 7, 'A': 9}
def near(ky, base): return (SC[ky] - base + 6) % 12 - 6
def dub(x, t, fb=.62, n=9, w=.6, rt=2.4, rw=.25): return verb(echo(tail(x, n * t * .7), t, fb, n, w, 380, 3800, True, 1.4), rt, rw, .45, 1.6)

# ---- 7 Suola: ear candy
for ky, no, on, bt, base, nm in (('A', 1, ('brass', 'strings'), 0, 57, 'Disco Brass'), ('G', 7, ('brass',), 28, 55, 'Thriller Brass'), ('E', 3, ('rhodes',), .5, 52, 'Rhodes'), ('F', 5, ('brass',), 0, 53, 'Synth Brass'), ('G', 2, ('piano',), 0, 55, 'Gospel Piano'), ('F', 6, ('strings', 'horn'), 1., 53, 'Orchestra')):
    reg(S__ + '/Dub Throws', f'Kaiku - {nm} Thrown Into Echo', lambda no=no, on=on, bt=bt, ky=ky, base=base: hp(dub(sat(norm(semis2(snip(no, on, bt, .3), near(ky, base)) * 1.), 2.) * ar(N(.3) and len(semis2(snip(no, on, bt, .3), near(ky, base))), .001, .05)[:, None], .352), 140), 'shot', ky + 'm', lufs=-8., push=8.)
def scr(no, on, bt, pts, d, rv=.12): return lambda: verb(sat(norm(play_at(snip(no, on, bt, 2.), curve(d, *pts))), 2.2), .7, rv, .4, .9)
for nm, no, on, bt, pts, d in (('Baby Scratch', 1, ('brass',), 0, [(0, 0), (.11, .16), (.23, .01), (.34, .17), (.46, .0), (.52, .1)], .54), ('Chirps', 5, ('brass',), 0, [(0, 0), (.06, .11), (.12, 0), (.23, 0), (.29, .11), (.35, 0), (.47, 0), (.53, .12), (.59, 0), (.65, .12), (.71, 0)], .74), ('Tear And Let Go', 7, ('brass',), 0, [(0, .0), (.1, .08), (.16, .09), (.26, .2), (.38, .0), (.95, .6)], .95), ('Drag Back', 1, ('strings', 'brass'), 0, [(0, .5), (.18, .55), (.7, 0.)], .72), ('Drum Scratch', 4, ('perc',), 0, [(0, 0), (.08, .12), (.17, 0), (.25, .13), (.34, .02), (.42, .14), (.47, .05), (.52, .15), (.57, .03), (.62, .16), (.7, .0)], .72), ('Scribble', 2, ('piano',), 0, [(i * .045, .07 * (i % 2)) for i in range(15)], .65)):
    reg(S__ + '/Scratches', f'Kynsi - {nm}', scr(no, on, bt, pts, d) if no != 4 else (lambda pts=pts, d=d: verb(sat(norm(play_at(REC[4].vinyl(('perc',), True)[:N(2.)], curve(d, *pts))), 2.2), .7, .12, .4, .9)), 'shot', lufs=-8., push=8.)
def stut(x, step, n, up=0., shrink=1., gate_=.8):
    y = []; s = step
    for i in range(n): c = semis2(x, up * i / max(1, n - 1))[:N(s * gate_)]; y.append(fit(c * ar(len(c), .0008, .006)[:, None] * (.55 + .45 * i / n), N(s))); s *= shrink
    return np.concatenate(y)
q8 = 60 / 128 / 4
for nm, ky, fn in (('Piano Climbs', 'G', lambda: stut(snip(2, ('piano',), 0, .5), q8 / 2, 16, 12)), ('Marimba Falls', 'E', lambda: stut(snip(8, ('marimba',), 0, .4), q8, 10, -12, .9)), ('Strings Shutter', 'F', lambda: stut(snip(6, ('strings',), 1, .5), q8 / 2, 24, 0, 1., .55))): reg(S__ + '/Stutters', f'Katko - {nm}', lambda fn=fn: verb(hp(sat(norm(fn()), 2.), 120), 1., .16, .4, 1.1), 'shot', ky + 'm', lufs=-8., push=7.)
def needle(): x = snip(1, None, 0, 1.4); t = T(1.4); y = play_at(x, np.cumsum(np.clip((t - .18) / .25, 0, 1)) / SR); return lay(lay(st(thud(80, .2)) * .8, crackle(1.4, 60, 1200, 9000) * .5), np.concatenate([np.zeros((N(.12), 2)), y])[:N(1.4)]) * line(1.4, (0, 1), (1.2, 1), (1.4, 0))[:, None]
def radio_(no, d, bt=0): return lambda: sat(norm(bp(snip(no, None, bt, d), 420, 3200, 3) + .03 * bp(ns(d), 900, 5000, 1)[:N(d)]), 3.) * line(d, (0, 0), (.03, 1), (d - .12, 1), (d, 0))[:, None]
for nm, fn in (('Needle Drop', needle), ('Rewind', lambda: play_at(snip(4, None, 0, 6.), curve(1.1, (0, 1.2), (.2, 1.6), (1.1, 0.), soft=.05) * 3.6)), ('Radio In The Next Room', radio_(4, 1.9)), ('Tape Stop Chord', lambda: verb(play_at(snip(2, ('piano', 'organ'), 0, 2.), np.cumsum(np.clip(1 - T(1.1) / 1., 0, 1) ** 1.3) / SR), 1., .14)), ('Tape Start Chord', lambda: verb(play_at(snip(1, ('strings', 'keys'), 0, 2.), np.cumsum(np.clip(T(.9) / .85, 0, 1) ** 1.6) / SR), .8, .12)), ('Dial Turning', lambda: np.concatenate([radio_(n, .28, b)() * .9 for n, b in ((7, 0), (3, 2), (1, 0), (5, 4), (4, 1))]))): reg(S__ + '/Turntable', f'Savikiekko - {nm}', fn, 'shot', lufs=-8.5, push=8.)
SCALE = (0, 3, 5, 7, 10, 12, 15, 17, 19, 22, 24)
def runs(prog, base, idx, step, d=.6, v=100, bend=1.): return played([(i * step * 2 * bend ** i, d * 2, base + SCALE[k], v - 4 * (i % 2)) for i, k in enumerate(idx)], prog, 120, tail=1.2)
for nm, ky, fn in (('Harp Run Up', 'E', lambda b: runs(46, b + 12, range(11), .045)), ('Harp Run Down', 'A', lambda b: runs(46, b + 12, range(10, -1, -1), .05)), ('Kalimba Sprinkle', 'F', lambda b: runs(108, b + 24, (0, 5, 3, 8, 6, 10), .088)), ('Marimba Tumble', 'E', lambda b: runs(12, b + 12, (8, 7, 5, 6, 3, 4, 1, 0), .058)), ('Glockenspiel Rain', 'A', lambda b: runs(9, b + 24, (5, 8, 6, 10, 7, 9, 5), .07)), ('Pizzicato Steps', 'G', lambda b: runs(45, b + 12, (0, 2, 3, 5, 7, 8), .088)), ('Koto Slide', 'F', lambda b: runs(107, b + 12, (4, 3, 5, 0), .1))):
    reg(S__ + '/Sprinkles', f'Suolasade - {nm}', lambda fn=fn, ky=ky: verb(echo(tail(sat(norm(hp(fn(48 + SC[ky]), 180)), 2.), 1.), .234, .45, 6, .35, 400, 6500), 1.8, .22, .35, 1.4), 'shot', ky + 'm', lufs=-9., push=8.)
def rollr(names, times_, pitch=0., up=0.): return lambda: verb(lay(*[np.concatenate([np.zeros((N(t), 2)), (real(n, .5 + .5 * i / len(times_), pitch + up * i / len(times_), .4, 2.) if isinstance(n, int) else cc0(n, pitch + up * i / len(times_)) * (.5 + .5 * i / len(times_)))]) for i, (n, t) in enumerate(zip((list(names) * 40), times_))]), .8, .12, .4, 1.)
ev = lambda n, s: [i * s for i in range(n)]
ac_ = lambda n, d, p: [d * (i / n) ** p for i in range(n)]
for nm, fn in (('Tabla Roll', rollr(('tabla_na', 'tabla_te1', 'tabla_ke1', 'tabla_ghe3'), ev(8, q8 / 2))), ('Tabla Answer', rollr(('tabla_ghe5', 'tabla_na', 'tabla_na', 'tabla_te1', 'tabla_ghe8', 'tabla_na_o'), [0, 3 * q8, 4 * q8, 5 * q8, 6 * q8, 7.5 * q8])), ('Timbale Flourish', rollr((65, 65, 66, 65, 66, 66), [0, q8 * .5, q8, q8 * 2, q8 * 3, q8 * 4])), ('Cowbell Ricochet', rollr((56,), ac_(12, .9, .6), 0, 7)), ('Conga Conversation', rollr((62, 63, 62, 64, 63, 64, 64), [0, q8, 1.5 * q8, 2 * q8, 3 * q8, 4.5 * q8, 6 * q8])), ('Woodblock Bounce', rollr((76, 77), ac_(14, .8, .55), 2, -6)), ('Bongo Sprint', rollr((60, 60, 61), ev(12, q8 / 2), 0, 3))): reg(S__ + '/Hand Drum Fills', f'Kampi - {nm}', fn, 'shot', lufs=-8., push=6.)
def gliss(ky, a, b, d, s): return lambda: _gl(KEYS[ky], a, b, d, s)
def _gl(r, a, b, d, s):
    n = N(d); t = T(d); f = hz(r + 12 + a + (b - a) * np.clip(t / (d * .7), 0, 1) ** 1.5); src = .6 * pulse(f, .32) + .7 * saw(f * 1.003); u = np.clip(t / d * 1.2, 0, 1) * (len(s) - 1); y = 0
    for j, (g, q) in enumerate(((1., 7), (.8, 9), (.35, 10))): y = y + g * svf(src, np.exp(np.interp(u, np.arange(len(s)), [np.log(VOW['ae' if c == 'A' else c][j]) for c in s])), q, 'bp')
    y = norm(tube(norm(y), 5.)) + .6 * np.sin(2 * np.pi * np.cumsum(f / 2) / SR); return verb(st(y * ar(n, .004, .05)), .5, .08)
for nm, ky, a, b, d, s in (('Question', 'F', 0, 7, .42, 'uwao'), ('Answer', 'F', 7, 0, .5, 'aow'), ('Yawn', 'G', 12, 0, .95, 'wAaou'), ('Growl Up', 'E', -5, 7, .75, 'uoaA')): reg(S__ + '/Bass Fills', f'Bassokieli - {nm}', gliss(ky, a, b, d, s), 'shot', ky, lufs=-7., push=8.)

# ---- 8 Myrsky: effects and fills
RI, DN, IM, FI, RV = (M + '/' + w for w in ('Risers', 'Downlifters', 'Impacts', 'Drum Fills And Builds', 'Reverses'))
def mill(ky, beats, bpm):
    """The mill starts to turn: stone on stone, a cog that ticks faster and faster, and the root note climbing two octaves out of the grinding."""
    def f():
        n = L_(beats, bpm); d = n / SR; u = climb(n); r = KEYS[ky] + 12; stone_ = fit(grind(d + .01, np.linspace(.25, 1.6, N(d + .01))), n) if True else 0; f_ = hz(r + 24 * u ** 1.7); s = np.stack([saw(f_ * (1 + .005 * c)) + saw(f_ * (1.5 + .004 * c)) * .6 for c in (1, -1)], 1); s = np.stack([ladder(s[:, c], 250 + 8500 * u ** 1.8, .35, 1.6) for c in (0, 1)], 1); y = norm(stone_) * (.4 * (1 - u) + .15)[:, None] + norm(s) * (.15 + .85 * u ** 1.3)[:, None] * .7
        t = 0.; c = []; b = 60 / bpm
        while t < d - .01: v = t / d; c.append((t, real(76, .6 + .4 * v, -6 + 12 * v, .5, 2.) * (.3 + .7 * v), .5)); t += b / (1 if v < .25 else 2 if v < .5 else 4 if v < .8 else 8)
        y = y + place(n, *c) + norm(hp(ns(d + .01)[:n], 3000, 1)) * (.35 * u ** 2.2)[:, None]; y = verb(y, 1.8, .18, .35, 1.6)[:n]; y = norm(sat(norm(y), 1.8)) * (.2 + .8 * u ** 1.1)[:, None]; return y * ar(n, .02, .003)[:, None]
    return f
for ky, bt, bpm in (('F', 64, 128), ('G', 32, 128), ('A', 32, 138), ('E', 16, 126), ('F', 16, 134), ('G', 8, 140)): reg(RI, f'Mylly - The Mill Speeds Up {int(bt / 4)} Bars', mill(ky, bt, bpm), 'to', ky + 'm', bpm, bt, -7., 6.)
def spin(no, on, ky, base, beats, bpm, gate_=None):
    """A record being brought up to speed by hand, with the filter opening; it reaches the right pitch exactly on the downbeat."""
    def f():
        n = L_(beats, bpm); u = climb(n); x = REC[no].vinyl(on, on is None); x = np.concatenate([x] * 3); sp = 2 ** (near(ky, base) / 12) * (.25 + .75 * u ** 1.4); y = play_at(x, np.cumsum(sp) / SR); y = circ_l(y, 350 + 11000 * u ** 2, .3); y = y * smooth(np.repeat([1. if i % 2 == 0 or n - i * N(15 / bpm) < 0 else .25 for i in range(beats * 4)], int(np.ceil(n / (beats * 4))))[:n], 3)[:, None] if gate_ else y; y = lay(norm(y), norm(bp(ns(n / SR + .01)[:n], 1500, 12000, 1)) * (.3 * u ** 2)[:, None]); return verb(y, 1.2, .14)[:n] * (.25 + .75 * u)[:, None] * ar(n, .01, .003)[:, None]
    return f
for no, on, ky, base, bt, bpm, g, nm in ((1, None, 'A', 57, 16, 128, 0, 'Whole Disco Band'), (6, ('strings', 'horn'), 'F', 53, 32, 134, 1, 'Orchestra In A Gate'), (2, ('piano', 'organ'), 'G', 55, 16, 126, 0, 'Gospel Piano'), (7, ('strings', 'brass'), 'G', 55, 8, 138, 1, 'Thriller'), (8, ('marimba', 'harp'), 'E', 52, 16, 136, 0, 'Marimba')): reg(RI, f'Kiihdytys - Record Spins Up {nm} {bt // 4} Bars', spin(no, on, ky, base, bt, bpm, g), 'to', ky + 'm', bpm, bt, -7.5, 7.)
def nrise(beats, bpm, p): 
    def f(): n = L_(beats, bpm); u = climb(n); x = ns(n / SR + .01)[:n]; y = np.stack([svf(x[:, c], 300 * 40 ** (u ** 1.1), 1.2 + 3 * u, 'bp') for c in (0, 1)], 1); g = smooth(np.interp(np.arange(n), np.arange(0, n, 1), pump_(n, bpm, p)), 3.); y = norm(y) * (g * (.12 + .88 * u ** 1.3))[:, None]; return verb(y, .9, .15)[:n] * ar(n, .01, .003)[:, None]
    return f
def pump_(n, bpm, p): t = np.arange(n) / SR; b = 60 / bpm * p; ph = (t % b) / b; return .15 + .85 * ph ** .7
for bt, bpm, p, nm in ((32, 128, 1., 'Pumping Air 8 Bars'), (16, 138, .5, 'Eighth Note Air 4 Bars'), (8, 128, .25, 'Sixteenth Air 2 Bars')): reg(RI, f'Puhuri - {nm}', nrise(bt, bpm, p), 'to', '', bpm, bt, -7.5, 6.)
def fall(kind, ky, beats, bpm):
    def f():
        n = L_(beats, bpm); u = climb(n); d = n / SR
        if kind == 'mill': y = norm(fit(grind(d + .01, np.linspace(1.8, .12, N(d + .01))), n)); f_ = np.full(n, hz(KEYS[ky] + 12)); s = ladder(saw(f_) + saw(f_ * 1.007) + .7 * saw(f_ * 1.498), 160 + 9000 * (1 - u) ** 3, .35, 1.6) * (.45 + .55 * np.abs(np.sin(np.pi * np.cumsum(.4 + 7 * (1 - u)) / SR))); y = y * .6 + norm(st(s)) * .6
        elif kind == 'record': x = np.concatenate([REC[1].vinyl(None, True)] * 2); y = play_at(x, np.cumsum((1 - u) ** 1.2 * 1.1) / SR); y = circ_l(y, 300 + 11000 * (1 - u) ** 2, .2)
        else: x = ns(d + .01)[:n]; y = norm(np.stack([svf(x[:, c], 9000 * (1 - u) ** 1.5 + 180, 1.4, 'bp') for c in (0, 1)], 1)); y = y + st(np.sin(2 * np.pi * np.cumsum(hz(KEYS[ky]) * (1 + 3 * np.exp(-u * 30))) / SR)) * .6 * (np.exp(-u * 5))[:, None]
        return verb(norm(y) * ((1 - u) ** .9)[:, None], 2.4, .25, .45, 1.8)
    return f
for k_, ky, bt, bpm, nm in (('mill', 'F', 16, 128, 'The Mill Runs Down'), ('mill', 'A', 8, 138, 'The Mill Runs Down'), ('record', 'A', 8, 128, 'Power Cut On A Disco Record'), ('noise', 'G', 16, 128, 'Long Exhale With Sub'), ('noise', 'E', 8, 136, 'Short Exhale With Sub'), ('noise', 'F', 4, 130, 'Quick Exhale')): reg(DN, f'Lasku - {nm} {bt} Beats', fall(k_, ky, bt, bpm), 'from', ky + ('m' if k_ != 'noise' else ''), bpm, bt, -7., 7.)
def impact(ky, d, layers, rv, t): return lambda: verb(sat(lay(st(sub_(KEYS[ky], d)) * .9, *[x() * g for x, g in layers]), 2.), t, rv, .5, 2.2)
def sub_(m, d): t = T(d); return np.sin(2 * np.pi * np.cumsum(hz(m) * (1 + 3.5 * np.exp(-t / .03) + .6 * np.exp(-t / .2))) / SR) * np.exp(-t / (d * .34)) * ar(len(t), .0005, .1)
for ky, nm, d, L, rv, t in (('F', 'Forge Door', 2.6, [(lambda: real(49, 1., -4, .1, 2., 2.5, 200), .5), (lambda: sat(metal(420, 1.2, .9, 30, 5., 2, 1.), 2.), .4), (lambda: st(kick3(29, .5, 1.2, 3.)), .9)], .25, 3.), ('G', 'Orchestra Hit', 2.2, [(lambda: semis2(snip(7, ('brass',), 28, 1.), near('G', 55)) , .8), (lambda: real(57, 1., -2, .1, 1.8, 2., 250), .4), (lambda: st(kick3(31, .4)), .8)], .25, 2.4), ('E', 'Timpani And Thunder', 3.2, [(lambda: played([(0, 3, 40, 124)], 47, 120)[N(.01):], .8), (lambda: fit(thunder(2.6, 2., 1.), N(2.6)), .5)], .3, 3.4), ('A', 'Dry And Short', .7, [(lambda: st(kick3(33, .4, 1.3, 4., 1.5)), 1.), (lambda: TC(1.), .5)], .1, .8), ('F', 'Glass And Iron', 2., [(lambda: fit(splinter(.9, 60, None, 2500, 12000), N(.9)), .5), (lambda: sat(metal(900, 1., .6, 30, 6., 3, 1.), 2.), .5), (lambda: st(kick3(29, .4, 1.2, 3.)), .8)], .22, 2.2), ('G', 'Millstone Lands', 2.8, [(lambda: st(fit(rubble(1.4, np.exp(-np.linspace(0, 5, 64)), 8), N(1.4))), .6), (lambda: st(thud(60, .5)), .9)], .28, 2.8)): reg(IM, f'Jyrahdys - {nm}', impact(ky, d, L, rv, t), 'shot', ky, lufs=-6., push=7.)
for ky, d in (('E', 3.), ('F', 1.6), ('G', 2.4), ('A', 1.1)): reg(IM, f"Syvyys - Sub Drop {'Long' if d > 2 else 'Short'}", lambda ky=ky, d=d: st(tube(np.sin(2 * np.pi * np.cumsum(hz(KEYS[ky]) * 2 ** (2.2 * np.exp(-T(d) / (d * .16)))) / SR) * np.exp(-np.clip(T(d) - d * .3, 0, None) / (d * .28)) * ar(N(d), .002, .1), 2.4)), 'shot', ky, lufs=-6.5, push=6.)
def build(beats, bpm, fn, plan, up=0., nois=.3):
    def f():
        n = L_(beats, bpm); q = 15 / bpm; L = beats * 4; ev_ = []; t = 0.
        while t < L - .01: v = t / L; dv = next(p for lim, p in plan if v < lim); ev_.append((t * q, fn(.35 + .65 * v) if not up else semis2(fn(.35 + .65 * v), up * v), .3 + .7 * v)); t += dv
        y = place(n, *ev_); u = climb(n); y = norm(y) + norm(hp(ns(n / SR + .01)[:n], 2500, 1)) * (nois * u ** 2)[:, None]; return verb(y, 1., .1)[:n] * ar(n, .0005, .003)[:, None]
    return f
SN = lambda v: norm(lay(real(40, v, 0, .4, 2.2, .2), clap(.18) * .5)); SNT = lambda v: norm(lay(TC(v), real(38, v, -2, .5, 3., .2) * .6))
for nm, bt, bpm, fn, pl, up in (('House Snare Build 8 Bars', 32, 128, SN, ((.5, 4), (.75, 2), (.9, 1), (2, .5)), 5), ('House Snare Build 4 Bars', 16, 126, SN, ((.5, 2), (.8, 1), (2, .5)), 5), ('Techno Clap Build 8 Bars', 32, 136, SNT, ((.25, 4), (.5, 2), (.88, 1), (2, .5)), 0), ('Techno Clap Build 2 Bars', 8, 140, SNT, ((.5, 1), (2, .5)), 7), ('Tom Build 4 Bars', 16, 134, lambda v: real(45, v, -3, .4, 2.6, .25), ((.5, 1.5), (2, .75)), 12), ('Cowbell Build 4 Bars', 16, 128, R(56, 0, .3, 2., .15, 250), ((.4, 3), (.7, 1.5), (2, .75)), 7)): reg(FI, f'Nousu - {nm}', build(bt, bpm, fn, pl, up), 'to', '', bpm, bt, -7.5, 6.)
def dfill(bpm, pat_, kitname, bt=4):
    def f():
        kt = dict(k=lambda v: real(36, v, -2, .4, 2.4), s=lambda v: real(38, v, 0, .4, 2.4), S=lambda v: real(40, v, -1, .4, 2.6), f=lambda v: real(43, v, -1, .3, 2.4), l=lambda v: real(45, v, -1, .3, 2.4), m=lambda v: real(47, v, 0, .3, 2.4), h=lambda v: real(50, v, 0, .3, 2.4), c=lambda v: CL(v), o=lambda v: OH(v), x=lambda v: TH(v), r=lambda v: real(37, v, 0, .5, 2.4), t=lambda v: real(65, v, 0, .4, 2.2), T=lambda v: real(66, v, 0, .4, 2.2), i=lambda v: norm(sat(metal(700 + 80 * dsp.rng.integers(4), .2, .15, 30, 5., 2, 1.), 3.)))
        n = L_(bt, bpm); toks_ = pat_.split(); q = bt * 60 / bpm / len(toks_); ev_ = []
        for i, tk_ in enumerate(toks_):
            for c in tk_:
                if c not in '.-': ev_.append((i * q + abs(dsp.rng.normal(0, .003)), kt[c](.6 + .4 * i / len(toks_) if i % 2 else .8 + .2 * i / len(toks_)), 1.))
        y = place(n, *ev_); y = sat(norm(y), 1.9); return verb(y, .7, .12, .4, 1.1)[:n] * ar(n, .0003, .004)[:, None]
    return f
for nm, bpm, p, bt in (('Tom Cascade', 128, 'ks s h h m m l l kf f h m l f kS S', 4), ('Ghosts And Accents', 126, 'k . s s . s k s . s s . ks . S S', 4), ('Flam Stop', 128, 'kS . . . kS . . . S S . . . . . .', 4), ('Timbale Break', 128, 't . t t . T t . t t T . T t T T', 4), ('Sixteenth Triplets', 130, 'k . . s . . h h h m m m l l l f f f S . . S . .', 4), ('Hard Groove Toms', 138, 'f . l f . m l . f m . h m l f f', 4), ('Clap And Tom', 134, 'c . . c . . c . f f l l m m c c', 4), ('Struck Iron', 140, 'i . i . . i i . i . . i i i i i', 4), ('Half Bar Toms', 128, 'h m l f S S f f', 2), ('Half Bar Snare Rush', 136, 's s s s S S S S S S S S', 2), ('One Beat Kick Trip', 138, 'k . k k k k', 1), ('Two Bar Soul Drummer', 125, 'k . s . . s k . . s k . s . . s k . s s h h m m l l f f S . S .', 8), ('Rim To Tom', 132, 'r . r r . r r . r h r m l l f S', 4)): reg(FI, f'Rummut - {nm} {bt} Beat{"s" if bt > 1 else ""}', dfill(bpm, p, 0, bt), 'to', '', bpm, bt, -7.5, 6.)
def rvs(fn, d): return lambda: swell(fn(), d) * ar(N(d), .02, .003)[:, None]
for ky, no, on, bt, base, d, nm in (('A', 1, ('brass', 'strings'), 0, 57, 1.875, 'Disco'), ('G', 2, ('piano',), 0, 55, .94, 'Piano'), ('E', 3, ('rhodes',), .5, 52, 1.9, 'Rhodes'), ('F', 6, ('strings', 'horn'), 1, 53, 3.58, 'Orchestra'), ('G', 7, ('brass',), 28, 55, .87, 'Thriller Brass'), ('F', 5, ('clav', 'brass'), 0, 53, .47, 'Clavinet')): reg(RV, f"Takaperin - {nm} Chord {'Long' if d > 1.5 else 'Short'}", rvs(lambda no=no, on=on, bt=bt, ky=ky, base=base: semis2(snip(no, on, bt, .7), near(ky, base)), d), 'swell', ky + 'm', lufs=-7.5, push=8.)
for nm, fn, d in (('Crash Long', lambda: real(49, 1., 0, .1, 1.6, 2.4, 300), 3.75), ('Crash Short', lambda: real(57, 1., 0, .1, 1.8, 1.2, 300), .94), ('Clap', lambda: CL(1.), .47), ('Timbales', lambda: real(65, 1., 0, .3, 2.2), .7)): reg(RV, f'Takaperin - {nm}', rvs(fn, d), 'swell', lufs=-8., push=7.)
