"""python3 demo.py PACKDIR OUT.wav -> the pack over a plain house, then techno, groove, so it can be judged in context."""
import sys, glob, numpy as np
from scipy.signal import butter, sosfilt
from sheet import rd
from build import write24
SR = 44100; rng = np.random.default_rng(4)
F = {p.split('/')[-1].split(' - ')[0][3:]: p for p in glob.glob(sys.argv[1] + '/**/*.wav', recursive=True)}
def flt(x, k, f): return sosfilt(butter(2, np.array(f) / (SR / 2), k, output='sos'), x, axis=0)
def section(bpm, bars, bass, ev, breaks):
    st = 60 / bpm / 4; n = int(bars * 16 * st * SR); y = np.zeros((n + SR * 4, 2)); duck = np.ones(len(y))
    t = np.arange(int(.33 * SR)) / SR; k = np.tanh(2.2 * np.sin(2 * np.pi * np.cumsum(47 + 190 * np.exp(-t / .016) + 45 * np.exp(-t / .06)) / SR) * np.exp(-t / .12)) * np.minimum(1, (.33 - t) / .03)
    h = flt(rng.standard_normal((int(.16 * SR), 2)), 'high', 8200); th = np.arange(len(h)) / SR
    base = np.zeros_like(y); kick = np.zeros_like(y)
    def add(b, x, s, g):
        a = int(s * st * SR); m = min(len(x), len(b) - a); b[a:a + m] += (x if x.ndim == 2 else x[:, None])[:m] * g
    for i in range(bars * 16):
        if i // 16 in breaks: continue
        if i % 4 == 0:
            add(kick, k, i, .62); a = int(i * st * SR); w = int(st * 3.4 * SR); duck[a:a + w] = np.minimum(duck[a:a + w], np.linspace(.25, 1, w))
        if i % 4 == 2: add(base, h * np.exp(-th / .05)[:, None], i, .05)
        add(base, h * np.exp(-th / .012)[:, None], i + .12 * (i % 2), .022)
        if i % 16 in bass:
            tb = np.arange(int(st * 1.6 * SR)) / SR; f = 43.65 * 2 ** (bass[i % 16] / 12); add(base, np.tanh(1.8 * (np.sin(2 * np.pi * f * tb) + .3 * np.sin(4 * np.pi * f * tb) * np.exp(-tb / .05))) * np.minimum(1, tb / .004) * np.minimum(1, (tb[-1] - tb) / .03), i, .3)
    fx = np.zeros_like(y)
    for name, step, g in ev:
        x = rd(F[name])
        add(fx, x, step, g)
    return kick + (base + fx) * duck[:, None], n
def loop(n, a, b, g, L=32): return [(n, s, g) for s in range(a * 16, b * 16, L)]
S = 16
h = loop('Lumisade', 0, 16, .16, 256) + loop('Metsatyo', 2, 8, .33) + loop('Tikitys', 1, 8, .4) + loop('Modulaari', 4, 8, .3, 64) + loop('Henkikulkue', 10, 16, .32) + loop('Suotanssi', 12, 16, .32) + loop('Pakkasyo', 10, 16, .36)
h += [('Railo', 0, .5), ('Kuikka', S + 4, .3), ('Tuonela', S * 2 + 2, .4), ('Tikka', S * 3 + 10, .4), ('Haamu', S * 3 + 8, .4), ('Talvi', S * 4 + 6, .36), ('Loyly', S * 4, .4), ('Syksy', S * 6 + 2, .36), ('Hyttynen', S * 5 + 8, .22), ('Kiihdytys', S * 4, .3), ('Suihkukone', S * 4, .3), ('Kelaus', S * 7, .4),
      ('Kaukana', S * 8, .5), ('Hiljaa', S * 8 + 8, .5), ('Kellokukka', S * 9, .4), ('Kellonsoitto', S * 9, .5), ('Taputus', S * 9 + 12, .5), ('Pato', S * 10, .5), ('Kuura', S * 10 + 2, .35), ('Valo', S * 11 + 2, .4), ('Terva', S * 12 + 3, .4), ('Yovuoro', S * 13 + 6, .4), ('Keiju', S * 13 + 8, .3), ('Marja', S * 14 + 5, .35), ('Rumpusatula', S * 15, .5), ('Symbaali', S * 15, .4)]
t = loop('Konehalli', 0, 8, .36) + loop('Generaattori', 0, 8, .2) + loop('Rakka', 10, 16, .4) + loop('Polyrytmi', 8, 16, .28, 128) + [('Voimala', 0, .16)]
t += [('Karhu', 0, .55), ('Avanto', S + 12, .4), ('Sahalaitos', S * 2 + 6, .35), ('Joiku', S * 3 + 4, .4), ('Magneetti', S * 4, .35), ('Raitiovaunu', S * 5, .22), ('Sisu', S * 5 + 12, .42), ('Tulikarpanen', S * 6 + 4, .35), ('Raivo', S * 4, .3), ('Nousu', S * 6, .28), ('Siirtyma', S * 7, .4),
      ('Rautaovi', S * 8, .5), ('Lumivyory', S * 8, .3), ('Pohjoinen', S * 8 + 4, .4), ('Pitka_Symbaali'.replace('_', ' '), S * 8, .4), ('Hiisi', S * 9 + 8, .4), ('Nielu', S * 9 + 12, .5), ('Ukkonen', S * 10, .5), ('Satama', S * 10 + 2, .4), ('Vasara', S * 11 + 6, .35), ('Hairio', S * 11 + 12, .4), ('Halytys', S * 12 + 4, .32), ('Syvemmalle', S * 13, .4), ('Kilpi', S * 14, .4), ('Jousikaiku', S * 15, .4)]
a, n = section(126, 16, {2: 0, 6: 0, 9: 3, 11: -2, 14: 0}, h, {8, 9}); b, m = section(135, 16, {i: 0 for i in range(16) if i % 4}, t, {8, 9})
y = np.zeros((n + len(b), 2)); y[:len(a)] += a; y[n:] += b; y = np.tanh(y[:n + m + SR * 3] * 1.15); y[-SR * 2:] *= np.linspace(1, 0, SR * 2)[:, None]
write24(sys.argv[2], y / np.abs(y).max() * .89)
