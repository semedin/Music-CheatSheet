"""SAMPO, the engine. The mill of the Kalevala ground flour, salt and gold out of nothing; this one grinds real things:
  - drummers:    timing and touch of real performances (Groove MIDI Dataset, CC BY 4.0), played on our own drums
  - instruments: recorded instruments (FluidR3, MIT; Sonic Pi samples, CC0) play records that never existed, which are then sampled like old vinyl
Everything else (kicks, basses, synths, the desk) is synthesis from hxb_core."""
import glob, hashlib, json, os, subprocess, struct, zlib
from functools import lru_cache
from hxb_core import *
from hxb_kits import Kit, duck, cverb, cecho, swell, squeal, zap, bottle, can
import hxb_kits
MILL = f'{HERE}/sampo'; TMP = os.environ.get('SAMPO_TMP', '/tmp/sampo_cache'); os.makedirs(TMP, exist_ok=True); SF2 = '/usr/share/sounds/sf2/FluidR3_GM.sf2'; CC0 = '/usr/share/sonic-pi/samples/'


def dsp_fold(x, n):
    y = np.zeros((n, 2))
    for i in range(0, len(x), n): c = x[i:i + n]; y[:len(c)] += c
    return y


# ------------------------------------------------------------------ drummers
GR = json.load(open(f'{MILL}/grooves.json')); GID = {}
for g in GR: GID.setdefault(g['id'], g)
def groove(i): return GR[i] if isinstance(i, int) else GID[i]
def tops(sel, bpm, total, kit, tight_=.55, swing=0., bars=None, human_v=1.):
    """A real performance, retimed: where each hit falls against the grid (scaled by tight_) and how hard it was struck stay the drummer's own.
    kit: {voice: (sound(velocity 0..1), gain, pan)}; returns the mix."""
    h = groove(sel)['hits']; s = 15 / bpm; y = np.zeros((total + N(4), 2)); R = int(np.ceil(total / N(32 * s) - .02))
    for r in range(R):
        for i, late, v, k in h:
            if k not in kit: continue
            fn, g, pn = kit[k]; w = v / 127; w = (.5 + (w - .5) * human_v); x = st(fn(np.clip(w, .08, 1))); t = (r * 32 + i + (swing if i % 2 else 0)) * s + late * tight_; a = N(max(0, t))
            if a >= total: continue
            x = x * np.array([1 - max(0, pn), 1 + min(0, pn)]) * g * (.12 + .88 * w ** 1.35); y[a:a + len(x)] += x[:len(y) - a]
    return dsp_fold(y, total)
def groove_notes(sel, tight_=.55, bpm=128, voices=dict(k=36, s=38, r=37, h=42, p=44, o=46, t1=50, t2=47, t3=43, d=51, b=53, c=49)): return [(i / 4 + late * tight_ * bpm / 60 if i or late > 0 else 0, .2, voices[k], v) for i, late, v, k in groove(sel)['hits'] if k in voices]


# ------------------------------------------------------------------ instruments
def _smf(notes_, prog, ch, bpm, bends=()):
    PPQ = 960; vl = lambda v: bytes([v]) if v < 128 else vl(v >> 7)[:-1] + bytes([(v >> 7) & 127 | 128, v & 127]) if v < 16384 else bytes([v >> 14 & 127 | 128, v >> 7 & 127 | 128, v & 127])
    ev = [(0, 0, b'\xff\x51\x03' + struct.pack('>I', int(round(6e7 / bpm)))[1:]), (0, 1, bytes([0xc0 | ch, prog])), (0, 1, bytes([0xb0 | ch, 91, 0])), (0, 1, bytes([0xb0 | ch, 93, 0])), (0, 1, bytes([0xb0 | ch, 101, 0, 0, 0xb0 | ch, 100, 0, 0, 0xb0 | ch, 6, 12]))]
    for b, l, n, v in notes_: a = int(round(max(0, b) * PPQ)); ev += [(a, 3, bytes([0x90 | ch, int(n), int(np.clip(v, 1, 127))])), (max(a + 1, int(round((b + l) * PPQ))), 2, bytes([0x80 | ch, int(n), 0]))]
    for b, c in bends: q = int(np.clip(8192 + c / 12 * 8191, 0, 16383)); ev.append((int(b * PPQ), 1, bytes([0xe0 | ch, q & 127, q >> 7])))
    b = b''; t = 0
    for a, _, m in sorted(ev, key=lambda e: e[:2]): b += vl(a - t) + m; t = a
    b += vl(int(PPQ * 1)) + b'\xff\x2f\0'; return b'MThd' + struct.pack('>IHHH', 6, 0, 1, PPQ) + b'MTrk' + struct.pack('>I', len(b)) + b
