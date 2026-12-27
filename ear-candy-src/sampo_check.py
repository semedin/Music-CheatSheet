"""python sampo_check.py OUT: format, exact lengths, true peak, flat tops (clipping), DC, loop seams, end clicks, late attacks, loudness by folder, basslines against their MIDI, stems against the drops, near-duplicates."""
import sys, os, re, wave, collections
from multiprocessing import Pool
import numpy as np
from scipy.signal import resample_poly, butter, sosfilt
from sampo_build import SH, KITS, LONG, path, expect, B_
from hxb_check import smf
D = sys.argv[1]; INFO = {path(s): s for s in SH}
def rd(p):
    w = wave.open(p); a = w.getparams(); b = np.frombuffer(w.readframes(a.nframes), np.uint8).reshape(-1, 3).astype(np.int32); x = b[:, 0] | b[:, 1] << 8 | b[:, 2] << 16; return np.where(x >= 1 << 23, x - (1 << 24), x).reshape(-1, a.nchannels) / 8388608, a
SK_ = butter(1, 1500 / 22050, 'high', output='sos'); HP_ = butter(2, 38 / 22050, 'high', output='sos')
def lufs(x):
    x = np.repeat(x, 2, 1) if x.shape[1] == 1 else x; y = sosfilt(HP_, x, axis=0); y = y + .58 * sosfilt(SK_, y, axis=0); n = 17640; y = y if len(y) >= n else np.vstack([y, np.zeros((n - len(y), 2))]); c = np.concatenate([[0], np.cumsum((y ** 2).sum(1))]); return -.691 + 10 * np.log10(((c[n:] - c[:-n]) / n).max() + 1e-12)
def one(p):
    e = []; x, a = rd(f'{D}/{p}'); n = len(x); m = x.mean(1); tp = 20 * np.log10(np.abs(resample_poly(x, 4, 1, axis=0)).max() + 1e-9)
    if (a.framerate, a.sampwidth) != (44100, 3): e.append('format')
    if tp > -.28: e.append(f'true peak {tp:.2f}')
    if tp < -1.6: e.append(f'quiet: peak {tp:.1f}')
    top = np.abs(x).max(); d_ = (np.abs(np.diff(x, axis=0)) < 3e-6) & (np.abs(x[1:]) > .9 * top); run = d_[2:] & d_[1:-1] & d_[:-2]; fl = run.sum()      # clipping is a line, not a round top: four samples in a row that do not move
    if fl: e.append(f'flat tops {fl}')
    if abs(x.mean(0)).max() > (.006 if n > 44100 else .03): e.append(f'dc {abs(x.mean(0)).max():.3f}')
    s = INFO.get(p); kind = s[2] if s else 'to' if ' Build ' in p else 'loop'; bpm = s[4] if s else int(re.search(r'(\d+)bpm\.wav', p)[1]); beats = s[5] if s else 32
    if beats and kind in ('loop', 'to') and n != expect(bpm, beats): e.append(f'length {n} not {expect(bpm, beats)}')
    if kind == 'loop':
        z = np.concatenate([x[-4410:], x[:4410]]); q = np.abs(np.diff(z, 2, axis=0)).max(1); j = q[4406:4410].max(); rest = np.sort(np.abs(np.diff(x, 2, axis=0)).max(1))[-60]
        if j > 1.3 * rest and j > .01: e.append(f'seam {j:.3f} against {rest:.3f}')
    else:
        if np.abs(x[-1]).max() > .02: e.append(f'end click {np.abs(x[-1]).max():.3f}')
        v = np.abs(m); h = np.where(v > .1 * v.max())[0]
        if kind == 'shot' and h[0] / 44100 > .05: e.append(f'late {h[0] / 44100:.2f}s')
    k = 1 << 17; P = np.abs(np.fft.rfft(m[:k] * np.hanning(min(n, k)), k)) ** 2; f = np.fft.rfftfreq(k, 1 / 44100); b = np.array([P[(f >= lo) & (f < lo * 1.26)].sum() for lo in 25 * 1.26 ** np.arange(28)]); g = n // 60; env = np.sqrt((m[:g * 60].reshape(60, g) ** 2).mean(1)); lv = lufs(x)
    return p, e, lv, tp, np.concatenate([np.log10(b / b.sum() + 1e-6) * 2, env / (env.max() + 1e-9) * 6, [np.log2(n) * 3]])
