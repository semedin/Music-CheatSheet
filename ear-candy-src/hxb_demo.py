"""python hxb_demo.py PACK OUT.wav: the whole night in one take. Queue, door, then all eight drops, joined by the tempo bridges and nothing else."""
import sys, glob
import numpy as np
from hxb_check import rd
from hxb_build import KITS, LONG, raw24 as write24
D, O = sys.argv[1:3]; f = lambda p: (lambda x: np.repeat(x, 2, 1) if x.shape[1] == 1 else x)(rd(glob.glob(f'{D}/{p}')[0])[0]); parts = [f(f'{LONG["Kallio"]}/*Queue*'), f(f'{LONG["Kallio"]}/*Door*')]
for i, k in enumerate(KITS):
    parts.append(f(f'{LONG[k.name]}/*Drop {("HEL", "BER", "X")[i % 3] if k.name != "Morgen" else "X"} *'))
    if i < 7: b = f(f'3 Tempo Bridges/{k.name} To {KITS[i + 1].name} [A-G]m*.wav'); parts.append(b); print(k.name, round(sum(map(len, parts)) / 44100, 1))
y = np.concatenate(parts); m = 44100 * 3; t = f('2 City FX/Impact Cathedral*')[:m * 2] * .7; y = np.concatenate([y, t * np.linspace(1, 0, len(t))[:, None] ** .5]); print(len(y) / 44100); write24(O, y)
