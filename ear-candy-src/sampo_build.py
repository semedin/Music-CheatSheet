"""Render the pack: python sampo_build.py OUT [part of a name, ...]. Needs fluidsynth, fluid-soundfont-gm and sonic-pi-samples (apt). Every file has its own seed."""
import sys, re, zlib
from multiprocessing import Pool
from sampo_fx import *
from hxb_kits import seq
from build import write24 as raw24, tag, Job
OUTD = 'Sampo'; SIDE = dict(KULTA='1 Kulta (Gold) - Tech House', RAUTA='2 Rauta (Iron) - Techno'); LONG = {k.name: f"1 Kits/{SIDE[k.city]}/{int(k.time):02d} {k.name} - {k.style} {k.key} {k.bpm}bpm" for k in KITS}; MONO = ('kick', 'bass', 'rumble'); ROOT = dict(E=52, F=53, G=55, A=57)
def bars(b): return f"{b / 4:g} Bar{'s' if b > 4 else ''}"
def path(s): f, n, kind, key, bpm, beats = s[:6]; b = '' if not beats or 'Bar' in n or 'Beat' in n or n.startswith(REC_T) else ' ' + bars(beats); return f + '/' + ' '.join((n + (' ' + key if key else '') + b + (f' {bpm}bpm' if bpm else '')).split()) + '.wav'
REC_T = tuple(r.title for r in REC.values())
def expect(bpm, beats): return int(round(beats * 60 / bpm * OUT))
def true_peak(y): return np.abs(resample_poly(y, 4, 1, axis=0)).max()
def write(p, y, kind, key, bpm, beats):
    """24 bit, at most -0.3 dB true peak, with tempo and root note inside the file."""
    y = y * min(1., .966 / true_peak(y)); raw24(p, y); q = re.match(r'([EFGA])(1)?', key or ''); n = None if not q else KEYS[q[1]] if q[2] or 'Bass' in p else ROOT[q[1]]
    if n is not None or bpm: tag(p, n, Job('', 0, dict(kind='loop' if kind == 'loop' else 'shot', bpm=bpm), beats, None, None, 0))
def spread(x, mono): x = st(x); return x[:, :1] if mono else x
def buildup(k, o):
    """Eight bars from the breakdown to the drop: the band behind a filter that opens, a roll, a riser, and a beat of nothing."""
    n = k.n; u = climb(n); src = o['crate'] * 1.4 + o['hook A'] * .8 + o['hook B'] * (.5 * np.clip(u * 2 - 1, 0, 1))[:, None]; y = circ_l(src, 260 + 11000 * u ** 2.2, .3) * np.abs(src).max(); y = y + hp(o['tops'] + o['hats'], 200) * (.2 + .8 * u)[:, None] * .7; beats = k.bars * 4
    sn = SN if k.city == 'KULTA' else SNT; r = build(beats, k.bpm, sn, ((.5, 4), (.75, 2), (.9, 1), (2, .5)), 5, .5)(); r = fit(r, n); f_ = hz(k.root + 12 + 24 * u ** 1.8); s = np.stack([ladder(saw(f_ * (1 + .006 * c)) + .6 * saw(f_ * 1.5), 300 + 8000 * u ** 2, .3, 1.5) for c in (1, -1)], 1); y = norm(y) * .8 + level(r * (u ** .8)[:, None], -14) / 1.2 + norm(s) * (.35 * u ** 1.6)[:, None]
    y = verb(y, 2.2, .2, .4, 1.6)[:n]; stop = N((beats - 1) * k.b); g = np.ones(n); g[stop:] = np.maximum(.0, np.exp(-np.arange(n - stop) / SR / .06)); y = norm(sat(norm(y), 1.6)) * (g * (.35 + .65 * u))[:, None]; fl = fit(tomfill(k, (48, 47, 45, 43), (0, 1, 2, 3))(), n - stop); y[stop:] += norm(fl) * .55; return limit2(y * ar(n, .01, .003)[:, None], -9., loop=False)
