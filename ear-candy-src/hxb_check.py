"""python hxb_check.py OUT: format, exact lengths, peaks, loop seams, end clicks, late attacks, key of the tuned sounds, stems against the drops, near-duplicates."""
import sys, os, re, wave
from multiprocessing import Pool
import numpy as np
from hxb_build import SH, KITS, LONG, path, expect, MIXES, BR, rubber
D = sys.argv[1]; INFO = {path(s): s for s in SH}; 
def rd(p):
    w = wave.open(p); a = w.getparams(); b = np.frombuffer(w.readframes(a.nframes), np.uint8).reshape(-1, 3).astype(np.int32); x = b[:, 0] | b[:, 1] << 8 | b[:, 2] << 16; return np.where(x >= 1 << 23, x - (1 << 24), x).reshape(-1, a.nchannels) / 8388608, a
def one(p):
    from scipy.signal import resample_poly
    e = []; x, a = rd(f'{D}/{p}'); n = len(x); m = x.mean(1); tp = 20 * np.log10(np.abs(resample_poly(x, 4, 1, axis=0)).max() + 1e-9)
    if (a.framerate, a.sampwidth) != (44100, 3): e.append('format')
    if tp > -.55: e.append(f'true peak {tp:.2f}')
    if abs(x.mean(0)).max() > (.006 if n > 44100 else .02): e.append('dc')
    s = INFO.get(p); kind = s[2] if s else 'to' if 'Door Opens' in p or 'Shadow' in p else 'loop'; bpm = s[4] if s else int(re.search(r'(\d+)bpm', p)[1]); beats = s[5] if s else 16 if '4 Bars' in p else 4 if 'Shadow' in p else 32
    if beats and kind in ('loop', 'to') and n != expect(bpm, beats): e.append(f'length {n} not {expect(bpm, beats)}')
    if kind == 'loop':
        z = np.concatenate([x[-4410:], x[:4410]]); q = np.abs(np.diff(z, 2, axis=0)).max(1); j = q[4406:4410].max(); rest = np.sort(q)[-40]      # how far the wave bends at the seam, against its sharpest bends nearby
        if j > 1.6 * rest and j > .004: e.append(f'seam {j:.3f} against {rest:.3f}')
    else:
        if np.abs(x[-1]).max() > .02: e.append(f'end click {np.abs(x[-1]).max():.3f}')
        v = np.abs(m); h = np.where(v > .1 * v.max())[0]
        if kind == 'shot' and 'Swell' not in p and h[0] / 44100 > .06: e.append(f'late {h[0] / 44100:.2f}s')
    if n / 44100 > .3 and np.abs(np.fft.rfft(m[:1 << 16])).max() < 1e-3: e.append('silent')
    P_ = np.abs(np.fft.rfft(m * np.hanning(n), max(n, 1 << 17))) ** 2; f = np.fft.rfftfreq(max(n, 1 << 17), 1 / 44100); bands = np.array([P_[(f >= lo) & (f < lo * 1.26)].sum() for lo in 25 * 1.26 ** np.arange(28)]); fp = np.log10(bands / bands.sum() + 1e-6)
    off = None
    env = np.sqrt(np.interp(np.linspace(0, 1, 40), np.linspace(0, 1, n // 441 + 1)[:n // 441], (m[:n // 441 * 441].reshape(-1, 441) ** 2).mean(1))) if n > 882 else np.zeros(40)
    return p, e, off, np.concatenate([fp * 2, env / (env.max() + 1e-9) * 6, [np.log2(n) * 3]])
def smf(p):
    """The notes of a one-track MIDI file, as (beat, length, note, velocity)."""
    b = open(p, 'rb').read(); i = b.index(b'MTrk', b.index(b'MTrk') + 4) + 8; t = 0; on = {}; o = []
    while i < len(b):
        v = 0; c = 128
        while c & 128: c = b[i]; i += 1; v = v << 7 | c & 127
        t += v; s = b[i]
        if s == 255: i += 3 + b[i + 2]; continue
        if s >> 4 == 9: on[b[i + 1]] = t, b[i + 2]
        else: a, w = on.pop(b[i + 1]); o.append((a / 480, (t - a) / 480, b[i + 1], w))
        i += 3
    return sorted(o)
def harm(x, t, d, m):
    """Which semitone shift of the written note explains the spectrum best? 0 is in tune."""
    a = int((t + .012) * 44100); w = x[a:a + max(3500, int(min(d, .4) * 44100))]; P_ = np.abs(np.fft.rfft(w * np.hanning(len(w)), 1 << 17)); r = []
    for s in range(-6, 7):
        f0 = 440 * 2 ** ((m + s - 69) / 12); o = 0
        for h in (1, 2, 3, 4): c = f0 * h * (1 << 17) / 44100; o += P_[int(c * .985):int(c * 1.015) + 2].max() / h ** .5
        r.append(o)
    return int(np.argmax(r)) - 6
def tune(i):
    """Every note of the hook and the bass, read back from the stems and compared with the MIDI."""
    k = KITS[i]; F = f'{D}/{LONG[k.name]}'; t = f'{k.key} {k.bpm}bpm'; dsp_ = []
    for a, stem, tr in (('hook', 'Hook HEL', 0), ('hook', 'Hook BER', 0), ('bass', 'Bass', 0)):
        no = smf(f'{F}/MIDI/{k.name} {a.title()} {t}.mid'); x = rd(f'{F}/{k.name} {stem} {t}.wav')[0].mean(1); c = [harm(x, b * 60 / k.bpm, l * 60 / k.bpm, m) for b, l, m, v in no if v > 60]; ok = [q % 12 in {(o - m) % 12 for b2, _, o, _ in no if b2 == b} for q, (b, l, m, v) in zip(c, [z for z in no if z[3] > 60])]; bad = [q for q, g in zip(c, ok) if not g]; dsp_.append(f'{stem} {np.mean(ok) * 100:.0f}% of {len(c)}' + (f' (else {sorted((bad.count(q), q) for q in set(bad))[::-1][:3]})' if bad else ''))
    return k.name + ' in tune: ' + ', '.join(dsp_)
def stems(i):
    k = KITS[i]
    F = f'{D}/{LONG[k.name]}'; t = f'{k.key} {k.bpm}bpm'; L = [q for q in os.listdir(F) if q.endswith('.wav')]; bd = 0; o = []
    for q in L:
        if not any(w in q for w in ('Hook', 'Vocal', 'Drop', 'Queue', 'Door')): bd = bd + rd(f'{F}/{q}')[0]
    for w in MIXES: s = bd + rd(f'{F}/{k.name} Hook {w} {t}.wav')[0] + rd(f'{F}/{k.name} Vocal {w} {t}.wav')[0]; d = rd(f'{F}/{k.name} Drop {w} {t}.wav')[0]; o.append(f"{w}: sum peak {20 * np.log10(np.abs(s).max()):.1f} match {np.corrcoef(s.mean(1), d.mean(1))[0, 1]:.2f}")
    return k.name + ' ' + ', '.join(o)
if __name__ == '__main__':
    L = sorted(os.path.relpath(os.path.join(a, f), D) for a, _, c in os.walk(D) for f in c if f.endswith('.wav')); want = {path(s) for s in SH}
    K_ = [i for i, k in enumerate(KITS) if os.path.isdir(f'{D}/{LONG[k.name]}')]
    with Pool(4) as p: R = p.map(one, L, 6); G = p.map(stems, K_) + p.map(tune, K_)
    print(len(L), 'files; missing', sorted(want - set(L))); print('extra', [q for q in L if q not in want and not q.startswith('1 ')])
    for p_, e, o, _ in R:
        if e: print(', '.join(e), '|', p_)
    print('\n'.join(G)); V = np.array([r[3] for r in R])
    for i in range(len(L)):
        d = np.sqrt(((V[i + 1:] - V[i]) ** 2).mean(1))
        for j in np.where(d < .11)[0]: print(f'  alike {d[j]:.2f} {L[i]} = {L[i + 1 + j]}')
