"""python3 build.py OUTDIR  -> renders the whole pack as 24-bit / 44.1 kHz WAV and prints QA."""
import sys, os, re, struct, time
from collections import namedtuple
import numpy as np
from multiprocessing import Pool
import dsp, recipes
from catalog import CATALOG, LENGTHS, TIGHT, LONG, LABEL, SPLIT, SHORTER, LONGER, KEYS, KEYED
from dsp import OUT
from scipy.signal import resample_poly


def write24(path, x):
    import wave
    q = np.clip(np.round(x * 8388607), -8388608, 8388607).astype('<i4')
    b = q.reshape(-1, 1).view(np.uint8).reshape(-1, 4)[:, :3].tobytes()
    with wave.open(path, 'wb') as w:
        w.setnchannels(x.shape[1]); w.setsampwidth(3); w.setframerate(OUT); w.writeframes(b)


BY = {r['name']: r for r in recipes.REG}
Job = namedtuple('Job', 'folder no r beats mode dur key', defaults=(None, None, None, 0))
NOTE = re.compile(r' ([A-G][#b]?)(m?)$')     # the note or chord that ends a tuned sound's description
PC = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}


def tuned(r): return NOTE.search(re.sub(r" \d+(bar|beat)\b", "", r['desc']))
def pitch_class(n): return (PC[n[0]] + n.count('#') - n[1:].count('b')) % 12


def plan(keys=False):
    """Every file to render. keys=True plans the key kits instead of the main pack."""
    out = []
    for c, ns in CATALOG.items():
        rows = []
        for n in ns:
            if c[:2] == '12': rows += [('1 Dry', BY[n + '_dry'], None, None), ('2 Produced', BY[n], None, None)]; continue
            r = BY[n]
            if c[:2] == '06': rows += [('2 Normal', r, None, None)] + [('1 Short', r, None, SHORTER.get(n))] * (n in SHORTER) + [('3 Long', r, None, LONGER[n])]; continue
            for b in LENGTHS.get(n, [r.get('beats')]):
                sub = '' if c not in SPLIT else '1 Short' if b and b <= SPLIT[c][0] else '2 Medium' if b and b <= SPLIT[c][1] else '3 Long'
                rows.append(('2 Normal' if c[:2] == '03' else sub, r, None, b))
            rows += [('1 Tight' if c[:2] == '03' else '', r, 'tight', None)] * (n in TIGHT) + [('3 Huge', r, 'long', None)] * (n in LONG)
        if c in SPLIT: rows.sort(key=lambda q: q[3] or 0)
        k = {}
        for sub, r, mode, v in rows:
            ec = c[:2] == '06'; f = c + ('/' + sub if sub else ''); beats = r.get('beats') if ec or v is None else v
            if keys and (c not in KEYED or not tuned(r) or mode or (ec and v) or (c in SPLIT and beats != max(LENGTHS[r['name']], key=lambda q: (q in (4, 8), q)))): continue
            k[f] = k.get(f, 0) + 1; out.append(Job(f, k[f], r, beats, mode, v if ec else None))
    if not keys: return out
    kits = []
    for i, (name, s) in enumerate(KEYS.items()): kits += [j._replace(folder=f"{i + 1:02d} {name} minor/{j.folder}", key=s) for j in out]
    return kits


def fname(j):
    r = j.r; d = re.sub(r" (\d+(bar|beat)\b)", "", r['desc']); m = NOTE.search(d)
    if j.key and m: d = d[:m.start()] + ' ' + list(KEYS)[(pitch_class(m[1]) + j.key) % 12] + m[2]
    b = f" {LABEL.get(j.beats, '')} {r['bpm']}bpm" if 'bpm' in r else {'tight': ' tight', 'long': ' huge', None: ''}[j.mode] + ('' if not j.dur else ' short' if j.dur < 1 else ' long')
    return f"{j.folder}/{j.no:0{3 if j.folder[:2] == '06' and 'Ear Candy' in j.folder else 2}d} {r['name'].replace('_dry', '').replace('_', ' ').strip()} - {d}{b}.wav"


def root(y, j):
    """MIDI note a sampler should map this file to: the named pitch class, in the octave that is really sounding."""
    m = tuned(j.r)
    if not m: return None
    pc = (pitch_class(m[1]) + j.key) % 12
    if '12 Joiku' in j.folder: return 53 + j.key       # a melody maps to its tonic
    x = y.mean(1)[:OUT * 3]; n = 1 << 18; X = np.abs(np.fft.rfft(x * np.hanning(len(x)) if j.beats else x, n)); f = np.fft.rfftfreq(n, 1 / OUT)
    lv = {q: X[(f > 440 * 2 ** ((q - 69.4) / 12)) & (f < 440 * 2 ** ((q - 68.6) / 12))].max() for q in range(24 + pc, 100, 12)}; return next(q for q in lv if lv[q] > .3 * max(lv.values()))


