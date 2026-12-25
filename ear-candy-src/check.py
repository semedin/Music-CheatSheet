"""python3 check.py PACKDIR: fails on wrong length, clipping, clicks at edges, late isolated clicks, dropouts, near-duplicates."""
import sys, glob, os, re, wave, numpy as np
from multiprocessing import Pool
from sheet import rd
import recipes, chops, talk, talk2, talk3, talk4
from catalog import LABEL
from scipy.signal import butter, sosfilt
CHOPS = {r['name']: r for r in chops.REG + talk.REG + talk2.REG + talk3.REG + talk4.REG}
CLICKY = 'Hirvi Hiillos Sudenkorento Juolukka Magneetti Muuntaja Heinasirkka Riite Kiuas Marja'.split()   # made of separate little hits


def one(p):
    x = rd(p); w = wave.open(p); nm = os.path.basename(p); e = []; who = nm.split(' ', 1)[1].split(' - ')[0]; spoken = re.search(r'/(1[13-9]|2[0-6]) [^/]*/[^/]*$', p); r = CHOPS[who] if spoken else next(r for r in recipes.REG if r['name'].replace('_', ' ').strip() == who + (' dry' if '/1 Dry/' in p else '')); k = r['kind']; bts = next((q for q, l in LABEL.items() if f' {l} ' in nm), r.get('beats'))
    if (w.getframerate(), w.getsampwidth(), w.getnchannels()) != (44100, 3, 1 if k == 'dry' else 2): e.append('format')
    if 'bpm' in r and len(x) != round(bts * 60 / r['bpm'] * 44100): e.append(f'length {len(x)}')
    if np.abs(x).max() > .9: e.append('peak')
    if k != 'loop' and np.abs(x[-1]).max() > .002: e.append('end click')
    if k == 'loop':
        q = [np.sqrt((s ** 2).mean()) for s in np.array_split(x, 4)]; 
        if max(q) / min(q) > (99 if spoken else 4): e.append('uneven loop %.1f' % (max(q) / min(q)))
        hf = np.abs(np.diff(np.concatenate([x[-300:], x[:300]]), 2, axis=0)).max(1); loc = hf[296:301].max(); ref = np.abs(np.diff(x, 2, axis=0)).max()
        if loc > .5 * ref: e.append('seam %.2f' % (loc / ref))
    # isolated click: a 2 ms HF burst 30 dB over the 60 ms either side, in the second half
    h = sosfilt(butter(4, 6000 / 22050, 'high', output='sos'), x.mean(1)); m = len(h) // 88; s = 10 * np.log10((h[:m * 88].reshape(m, 88) ** 2).mean(1) + 1e-11)
    if k == 'shot':
        for i in range(max(m // 2, 30), m - 30):
            if who not in CLICKY and s[i] > -72 and s[i] - max(np.median(s[i - 30:i - 3]), np.median(s[i + 3:i + 30])) > 26: e.append(f'click@{i * 88 / 44100:.2f}s {s[i]:.0f}dB'); break
    P = np.abs(np.fft.rfft(x.mean(1)[:44100], 65536)) ** 2; f = np.geomspace(3, 32000, 60).astype(int); v = np.log10(np.add.reduceat(P, np.unique(f)) + 1e-9)
    ev = np.array([np.sqrt((c ** 2).mean()) for c in np.array_split(x[:88200], 40)]); return nm, e, np.concatenate([(v - v.mean()) / v.std() / len(v) ** .5, (ev - ev.mean()) / ev.std() / 40 ** .5]) / 2 ** .5
if __name__ == '__main__':
    R = Pool(4).map(one, sorted(glob.glob(sys.argv[1] + '/**/*.wav', recursive=True))); bad = [(n, e) for n, e, _ in R if e]
    for b in bad: print(*b)
    V = np.array([v for *_, v in R]); C = V @ V.T - np.eye(len(V)); 
    for i, j in zip(*np.where(np.triu(C) > .985)):
        if R[i][0].split(' ')[1][:6] != R[j][0].split(' ')[1][:6]: print('similar', R[i][0], '|', R[j][0], round(C[i, j], 3))
    print(len(R), 'files,', len(bad), 'flagged')