def tune(p):
    """The loudest partials of each bass note, read against the note the MIDI file asks for."""
    q = os.path.dirname(p) + '/MIDI/' + os.path.basename(p)[:-4] + '.mid'; no = [z for z in smf(f'{D}/{q}') if z[1] > .1]; x = rd(f'{D}/{p}')[0].mean(1); bpm = int(re.search(r'(\d+)bpm\.wav', p)[1]); ok = []
    for b, l, m, v in no:
        a = int((b * 60 / bpm + .03) * 44100); w = x[a:a + max(2600, int(l * 60 / bpm * 44100 * .8))]
        if len(w) < 2000: continue
        P = np.abs(np.fft.rfft(w * np.hanning(len(w)), 1 << 17)); r = []
        for s in np.arange(-6, 6.01, .5): f0 = 440 * 2 ** ((m + s - 69) / 12); r.append(sum(np.log(P[int(f0 * h * (1 << 17) / 44100)] + 1e-3) for h in range(1, 9)))
        ok.append(abs((np.argmax(r) - 12) * .5) <= .5)
    return p, np.mean(ok) if ok else 1., len(ok)
def stems(i):
    k = KITS[i]; F = f'{D}/{LONG[k.name]}'; t = f'{k.key} {k.bpm}bpm'; ch = {m[1].strip(): float(m[2]) for m in re.finditer(r'^(.{10})\s+(-?[\d.]+) dB$', open(f'{F}/{k.name} Fader Chart.txt').read(), re.M)}; o = []
    for w, other in (('A', 'B'), ('B', 'A')): s = sum(rd(f'{F}/{k.name} {n} {t}.wav')[0] * 10 ** (g / 20) for n, g in ch.items() if not n.endswith(' ' + other) and not (w == 'B' and n == 'Crate')); d = rd(f'{F}/{k.name} Drop {w} {t}.wav')[0]; o.append(f'{w} {np.corrcoef(s.mean(1), d.mean(1))[0, 1]:.2f}')
    return f'{k.name}: fader chart against the drops: ' + ', '.join(o)
if __name__ == '__main__':
    L = sorted(os.path.relpath(os.path.join(a, f), D) for a, _, c in os.walk(D) for f in c if f.endswith('.wav')); want = {path(s) for s in SH}; K_ = [i for i, k in enumerate(KITS) if os.path.isdir(f'{D}/{LONG[k.name]}')]
    BL = [p for p in L if p.startswith(B_) or re.search(r' Bass [AB] ', p) and '1 Kits' in p and os.path.exists(f'{D}/' + os.path.dirname(p) + '/MIDI/' + os.path.basename(p)[:-4] + '.mid')]
    with Pool(4) as p: R = p.map(one, L, 6); G = p.map(stems, K_, 1); U = p.map(tune, BL, 2)
    print(len(L), 'files; missing', sorted(want - set(L))); print('extra', [q for q in L if q not in want and not q.startswith('1 ')])
    for r in R:
        if r[1]: print(', '.join(r[1]), '|', r[0])
    print('\n'.join(G)); print('bass off the MIDI:', [(os.path.basename(p_), round(float(v), 2), n) for p_, v, n in U if v < .8], 'median', np.median([v for _, v, _ in U])); g = collections.defaultdict(list)
    for r in R: q = r[0].split('/'); g[(next((w for w in (' Drop', ' Groove', ' Drums', ' Build', ' Kick', ' Bass', ' Rumble', ' Clap', ' Hats', ' Tops', ' Perc', ' Crate', ' Hook', ' Candy') if w in q[-1]), '') if q[0][0] == '1' else '/'.join(q[:2]) if len(q) > 2 else q[0])[:52]].append((r[2], r[3]))
    for a in sorted(g): v = np.array(g[a]); print(f'  {a:52s} n {len(v):3d}  loudest {np.median(v[:, 0]):6.1f} LUFS  true peak {np.median(v[:, 1]):5.1f}')
    V = np.array([r[4] for r in R])
    for i in range(len(L)):
        d = np.sqrt(((V[i + 1:] - V[i]) ** 2).mean(1))
        for j in np.where(d < .12)[0]: print(f'  alike {d[j]:.2f} {L[i]} = {L[i + 1 + j]}')
