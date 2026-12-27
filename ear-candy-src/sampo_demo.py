"""python sampo_demo.py PACK OUT.wav: all ten kits in a row. Two bars of each build, four of the first drop, four of the second."""
import sys, os, numpy as np
from sampo_check import rd
from sampo_build import KITS, LONG, raw24
D, O = sys.argv[1:3]; o = []
for k in KITS:
    F = f'{D}/{LONG[k.name]}/{k.name}'; t = f'{k.key} {k.bpm}bpm.wav'; b = int(round(240 / k.bpm * 44100)); g = lambda n: rd(f'{F} {n} {t}')[0]
    B, a, c = g('Build'), g('Drop A'), g('Drop B'); x = np.concatenate([B[-2 * b:], a[:4 * b], c[4 * b:]]); x[:400] *= np.linspace(0, 1, 400)[:, None]; x[-300:] *= np.linspace(1, 0, 300)[:, None]; o.append(x); print(f'{sum(map(len, o[:-1])) / 44100 // 60:.0f}:{sum(map(len, o[:-1])) / 44100 % 60:02.0f} {k.name}, {k.style}, {k.key} {k.bpm}')
raw24(O, np.concatenate(o))
