"""python3 eramaa_build.py OUT [names]   the Eramaa pack
python3 eramaa_build.py OUT --keys [names]   its tuned sounds in the three keys they do not have there"""
import sys, os, re, time
import numpy as np
from multiprocessing import Pool
import dsp, eramaa3
from build import write24, tag, root, resize, Job, NOTE, LABEL
REG = eramaa3.REG
HOME = {'E': -1, 'F': 0, 'G': 2, 'A': 4}
LAB = {**LABEL, .5: 'half beat', 5: '5 beats'}
HUGE = 'Halkio Halko Tyrskykivi Salamanisku Karsikko Louhinta Jaalohko Graniitti'.split(); TIGHT = 'Halkio Halko Leimahdus Tyrskykivi Karsikko Molskahdus Tuulenpuuska Graniitti Hautova'.split()
SUB = ('01 Risers', '02 Buildups', '04 Downlifters', '06 Reverses', '13 Intros', '14 Outros')


def plan(keys=False):
    out = []; turn = {}; order = 'AGEF'
    for r in REG:
        c = r['cat']; ks = [None]
        if r['tuned']: n = turn[c] = turn.get(c, int(c[:2])) + 1; k = order[n % 4]; ks = [q for q in 'EFGA' if q != k] if keys else [k]
        elif keys: continue
        for k in ks:
            f = f'16 In the Other Keys/{k} minor/{c[3:]}' if keys else c
            if 'lens' in r: v = [(b, None, None) for b in r['lens']]; v = v[(m := 0 if c[:2] in ('13', '14') else len(v) // 2):m + 1] if keys else v
            elif c[:2] == '05' and not keys: v = [(None, None, None)] + [(None, 'tight', None)] * (r['name'] in TIGHT) + [(None, 'long', None)] * (r['name'] in HUGE)
            elif 'short' in r and not keys: v = [(None, None, r['short']), (None, None, None), (None, None, r['long'])]
            else: v = [(r.get('beats'), None, None)]
            for b, mode, dur in v: out.append((f, r, b, mode, dur, k))
    cnt = {}; J = []
    for f, r, b, mode, dur, k in out:
        i = cnt[f] = cnt.get(f, 0) + 1; d = re.sub(r' (\d+(bar|beat)\b)', '', r['desc']).replace('{k}', k or '')
        t = f" {LAB[b]} {r['bpm']}bpm" if 'bpm' in r else {'tight': ' tight', 'long': ' huge', None: ''}[mode] + ('' if not dur else ' short' if dur < 1 else ' long')
        w, d = d.split(' ', 1); J.append(dict(path=f"{f}/{i:03d} {w} - {r['name'].replace('_', ' ')} - {d}{t}.wav", r=r, b=b, mode=mode, dur=dur, key=HOME[k] if k else 0, note=k))
    return J


ARGS = [a for a in sys.argv[1:] if a != '--keys']; SHIP = plan('--keys' in sys.argv)
def job(i):
    j = SHIP[i]; r = j['r']; b = j['b']; t = time.time(); own = b in (None, r.get('beats')); dsp.LEN, dsp.DUR, dsp.KEY = None if own else b, j['dur'], j['key']; dsp.reseed(r['seed'] + (0 if own else int(b * 2)))
    try: x = r['fn']()
    except Exception:
        import traceback; dsp.LEN = dsp.DUR = None; dsp.KEY = 0; return i, None, traceback.format_exc()
    dsp.LEN = dsp.DUR = None; dsp.KEY = 0; n = len(x) / dsp.SR
    if j['mode'] or (j['dur'] and j['dur'] < 1): x = resize(x, j['mode'], j['dur'])
    if r['kind'] == 'to' and b and b < r['beats'] and b <= 8 and r['cat'][:2] == '01':
        m = min(dsp.N(b * 60 / r['bpm']), len(x)); x = dsp.st(x).copy(); s = m // 3; x[len(x) - m:len(x) - m + s] *= np.linspace(0, 1, s)[:, None]
    y = dsp.finish(x, r['kind'], b or r.get('beats'), r.get('bpm')); note = None
    if j['note']: note = root(y, Job('', 0, dict(r, desc='x ' + j['note']), b, None, None, 0))
    p = os.path.join(ARGS[0], j['path']); write24(p, y); tag(p, note, Job('', 0, r, b if b != .5 else None, None, None, 0))
    P = np.abs(np.fft.rfft(y.sum(1))) ** 2 + 1e-20; f = np.fft.rfftfreq(len(y), 1 / 44100); B = [10 * np.log10(P[(f >= lo) & (f < hi)].sum() / P.sum() + 1e-9) for lo, hi in ((0, 90), (90, 400), (400, 2500), (2500, 8000), (8000, 20000))]; rms = np.sqrt((y ** 2).mean())
    w = '' if np.isfinite(y).all() else ' NAN'; mono = 20 * np.log10(np.sqrt((y.mean(1) ** 2).mean()) / rms); w += ' MONO' if mono < -4 else ''; w += ' SHORT' if 'bpm' in r and r['kind'] != 'loop' and n < .9 * b * 60 / r['bpm'] else ''
    return i, w, f"{len(y) / 44100:6.2f}s crest {20 * np.log10(np.abs(y).max() / rms):5.1f} |" + ''.join(f'{v:5.0f}' for v in B) + f" | mono {mono:5.1f} root {note} {time.time() - t:5.1f}s"


if __name__ == '__main__':
    for c in {os.path.dirname(j['path']) for j in SHIP}: os.makedirs(os.path.join(ARGS[0], c), exist_ok=True)
    assert len({r['name'] for r in REG}) == len(REG), 'names'
    todo = [i for i, j in enumerate(SHIP) if len(ARGS) < 2 or j['r']['name'] in ARGS[1:]]; todo.sort(key=lambda i: -(SHIP[i]['b'] or 0)); bad = 0; print(len(todo), 'files', flush=True)
    with Pool(4) as p:
        for i, w, m in p.imap_unordered(job, todo):
            if w is None: bad += 1; print('FAIL', SHIP[i]['r']['name'], m, flush=True)
            else: print(f"{os.path.basename(SHIP[i]['path'])[:44]:44s} {m}{w}", flush=True)
    print('failures', bad)
