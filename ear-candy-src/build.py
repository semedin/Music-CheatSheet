"""python3 build.py OUTDIR  -> renders the whole pack as 24-bit / 44.1 kHz WAV and prints QA."""
import sys, os, re, time
import numpy as np
from multiprocessing import Pool
import dsp, recipes
from catalog import CATALOG, LENGTHS, TIGHT, LONG, LABEL, SPLIT
from dsp import OUT
from scipy.signal import resample_poly


def write24(path, x):
    import wave
    q = np.clip(np.round(x * 8388607), -8388608, 8388607).astype('<i4')
    b = q.reshape(-1, 1).view(np.uint8).reshape(-1, 4)[:, :3].tobytes()
    with wave.open(path, 'wb') as w:
        w.setnchannels(x.shape[1]); w.setsampwidth(3); w.setframerate(OUT); w.writeframes(b)


BY = {r['name']: r for r in recipes.REG}


def plan():
    """Every file to render: (folder, number, recipe, beats, mode)."""
    out = []
    for c, ns in CATALOG.items():
        rows = []
        for n in ns:
            r = BY[n]
            for b in LENGTHS.get(n, [r.get('beats')]): rows.append((b or 0, r, b, None))
            rows += [(0, r, None, 'tight')] * (n in TIGHT) + [(0, r, None, 'long')] * (n in LONG)
        if c in SPLIT:
            f = lambda q: f"{c}/" + ('1 Short' if 0 < q[0] <= SPLIT[c][0] else '2 Medium' if q[0] <= SPLIT[c][1] else '3 Long')
            rows.sort(key=lambda q: q[0])
        elif c == '03 Impacts': f = lambda q: f"{c}/" + {'tight': '1 Tight', None: '2 Normal', 'long': '3 Huge'}[q[3]]
        else: f = lambda q: c
        k = {}
        for q in rows: p = f(q); k[p] = k.get(p, 0) + 1; out.append((p, k[p], q[1], q[2], q[3]))
    return out


SHIP = plan()


def fname(c, i, r, beats, mode):
    d = re.sub(r" (\d+(bar|beat)\b)", "", r['desc'])
    b = f" {LABEL.get(beats, '')} {r['bpm']}bpm" if 'bpm' in r else {'tight': ' tight', 'long': ' huge', None: ''}[mode]
    return f"{c}/{i:02d} {r['name'].replace('_', ' ').strip()} - {d}{b}.wav"


def resize(x, mode):
    """tight: the hit and little else. long: the same hit inside a mountain."""
    from dsp import st, env, verb, N, SR
    from recipes import E
    x = st(x); a = np.abs(x).max(1)
    if mode == 'long': return verb(x, 7., .62, .55, 3.2, .035)
    p = int(np.argmax(env(a, .001, .02) > .5 * a.max())); t = np.maximum(np.arange(len(x)) - p, 0) / SR
    return E(x, 10 ** (-3 * np.maximum(t - .05, 0) / .32))[:p + N(.42)]


def job(i):
    c, k, r, beats, mode = SHIP[i]; t = time.time(); own = beats in (None, r.get('beats')); dsp.LEN = None if own else beats; dsp.reseed(r['seed'] + (0 if own else int(beats * 2)))
    try: x = r['fn']()
    except Exception as e:
        import traceback; return i, None, traceback.format_exc()
    dsp.LEN = None
    if mode: x = resize(x, mode)
    if r['kind'] == 'to' and beats < r['beats']:                # short versions still have to grow out of nothing
        n = min(dsp.N(beats * 60 / r['bpm']), len(x)); x = dsp.st(x).copy(); q = n // 3; x[len(x) - n:len(x) - n + q] *= np.linspace(0, 1, q)[:, None]
    y = dsp.finish(x, r['kind'], beats, r.get('bpm'))
    p = os.path.join(sys.argv[1], fname(c, k, r, beats, mode)); write24(p, y)
    P = np.abs(np.fft.rfft(y.sum(1))) ** 2 + 1e-20; f = np.fft.rfftfreq(len(y), 1 / OUT)
    def band(a, b): return 10 * np.log10(P[(f >= a) & (f < b)].sum() / P.sum() + 1e-9)
    L, R = y[:, 0], y[:, 1]; rms = np.sqrt((y ** 2).mean())
    m = dict(dur=len(y) / OUT, peak=20 * np.log10(np.abs(y).max()), tp=20 * np.log10(np.abs(resample_poly(y, 4, 1)).max()), crest=20 * np.log10(np.abs(y).max() / rms),
             sub=band(0, 90), low=band(90, 400), mid=band(400, 2500), hi=band(2500, 8000), air=band(8000, 20000),
             corr=np.corrcoef(L, R)[0, 1], dc=np.abs(y.mean(0)).max(), mono=20 * np.log10(np.sqrt((((L + R) / 2) ** 2).mean()) / rms),
             onset=np.argmax(np.abs(y).max(1) > .1) / OUT * 1000, peak_at=np.argmax(np.abs(y).max(1)) / len(y), nan=not np.isfinite(y).all(),
             seam=np.abs(y[0] - y[-1]).max() / (np.abs(np.diff(y, axis=0)).max() + 1e-9))
    return i, m, time.time() - t


if __name__ == '__main__':
    for c in {s[0] for s in SHIP}: os.makedirs(os.path.join(sys.argv[1], c), exist_ok=True)
    names = [s[2]['name'] for s in SHIP]; assert len({fname(*s) for s in SHIP}) == len(SHIP)
    todo = [i for i, n in enumerate(names) if len(sys.argv) < 3 or n in sys.argv[2:]]      # optional: only these
    todo.sort(key=lambda i: -(SHIP[i][3] or 0) * (3 if SHIP[i][2]['kind'] == 'loop' else 1))     # long beds first, to keep all cores busy
    print(f"{len(names)} sounds"); bad = 0; total = 0
    with Pool(os.cpu_count()) as p:
        for i, m, t in p.imap_unordered(job, todo, chunksize=1):
            if m is None: print('FAIL', names[i], t); bad += 1; continue
            total += m['dur']
            print(f"{names[i][:14]:14s}{SHIP[i][3] or SHIP[i][4] or '-':>6} {t:5.1f}s d{m['dur']:6.2f} pk{m['peak']:5.1f} cr{m['crest']:5.1f} | {m['sub']:4.0f}{m['low']:4.0f}{m['mid']:4.0f}{m['hi']:4.0f}{m['air']:4.0f} | corr{m['corr']:5.2f} mono{m['mono']:5.1f} on{m['onset']:6.1f} pkat{m['peak_at']:4.2f}"
                  + (' SEAM' if SHIP[i][2]['kind'] == 'loop' and m['seam'] > 1 else '') + (' DC' if m['dc'] > .005 else '') + (' NAN' if m['nan'] else '') + (' OVER' if m['tp'] > -.8 else ''))
    print(f'total {total:.0f}s, failures {bad}'); sys.exit(bad > 0)