def played(notes_, prog, bpm=120, drums=False, tail=2.5, bends=()):
    """Recorded instruments play a score -> stereo at the working rate. Kept on disk, because the same take is often asked for twice."""
    m = _smf(notes_, prog, 9 if drums else 0, bpm, bends); h = hashlib.md5(m).hexdigest(); p = f'{TMP}/{h}.npy'
    if not os.path.exists(p):
        q = f'{TMP}/{h}_{os.getpid()}'; open(q + '.mid', 'wb').write(m); subprocess.run(['fluidsynth', '-ni', '-q', '-R', '0', '-C', '0', '-g', '0.5', '-r', '88200', '-O', 'float', '-T', 'wav', '-F', q + '.wav', SF2, q + '.mid'], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        import soundfile as sf
        x, r = sf.read(q + '.wav', dtype='float32'); assert r == SR; np.save(q + '.npy', x); os.replace(q + '.npy', p); os.remove(q + '.wav'); os.remove(q + '.mid')
    x = np.load(p).astype(float); end = max(b + l for b, l, _, _ in notes_) * 60 / bpm + tail; x = x[:N(end)]; return x if len(x) >= N(end) else np.concatenate([x, np.zeros((N(end) - len(x), 2))])
@lru_cache(None)
def _hitb(n, v): x = played([(0, 1.5, n, v)], 0, 120, True, 1.); e = np.abs(x).max(1); a = np.argmax(e > .02 * e.max()); x = x[a:]; e = e[a:]; z = np.where(e > 10 ** (-50 / 20) * e.max())[0][-1]; return x[:z + 1] / e.max()
def real(n, v=1., pitch=0., snap=0., drive=1.4, cut_=None, lo=90):
    """A recorded drum or percussion hit, at one of four recorded strengths, never twice at the same pitch. snap sharpens or softens the attack."""
    q = [40, 75, 100, 124][int(np.clip(v * 4, 0, 3.99))]; x = _hitb(n, q); r = 2 ** ((pitch + dsp.rng.normal(0, .12)) / 12); m = int(len(x) / r) - 1; t = np.arange(m) * r; i = t.astype(int); w = (t - i)[:, None]; y = x[i] * (1 - w) + x[np.minimum(i + 1, len(x) - 1)] * w
    y = hp(y, lo, 2)
    if snap: a = np.abs(y).max(1); f = env(a, .0005, .02); s = env(a, .015, .05); y = y * (np.clip((f + 1e-4) / (s + 1e-4), .3, 4.) ** snap)[:, None]
    y = sat(norm(y), drive)
    if cut_: y = y[:N(cut_)] * ar(min(len(y), N(cut_)), .0002, cut_ * .4)[:, None]
    return norm(y)
@lru_cache(None)
def _cc0(name): import soundfile as sf; x, r = sf.read(f'{CC0}{name}.flac', dtype='float32', always_2d=True); x = resample_poly(x.astype(float), 2 if r == 44100 else 147, 1 if r == 44100 else 80, axis=0); e = np.abs(x).max(1); x = x[max(0, int(np.argmax(e > .06 * e.max())) - 60):]; x[:60] *= np.linspace(0, 1, 60)[:, None]; return st(x[:, 0]) if x.shape[1] == 1 else x[:, :2]
def cc0(name, pitch=0., v=1., cut_=None):
    x = _cc0(name); y = semis2(x, pitch + dsp.rng.normal(0, .08)); y = y[:N(cut_)] * ar(min(len(y), N(cut_)), .0002, cut_ * .4)[:, None] if cut_ else y; return norm(y)
def semis2(x, s): r = 2 ** (s / 12); t = np.arange(0, len(x) - 1, r); i = t.astype(int); w = (t - i)[:, None]; return x[i] * (1 - w) + x[i + 1] * w


# ------------------------------------------------------------------ the crate: tape, vinyl, a room
def tape(x, year=1975, wow=1., hiss=1., seed=0):
    """Print a clean take to a record: transformer, tape squash, wow, a small loud room, the needle, and the narrow top of the year it was made."""
    x = st(x); n = len(x); t = np.arange(n) / SR; top = {1965: 7500, 1975: 11000, 1983: 14000}[year]; x = lay(x, verb(x, .45, 1., .45, .9) * .16)[:n]; x = norm(peakeq(peakeq(x, 95, 2.5, .7), 2600, 2.5, .6)); e = env(np.abs(x).max(1), .006, .12); x = x / np.maximum(e / (.22 * e.max()), 1)[:, None] ** .5
    x = sat(norm(x), 1.9); x = norm(x + .12 * x ** 2 - .12 * (x ** 2).mean(0)); dt = wow * (.00042 * np.sin(2 * np.pi * .55 * t + seed) + .00009 * np.sin(2 * np.pi * 6.3 * t) + .00012 * wander(n / SR, 2.)[:n] if len(wander(n / SR, 2.)) >= n else 0); i = np.clip((t + dt - dt[0]) * SR, 0, n - 2); j = i.astype(int); w = (i - j)[:, None]; x = x[j] * (1 - w) + x[j + 1] * w
    x = lp(hp(x, 45, 2), top, 2); x = widen(x, .7); c = crackle(n / SR + .01, 14, 900, 7000)[:n]; h = bp(ns(n / SR + .01)[:n], 400, 7000, 1); return norm(x) + hiss * (.02 * norm(c) + .0016 * h / rms(h) )
def slices(rec, bpm, beats, bars=4):
    """Cut a record in eighths, on its own beat."""
    s = N(30 / bpm); return [rec[i * s:(i + 1) * s] for i in range(int(beats * 2))]
def flip(rec, src_bpm, seq_, bpm, total, pitch=0., swing=0., cutoff=None, gate=.96, res=.12):
    """Sample a record the way house does: seq_ = [(step, length in steps, beat in the record, semitones, gain)]; varispeed, a hard gate, everything else left alone."""
    s = 15 / bpm; y = np.zeros((total + N(2), 2))
    for i, l, b, p, g in seq_:
        r = 2 ** ((pitch + p) / 12); d = l * s * gate; a = N(b * 60 / src_bpm); m = N(d); t = a + np.arange(m) * r; t = t[t < len(rec) - 2]; j = t.astype(int); w = (t - j)[:, None]; x = (rec[j] * (1 - w) + rec[j + 1] * w); x = x * ar(len(x), .0012, min(.02, d * .2))[:, None]; q = N((i + (swing if i % 2 else 0)) * s)
        if q < total: y[q:q + len(x)] += x[:len(y) - q] * g
    y = dsp_fold(y, total)
    if cutoff is not None: y = np.stack([ladder(y[:, c], cutoff, res, .8) for c in (0, 1)], 1)
    return y


# ------------------------------------------------------------------ kicks and basses
def kick3(m=29, d=.4, punch=1., drive=2., click=1., tail=.3, knock=0., air_=.3, seed=0):
    """A kick in four layers, each with its own job: sub (one clean note), chest (a fast fall through 150 Hz), knock (a real drum's wood), click (felt on skin)."""
    t = T(d); f0 = hz(m); f = f0 * (1 + 7.5 * punch * np.exp(-t / .0042) + 2.1 * punch * np.exp(-t / .019) + .25 * np.exp(-t / .07)); w = 2 * np.pi * np.cumsum(f) / SR; y = np.sin(w - w[0]); hold = np.clip(t - .045, 0, None) / tail; e = np.exp(-(hold ** 1.35) * 2.2) * ar(len(t), .0003, .04); y = y * e
    b = tube(y, drive, .22); lowpart = lp(y, 85, 2); y = .55 * norm(lowpart) + .75 * norm(hp(b, 40, 1)); 
    k = _hitb(36, 124).mean(1); k = hp(k[:N(.05)], 700, 2) * np.exp(-T(len(k[:N(.05)]) / SR + .001)[:len(k[:N(.05)])] / .008); y[:len(k)] += norm(k) * .5 * click
    if knock: z = bp(tube(np.sin(w * 2.02), 4.), 160, 1400, 1) * np.exp(-t / .03); y += norm(z) * .4 * knock
    h = hp(noise(.03), 5500, 2) * np.exp(-T(.03) / .0035); y[:len(h)] += norm(h) * .26 * click * (1 + air_); y = peakeq(peakeq(norm(y), 330, -5, .8), 4200, 2.5, .8); y = clip(norm(y), 1.35); return norm(y) * ar(len(t), .0002, .03)
def hardkick(m=29, d=.4, drive=6., tone=1., tail=.3):
    """Techno, hard: the kick through three generations of overdrive with an equaliser between each, and the sub kept out of the fire."""
    x = kick3(m, d, 1.25, 2.4, 1.2, tail, .5); y = x
    for f, g, dr in ((110, 5, .5), (420, 4 * tone, .7), (1900, 3, .6)): y = norm(peakeq(norm(y), f, g, .8)); y = np.tanh(drive * dr * y + .1) - np.tanh(.1)
    y = lp(hp(y, 95, 2), 7500, 1); s = lp(x, 95, 2); y = norm(s) * .8 + norm(y) * .62 * np.exp(-T(d) / (tail * 1.1)); return norm(clip(norm(y), 1.3)) * ar(len(y), .0002, .03)
def _filt(y, c, res, dr=1.4): return ladder(y, c, res, dr)
VOW = dict(a=(730, 1090, 2440), e=(480, 1720, 2500), i=(300, 2200, 2950), o=(460, 800, 2450), u=(310, 760, 2250), w=(280, 600, 2200), ae=(660, 1700, 2400))
def talkbass(m, d, v, say_='wao', bite=1.):
    """The bass that talks: a pulse and a saw through the three resonances of a mouth that opens and shuts, driven hard, over an untouched sub."""
    r = .05; n = d + r; t = T(n); f = np.full(len(t), hz(m)); src = .6 * pulse(f, .32) + .7 * saw(f * 1.003) + .4 * pulse(f * 2.004, .25); vs = [VOW[k] for k in (['ae' if c == 'A' else c for c in say_])]; u = np.clip(t / max(.09, min(d, .28)), 0, 1) * (len(vs) - 1); y = 0
    for j, (g, q) in enumerate(((1., 7), (.8, 9), (.35, 10))): c = np.exp(np.interp(u, np.arange(len(vs)), [np.log(w[j]) for w in vs])); y = y + g * svf(src, c, q, 'bp')
    y = norm(tube(norm(y), 3.2 * bite)) + .35 * norm(ladder(src, 300 + 2500 * v * np.exp(-t / .07), .2, 1.5)); y = norm(hp(y, 110, 2)); s = np.sin(2 * np.pi * hz(m) * t); return (y * .62 + tube(s, 1.3) * .8) * aenv(d, .002, .2, .62, r) * (.55 + .45 * v)
def fingerbass(m, d, v, prog=33, drive=2.6, bright=1.):
    """A recorded bass guitar, sent through a filter with an envelope and an amplifier, with a sine under it for the club."""
    x = played([(0, d * 2 + .02, m if m >= 28 else m + 12, 60 + int(64 * v))], prog, 120, tail=.12).mean(1); a = np.argmax(np.abs(x) > .02 * np.abs(x).max()); x = x[max(0, a - 20):]; n = N(d + .06); x = np.concatenate([x, np.zeros(max(0, n - len(x)))])[:n]; t = np.arange(n) / SR
    y = ladder(norm(x), 1100 * bright + 6500 * bright * v * np.exp(-t / .09), .2, 1.6); y = tube(norm(y), drive); s = np.sin(2 * np.pi * hz(m) * t); return (norm(hp(y, 75, 1)) * .75 + s * .62 * np.clip(t / .004, 0, 1)) * aenv(d, .001, .5, .8, .06)[:n] * (.5 + .5 * v)
def millbass(m, d, v, seed=1):
    """Ground three times: FM growl -> overdrive -> played back slower through a moving comb -> overdrive again. Sub stays clean."""
    r = .06; n = d + r; t = T(n); f = hz(m); w = 2 * np.pi * f * t; i = 1.5 + 3.5 * v * np.exp(-t / .1); y = np.sin(w + i * np.sin(w * .5 + .6 * np.sin(w * 1.5)) + 1.2 * np.sin(2 * w)); y = np.tanh(3 * y); c = 500 + 2600 * v * np.exp(-t / .12) + 300 * np.sin(2 * np.pi * 3 * t); y = .5 * y + .9 * svf(y, c, 3.2, 'bp'); y = np.tanh(2.6 * norm(y)); y = y - .5 * np.interp(t - .0011 - .0007 * np.sin(2 * np.pi * 1.7 * t + seed), t, y); y = norm(bp(y, 115, 6500, 1)); return (np.tanh(1.8 * y) * .6 + .85 * np.sin(w)) * aenv(d, .002, .25, .6, r) * (.55 + .45 * v)
def pluckbass(m, d, v): r = .08; n = d + r; t = T(n); f = np.full(len(t), hz(m)); o = saw(f) + .6 * pulse(f * .999, .3); y = ladder(o, hz(m) * 2 + 3800 * v * np.exp(-t / .035) + 500 * np.exp(-t / .2), .42, 2.); return (norm(tube(norm(y), 2.8)) * .6 + .8 * np.sin(2 * np.pi * hz(m) * t)) * aenv(d, .001, .12, .4, r) * (.5 + .5 * v)
