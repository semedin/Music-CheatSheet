"""Render the pack: python hxb_build.py OUT [part of a name, ...]. Every file is made from its own seed, so a second run gives the same files."""
import sys, os, re, zlib
from multiprocessing import Pool
from hxb_fx import *
from build import write24 as raw24, tag, Job
OUTD = 'Helsinki x Berlin'; LONG = {k.name: f"1 Night Line/{i + 1} {k.time} {k.name} - {k.style} {k.key} {k.bpm}bpm" for i, k in enumerate(KITS)}
MONO = ('kick', 'bass', 'rumble')
def bars(beats): return f"{beats // 4} Bar{'s' if beats > 4 else ''}" if beats % 4 == 0 else f"{beats} Beats"
def path(s):
    f, n, kind, key, bpm, beats, _ = s; b = '' if not beats or 'Bar' in n or 'Beats' in n or f == BR else f' {bars(beats)}'; q = f"{bpm[0]}-{bpm[1]}bpm" if isinstance(bpm, tuple) else f'{bpm}bpm' if bpm else ''
    m = [w for w in ('8 Bars', '4 Bars', '2 Bars', '1 Bar', '16 Beats', '8 Beats', '4 Beats') if n.endswith(' ' + w)]
    if m: n = n[:-len(m[0]) - 1]; b = ' ' + (bars(int(m[0].split()[0])) if 'Beats' in m[0] else m[0])
    return f + '/' + ' '.join((n + (' ' + key if key else '') + b + (' ' + q if q else '')).split()) + '.wav'
ROOT = dict(E=52, F=53, G=55, A=57)
def write24(p, y):
    """24-bit WAV with its tempo and root note inside, so that a sampler or a warping DAW needs no typing."""
    raw24(p, y); n = os.path.basename(p)[:-4]; bpm = re.search(r' (\d+)bpm$', n); q = re.search(r' ([EFGA])(m\w*|\d)?(?= \d+ Bar| \d+bpm|$)', n); note = None if not q else ROOT[q[1]] - 48 + 12 * int(q[2]) + 12 if q[2] and q[2].isdigit() and q[2] != '5' or n.endswith('G5') else KEYS[q[1]] if 'Kick' in n or 'Rumble' in n else ROOT[q[1]]
    beats = round(len(y) / OUT * int(bpm[1]) / 60) if bpm else None; one = any(w in n for w in ('Door', 'Shadow')) or ('City FX' in p and 'Endless' not in n) or 'Countdowns' in p
    if bpm and note is None and not beats: return
    tag(p, note, Job('', 0, dict(kind='shot' if one or not bpm else 'loop', bpm=int(bpm[1]) if bpm else 0), beats, None, None, 0))
def wall(x, n):
    """What the queue hears: the low end through concrete, and a little of the rest through the door seal."""
    y = circ(lambda z: lp(z, 105, 3), x); y = y + .10 * circ(lambda z: bp(z, 250, 900, 1), x); return norm(cverb(norm(y), 1.1, .5, .8, 2.2, 0., 40))
