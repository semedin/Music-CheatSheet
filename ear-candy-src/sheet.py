"""python3 sheet.py PACKDIR OUTDIR: log-spectrogram contact sheets, for eyeballing the renders."""
import sys, glob, os, numpy as np, wave
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from multiprocessing import Pool
def rd(p):
    w = wave.open(p); b = np.frombuffer(w.readframes(w.getnframes()), np.uint8).reshape(-1, 3).astype(np.int32)
    x = (b[:, 0] | b[:, 1] << 8 | b[:, 2] << 16); x = np.where(x >= 1 << 23, x - (1 << 24), x) / 8388608
    return x.reshape(-1, w.getnchannels())
def page(a):
    k, fs, out = a; fig, ax = plt.subplots(5, 6, figsize=(21, 14))
    for i, q in enumerate(ax.flat):
        if i >= len(fs): q.axis('off'); continue
        x = rd(fs[i]).mean(1); x = x[:44100 * 31]; H = max(124, len(x) // 700); q.specgram(x + 1e-7, NFFT=1024 if H < 1024 else 2 * H, Fs=44100, noverlap=1024 - H if H < 1024 else 0, vmin=-130, vmax=-35, cmap='magma'); q.set_yscale('log'); q.set_ylim(50, 20000)
        q.set_title(os.path.basename(fs[i])[:34], fontsize=9); q.plot(np.arange(0, len(x), 40) / 44100, 700 * 8 ** np.pad(np.abs(x), (0, -len(x) % 40)).reshape(-1, 40).max(1), 'c', lw=.6)
    plt.tight_layout(); plt.savefig(f'{out}/sheet{k}.png', dpi=62); plt.close()
if __name__ == '__main__':
    f = sorted(glob.glob(sys.argv[1] + '/**/*.wav', recursive=True)); Pool(4).map(page, [(k, f[k * 30:k * 30 + 30], sys.argv[2]) for k in range((len(f) + 29) // 30)])