def kit(k, d):
    S = seq(k); o = desk(k, S); F = f'{d}/{LONG[k.name]}'; os.makedirs(F + '/MIDI', exist_ok=True); t = f'{k.key} {k.bpm}bpm'; bt = k.bars * 4; fad = []
    for n, x in o.items():
        c = n.split()[0]; y = hot(x, HOT[c], PUSH[c]); nm = ' '.join(w.title() if len(w) > 1 else w for w in n.split()); z = spread(out(y), c in MONO); z = z * min(1., .966 / true_peak(z)); write(f"{F}/{k.name} {nm} {t}.wav", z, 'loop', k.key, k.bpm, bt); fad.append((nm, lloud(x) - lloud(resample_poly(st(z), 2, 1, axis=0))))
    top = max(v for _, v in fad)
    for m, ns_ in mixes(k, o).items(): write(f'{F}/{k.name} {m} {t}.wav', out(mixdown(k, o, ns_, k.lufs + (-.8 if m == 'Drums' else 0))), 'loop', k.key if m != 'Drums' else '', k.bpm, bt)
    write(f'{F}/{k.name} Build {t}.wav', out(buildup(k, o), circular=False), 'to', k.key, k.bpm, bt)
    for a, (s, r) in k.mid.items(): nm = ' '.join(w.title() if len(w) > 1 else w for w in a.split()); midi(f'{F}/MIDI/{k.name} {nm} {t}.mid', [(a, notes(s, r, k.steps))], k.bpm, beats=bt)
    midi(f'{F}/MIDI/{k.name} Live Drummer {k.bpm}bpm.mid', [('drums', groove_notes(k.gr, .55, k.bpm))], k.bpm, beats=8)
    open(f'{F}/{k.name} Fader Chart.txt', 'w').write(f'{k.name}: every stem is printed loud. To get the balance of the Drops, set the faders like this.\n\n' + ''.join(f'{a:10s} {v - top:6.1f} dB\n' for a, v in fad)); return k.name
def finish_(x, kind, lufs, push):
    x = st(x); x = x - x.mean(0) if kind == 'loop' else hp(x, 20, 1)
    if kind in ('shot', 'from', 'swell'):
        x = norm(x); e = np.abs(x).max(1); q = np.where(e > 10 ** (-54 / 20))[0]; h = np.where(e > .02)[0][0]; a = 0 if kind != 'shot' else max(0, h - N(.001)); x = x[a:q[-1] + 1].copy()
        if a: x[:N(.0005)] *= np.linspace(0, 1, N(.0005))[:, None]
        if kind != 'swell': m = min(len(x), N(.012)); x[-m:] *= np.linspace(1, 0, m)[:, None]
    x = hot(tame(norm(x), 14), lufs, push, loop=kind == 'loop'); return x if kind == 'loop' else x * ar(len(x), .0001, .003)[:, None]
def shot(s, d):
    f, n, kind, key, bpm, beats, fn, lufs, push, mid = s; dsp.reseed(zlib.crc32((f + n + key).encode())); x = finish_(fn(), kind, lufs, push); y = out(x, circular=kind == 'loop'); p = f'{d}/{path(s)}'; os.makedirs(os.path.dirname(p), exist_ok=True)
    if kind in ('loop', 'to') and beats: assert len(y) == expect(bpm, beats), (n, len(y), expect(bpm, beats))
    y = spread(y, 'Bass Notes' in f or f == B_ and n.split(' - ')[0] not in ('Tuonen Tytti',) or 'Kicks' in f); write(p, y, kind, key, bpm, beats if kind != 'shot' else 0)
    if mid: os.makedirs(f'{d}/{f}/MIDI', exist_ok=True); q = f'{d}/{f}/MIDI/{os.path.basename(p)[:-4]}.mid'; midi(q, [('bass', notes(mid[1], mid[2], int(beats * 4)))] if mid[0] == 'bass' else [('drums', groove_notes(mid[1], mid[2], bpm))], bpm, beats=beats)
    return path(s)
def do(a):
    i, d = a
    try: return kit(KITS[i], d) if i < len(KITS) else shot(SH[i - len(KITS)], d)
    except BaseException as e: import traceback; q = traceback.extract_tb(e.__traceback__); return 'ERR ' + repr(e)[:200] + ' ' + '; '.join(f'{x.name}:{x.lineno}' for x in q[-4:]) + ' ' + (KITS[i].name if i < len(KITS) else SH[i - len(KITS)][1])
if __name__ == '__main__':
    d = sys.argv[1]; want = sys.argv[2:]; al = [LONG[k.name] for k in KITS] + [path(s) for s in SH]; assert len(set(al)) == len(al), [a for a in al if al.count(a) > 1]; T_ = [i for i, a in enumerate(al) if not want or any(w in a for w in want)]
    with Pool(4) as p:
        for r in p.imap_unordered(do, [(i, d) for i in T_]):
            if r.startswith('ERR'): print(r, flush=True)
    print(len(T_), 'done')
