"""python3 build.py OUTDIR  -> renders the whole pack as 24-bit / 44.1 kHz WAV and prints QA."""
import sys, os, time
import numpy as np
from multiprocessing import Pool
import dsp, recipes
from catalog import CATALOG
from dsp import OUT
from scipy.signal import resample_poly


def write24(path, x):
    import wave
    q = np.clip(np.round(x * 8388607), -8388608, 8388607).astype('<i4')
    b = q.reshape(-1, 1).view(np.uint8).reshape(-1, 4)[:, :3].tobytes()
    with wave.open(path, 'wb') as w:
        w.setnchannels(x.shape[1]); w.setsampwidth(3); w.setframerate(OUT); w.writeframes(b)


BY = {r['name']: r for r in recipes.REG}
SHIP = [(c, i + 1, BY[n]) for c, ns in CATALOG.items() for i, n in enumerate(ns)]


def fname(c, i, r):
    b = f" {r['bpm']}bpm" if 'bpm' in r and f"{r['bpm']}" not in r['desc'] else 'bpm' if 'bpm' in r else ''
    return f"{c}/{i:02d} {r['name'].replace('_', ' ').strip()} - {r['desc']}{b}.wav"


def job(i):
    c, k, r = SHIP[i]; t = time.time(); dsp.reseed(r['seed'])
    try: x = r['fn']()
    except Exception as e:
        import traceback; return i, None, traceback.format_exc()
    y = dsp.finish(x, r['kind'], r.get('beats'), r.get('bpm'))
    p = os.path.join(sys.argv[1], fname(c, k, r)); write24(p, y)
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
    for c in CATALOG: os.makedirs(os.path.join(sys.argv[1], c), exist_ok=True)
    names = [r['name'] for *_, r in SHIP]; assert len(set(names)) == len(names)
    todo = [i for i, n in enumerate(names) if len(sys.argv) < 3 or n in sys.argv[2:]]      # optional: only these
    todo.sort(key=lambda i: -SHIP[i][2].get('beats', 0) * (SHIP[i][2]['kind'] == 'loop'))     # long beds first, to keep all cores busy
    print(f"{len(names)} sounds"); bad = 0; total = 0
    with Pool(os.cpu_count()) as p:
        for i, m, t in p.imap_unordered(job, todo, chunksize=1):
            if m is None: print('FAIL', names[i], t); bad += 1; continue
            total += m['dur']
            print(f"{names[i][:16]:16s} {t:5.1f}s d{m['dur']:6.2f} pk{m['peak']:5.1f} cr{m['crest']:5.1f} | {m['sub']:4.0f}{m['low']:4.0f}{m['mid']:4.0f}{m['hi']:4.0f}{m['air']:4.0f} | corr{m['corr']:5.2f} mono{m['mono']:5.1f} on{m['onset']:6.1f} pkat{m['peak_at']:4.2f}"
                  + (' SEAM' if SHIP[i][2]['kind'] == 'loop' and m['seam'] > 1 else '') + (' DC' if m['dc'] > .005 else '') + (' NAN' if m['nan'] else '') + (' OVER' if m['tp'] > -.8 else ''))
    print(f'total {total:.0f}s, failures {bad}'); sys.exit(bad > 0)