def tag(path, note, j):
    """Append sampler (smpl) and tempo (acid) chunks: samplers that read them find the root note and loop by themselves."""
    raw_ = open(path, 'rb').read(); fr = (len(raw_) - 44) // struct.unpack('<H', raw_[32:34])[0]; loop = j.r['kind'] == 'loop'; ex = b''
    if len(raw_) % 2: raw_ += b'\0'
    if note is not None or loop: ex += b'smpl' + struct.pack('<I9I', 36 + 24 * loop, 0, 0, 10 ** 9 // OUT, 60 if note is None else note, 0, 0, 0, int(loop), 0) + (struct.pack('<6I', 0, 0, 0, fr - 1, 0, 0) if loop else b'')
    if j.beats and j.beats >= 1: ex += b'acid' + struct.pack('<IIHHfIHHf', 24, (0 if loop or j.r['kind'] == 'dry' else 1) | (2 if note is not None else 0) | 4 * loop, 60 if note is None else note, 0x8000, 0., int(j.beats), 4, 4, float(j.r['bpm']))
    raw_ += ex; open(path, 'wb').write(raw_[:4] + struct.pack('<I', len(raw_) - 8) + raw_[8:])


def resize(x, mode, dur=None):
    """tight: the hit and little else. long: the same hit inside a mountain. dur < 1: take away what still rings on."""
    from dsp import st, env, verb, N, SR
    from recipes import E
    x = st(x); a = np.abs(x).max(1)
    if mode == 'long': return verb(x, 7., .62, .55, 3.2, .035)
    if dur:
        e = np.cumsum((x ** 2).sum(1)); p = int(np.searchsorted(e, .9 * e[-1])); t = np.maximum(np.arange(len(x)) - p, 0) / SR; return E(x, 10 ** (-3 * t / .45))[:p + N(.45)]
    p = int(np.argmax(env(a, .001, .02) > .5 * a.max())); t = np.maximum(np.arange(len(x)) - p, 0) / SR
    return E(x, 10 ** (-3 * np.maximum(t - .05, 0) / .32))[:p + N(.42)]


ARGS = [a for a in sys.argv[1:] if a != '--keys']
SHIP = plan('--keys' in sys.argv)


def job(i):
    j = SHIP[i]; c, k, r, beats, mode, dur, key = j; t = time.time(); own = beats in (None, r.get('beats')); dsp.LEN, dsp.DUR, dsp.KEY = None if own else beats, dur, key; dsp.reseed(r['seed'] + (0 if own else int(beats * 2)))
    try: x = r['fn']()
    except Exception as e:
        import traceback; dsp.LEN = dsp.DUR = None; dsp.KEY = 0; return i, None, traceback.format_exc()
    dsp.LEN = dsp.DUR = None; dsp.KEY = 0
    if mode or (dur and dur < 1): x = resize(x, mode, dur)
    if r['kind'] == 'to' and beats and beats < r['beats']:                # short versions still have to grow out of nothing
        n = min(dsp.N(beats * 60 / r['bpm']), len(x)); x = dsp.st(x).copy(); q = n // 3; x[len(x) - n:len(x) - n + q] *= np.linspace(0, 1, q)[:, None]
    y = dsp.finish(x, r['kind'], beats, r.get('bpm')); note = root(y, j)
    p = os.path.join(ARGS[0], fname(j)); write24(p, y[:, :1] if r['kind'] == 'dry' else y); tag(p, note, j)
    P = np.abs(np.fft.rfft(y.sum(1))) ** 2 + 1e-20; f = np.fft.rfftfreq(len(y), 1 / OUT)
    def band(a, b): return 10 * np.log10(P[(f >= a) & (f < b)].sum() / P.sum() + 1e-9)
    L, R = y[:, 0], y[:, 1]; rms = np.sqrt((y ** 2).mean())
    m = dict(root=note, dur=len(y) / OUT, peak=20 * np.log10(np.abs(y).max()), tp=20 * np.log10(np.abs(resample_poly(y, 4, 1)).max()), crest=20 * np.log10(np.abs(y).max() / rms),
             sub=band(0, 90), low=band(90, 400), mid=band(400, 2500), hi=band(2500, 8000), air=band(8000, 20000),
             corr=np.corrcoef(L, R)[0, 1], dc=np.abs(y.mean(0)).max(), mono=20 * np.log10(np.sqrt((((L + R) / 2) ** 2).mean()) / rms),
             onset=np.argmax(np.abs(y).max(1) > .1) / OUT * 1000, peak_at=np.argmax(np.abs(y).max(1)) / len(y), nan=not np.isfinite(y).all(),
             seam=np.abs(y[0] - y[-1]).max() / (np.abs(np.diff(y, axis=0)).max() + 1e-9))
    return i, m, time.time() - t


if __name__ == '__main__':
    for c in {j.folder for j in SHIP}: os.makedirs(os.path.join(ARGS[0], c), exist_ok=True)
    names = [j.r['name'] for j in SHIP]; assert len({fname(j) for j in SHIP}) == len(SHIP)
    todo = [i for i, n in enumerate(names) if len(ARGS) < 2 or n in ARGS[1:]]      # optional: only these
    todo.sort(key=lambda i: -(SHIP[i].beats or 0) * (3 if SHIP[i].r['kind'] == 'loop' else 1))     # long beds first, to keep all cores busy
    print(f"{len(names)} files"); bad = 0; total = 0
    with Pool(os.cpu_count()) as p:
        for i, m, t in p.imap_unordered(job, todo, chunksize=1):
            j = SHIP[i]
            if m is None: print('FAIL', names[i], t); bad += 1; continue
            total += m['dur']; flag = (' SEAM' if j.r['kind'] == 'loop' and m['seam'] > 1 else '') + (' DC' if m['dc'] > .005 else '') + (' NAN' if m['nan'] else '') + (' OVER' if m['tp'] > -.8 else '') + (' MONO' if m['mono'] < -4 else '')
            if j.key and not flag: continue
            print(f"{names[i][:14]:14s}{j.beats or j.mode or j.dur or '-':>6} {t:5.1f}s d{m['dur']:6.2f} pk{m['peak']:5.1f} cr{m['crest']:5.1f} | {m['sub']:4.0f}{m['low']:4.0f}{m['mid']:4.0f}{m['hi']:4.0f}{m['air']:4.0f} | corr{m['corr']:5.2f} mono{m['mono']:5.1f} on{m['onset']:6.1f} pkat{m['peak_at']:4.2f} root{m['root']}" + flag)
    print(f'total {total:.0f}s, failures {bad}'); sys.exit(bad > 0)