def kit(k, d):
    S = seq(k); mids = k.mid; o = desk(k, S); F = f"{d}/{LONG[k.name]}"; os.makedirs(F + '/MIDI', exist_ok=True); tag_ = f"{k.key} {k.bpm}bpm"; mix_ = {w: master_(k, o, w) for w in MIXES}
    tot = max(np.abs(sum(x for n, x in o.items() if not n.startswith(('hook', 'vocal'))) + o[h] + o[v]).max() for h, v in MIXES.values()); g = 10 ** (-1.2 / 20) / tot; info = {}
    for n, x in o.items():
        y = out(x * g); y = y[:, :1] if n in MONO else y; N_ = n.split(' ')[0].title() + n[len(n.split(' ')[0]):]; write24(f"{F}/{k.name} {N_} {tag_}.wav", y)
    for w, x in mix_.items(): y = out(x); y = y - y.mean(0); write24(f"{F}/{k.name} Drop {w} {tag_}.wav", y * min(1., .905 / np.abs(resample_poly(y, 4, 1, axis=0)).max()))
    # the same drop from other places
    q = L_(16, k.bpm); LOOP.add(q); home = mix_[k.city]; b4 = home[-q:]; w = wall(loop_x(home, q, .02), q); dsp.reseed(k.seed + 5); cr = crowd(q / SR + .5, 9); cr = loop_x(cr, q); queue = norm(w) * .8 + norm(hp(cr, 160)) * .3 + (norm(fit(crackle(q / SR + .1, 90, 2500, 12000), q)) * .06 if k.city == 'BER' else norm(loop_x(st(wind(q / SR + .5)), q)) * .06)
    write24(f"{F}/{k.name} In The Queue 4 Bars {tag_}.wav", out(norm(queue), peak=-3))
    t = np.arange(q) / SR; b = k.b; T_ = q / SR; op = np.clip((t - (T_ - 2 * b)) / (2 * b), 0, 1); fc = 150 * 2 ** (6.6 * op ** 1.6); dry = np.stack([ladder(b4[:, c], fc, .12, 0.) for c in (0, 1)], 1); door = norm(w) * (1 - op ** 2)[:, None] * .5 + dry * (op ** .8)[:, None] * .9 + norm(hp(cr, 160)) * .2 * (1 - op)[:, None]
    latch = place(q, (T_ - 2 * b - .02, lay(thud(95, .25), can(.1) * .5, st(joint(.3)) * .3), .5), (T_ - 2 * b, st(creak(min(1.4 * b, .8), 26)) * .5, .3)); door = hp(door + latch, 20, 1); door[-N(.003):] *= np.linspace(1, 0, N(.003))[:, None]; write24(f"{F}/{k.name} Door Opens 4 Bars {tag_}.wav", out(norm(sat(norm(door), 1.2)), peak=-1, circular=False))
    hk = o['hook ' + k.city][:N(4 * b)]; sh = swell(hk, 4 * b); sh = norm(sh) * .85 + norm(swell(hk[:N(b)], 4 * b)) * .3; sh = sh * np.linspace(.3, 1, len(sh))[:, None]; n1 = L_(4, k.bpm); write24(f"{F}/{k.name} Hook Shadow 1 Bar {tag_}.wav", out(endfade(fit(sh, n1)), peak=-1, circular=False))
    tr = [(a, notes(s, r, k.steps)) for a, (s, r) in mids.items()]
    for a, no in tr: midi(f"{F}/MIDI/{k.name} {a.title()} {tag_}.mid", [(a, no)], k.bpm, beats=k.bars * 4)
    midi(f"{F}/MIDI/{k.name} All {tag_}.mid", tr, k.bpm, beats=k.bars * 4); return k.name
def loop_x(y, n, x=.45): m = N(x); h = y[:n].copy(); w = np.linspace(0, 1, m)[:, None]; e = y[n:n + m]; h[:len(e)] = h[:len(e)] * np.sqrt(w[:len(e)]) + e * np.sqrt(1 - w[:len(e)]); return h
def shot(s, d):
    f, n, kind, key, bpm, beats, fn = s; dsp.reseed(zlib.crc32((f + n + key).encode())); x = polish(fn(), kind, f); p = f'{d}/{path(s)}'; os.makedirs(os.path.dirname(p), exist_ok=True)
    y = out(x, peak=-1, circular=kind == 'loop'); L = [y]
    if kind in ('loop', 'to') and beats: assert len(y) == expect(bpm, beats), (n, len(y), expect(bpm, beats))
    write24(p, y)
    if f == BR and 'No Drums' not in n: b0, b1 = bpm; midi(p[:-4] + ' tempo map.mid', [('tempo map', [])], tempo=[(i / 4, b0 + (b1 - b0) * i / 4 / beats) for i in range(beats * 4)] + [(beats, b1)], beats=beats)
    return path(s)
def expect(bpm, beats): return int(round((float(tmap(bpm[0], bpm[1], beats)(beats)) if isinstance(bpm, tuple) else beats * 60 / bpm) * OUT))
def do(a):
    i, d = a
    try: return kit(KITS[i], d) if i < len(KITS) else shot(SH[i - len(KITS)], d)
    except BaseException as e: import traceback; q = traceback.extract_tb(e.__traceback__); return 'ERR ' + repr(e)[:200] + ' ' + '; '.join(f'{x.name}:{x.lineno}' for x in q[-4:]) + ' ' + (KITS[i].name if i < len(KITS) else SH[i - len(KITS)][1])
if __name__ == '__main__':
    d = sys.argv[1]; want = sys.argv[2:]; al = [LONG[k.name] for k in KITS] + [path(s) for s in SH]; assert len(set(al)) == len(al), [a for a in al if al.count(a) > 1]; T_ = [i for i, a in enumerate(al) if not want or any(w in a for w in want)]
    with Pool(4) as p:
        for r in p.imap_unordered(do, [(i, d) for i in T_]):
            if r.startswith('ERR') or want: print(r, flush=True)
    print(len(T_), 'done')
