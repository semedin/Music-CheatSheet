"""Short sung riffs: joik-like syllables and lines from the Kalevala, on the grid and in F minor.
Every melody ships dry (mono, exact length) and produced (a seamless loop)."""
import re
import numpy as np
import dsp
from dsp import *
from nature import *
from human import riff
from recipes import snd, raw, E, cut
from recipes2 import chord, ns, comb, stab, scatter, H, Q

SCALE = (53, 55, 56, 58, 60, 61, 63)        # F natural minor
RIFFS = {}


def third(score, steps=2):
    """Diatonic harmony: move every note up by scale steps."""
    grid = sorted(m + 12 * o for m in SCALE for o in range(-3, 4))
    def f(m):
        n = int(m[1]); i = min(range(len(grid)), key=lambda j: abs(grid[j] - n)); return '=' + str(grid[i + steps])
    return re.sub(r'=(\d+)', f, score)


def song(name, desc, bpm, beats, lead, **k):
    """lead: [(recording, score), ...]; the decorated function dresses it."""
    def sing_(shift=0, seed=0, tr=None, **o):
        if seed: dsp.reseed(dsp.rng.integers(2 ** 31) + seed)
        ls = [(s, tr(q) if tr else q, dict(k, **v)) for s, q, v in ((*l, {})[:3] for l in lead)]
        x = [riff(s, q, bpm, beats * 4, **{**kw, **o, 'shift': shift}) for s, q, kw in ls]; y = np.zeros(max(len(v) for v in x))
        for v in x: y[:len(v)] += v
        return y
    def w(fn):
        snd(name + '_dry', desc + ' Dry Fm', 'dry', beats=beats, bpm=bpm)(lambda: sing_())
        snd(name, desc + ' Fm', 'loop', beats=beats, bpm=bpm)(lambda: fn(sing_)); RIFFS[name] = lead, k, bpm, beats; return fn
    return w


def stack(v, width=.65, g=.5, **o):
    """Lead plus two re-sung doubles: real differences in timing and pitch, not copies."""
    return mix((v(), 0), (pan(v(seed=11, **o), -width), .011, g), (pan(v(seed=12, **o), width), .017, g))
def pump(x, bpm, depth=.6):
    """Sidechain breathing on every beat."""
    p = (T(len(x) / SR + .01)[:len(x)] * bpm / 60) % 1; return E(st(x), 1 - depth * np.exp(-p * 5))


# --------------------------------------------------------------- house, 126
@song('Kaukomieli', 'Swaggering Joik Hook', 126, 4, [('helei_m', '0@0+3=53^ 1@3+3=56 2@6+2=58_ 3@8+3=56 4@11+3=53 5@14+2=51')], scale=.98, breath=.14, tilt=1.6, rough=.08)
def _(v):
    y = mix((stack(v), 0), (pan(v(shift=12, seed=5, breath=.5, scale=1.06), .1), .005, .28)); return verb(echo(sat(y, 1.6), H * .75, .4, 4, .22, 500, 4500), 1.1, .16, .4, 1.1)

@song('Pohjan_Neito', 'Bright Northern Maiden Hook', 126, 8, [('nana', '0@0+2=72 1@3+3=72 2@6+4=75_ 3@11+2=72 4@13+3=70 0@16+2=68 1@19+3=68 3@22+4=70_ 5@27+4=65~')], breath=.28, tilt=1.2, scale=1.02)
def _(v): return verb(echo(sat(mix((stack(v), 0), (v(tr=lambda s: third(s, 2), seed=7, breath=.5), .008, .35)), 1.4), H * .75, .42, 5, .24, 500, 5500), 1.7, .22, .25, 1.3)

@song('Vakavanha', 'Kalevala Opening Line House Chant', 126, 8, [('vaka', '0@0+2=53 1@2+2=55 2@4+2=56 3@6+2=58 4@8+3=60_ 5@11+2=58 6@13+3=56^ 7@16+7=53~')], scale=.95, breath=.15, tilt=1.4, rough=.1)
def _(v):
    y = mix((stack(v), 0), (v(shift=-12, seed=3, scale=.88, breath=.25), .01, .45), (v(tr=lambda s: third(s, 4), seed=4, breath=.4), .014, .22)); return verb(sat(mix((y, 0), *[(raw('Taikarumpu'), b * H, .16) for b in (0, 3, 4, 6.5)]), 1.6), 2., .22, .5, 1.5)

@song('Mieleni', 'Rune Song in Five Over Four', 126, 10, [('mieleni', '0@0+2=65 1@2+2=67 2@4+2=68 3@6+2=70 4@8+2=72 5@10+2=70 6@12+4=68^ 7@16+4=67'), ('aivoni', '0@20+2=72 1@22+2=72 2@24+2=70^ 3@26+2=68 4@28+2=70 5@30+4=67 6@34+5=65~')], breath=.2, tilt=1., scale=1.0, vib=.2)
def _(v): return verb(mix((stack(v, .5, .35), 0), *[(kantele(hz(m), 2., .5, 1.6), t * H, .3) for t, m in ((0, 53), (2, 60), (3, 56), (5, 48), (7, 55), (8.5, 53))]), 2.2, .24, .4, 1.5)

@song('Karjankutsu', 'Cattle Call Yodel Across the Lake', 126, 8, [('hoja', '0@0+3=72_ 1@3+8=77y 2@12+3=80 3@15+7=77f')], breath=.16, tilt=2.6, scale=1.04, vib=.2)
def _(v): y = pan(v(), -.2); return verb(echo(mix((y, 0), (lp(pan(v(seed=9), .8), 2200), H * 1.5, .25)), H * 1.5, .5, 4, .3, 500, 3000), 4., .42, .5, 2.4, .05)

@song('Ainon_Laulu', 'Slow Drowning Lullaby', 126, 16, [('nana', '0@0+6=68_ 1@6+6=72 2@12+12=75~ 3@28+4=72^ 4@32+6=70 0@38+6=68 5@44+14=65~')], breath=.45, tilt=-.3, scale=1.0, vib=.4, legato=1.)
def _(v):
    y = stack(v, .7, .45); hi = verb(v(shift=12, seed=8, breath=.8), 3., .8, .2); return verb(chorus(mix((y, 0), (rev(rev(hi)), .02, .16), (v(tr=lambda s: third(s, -3), seed=6, breath=.5), .02, .3)), .3, .003, .01, .4), 3.4, .4, .3, 1.9, .03)

@song('Kyllikki', 'Flirty Pickup Hook', 126, 4, [('hoja', '0@0+2=72^ 1@3+2=75 2@6+3=77_ 3@10+4=72f')], breath=.3, tilt=1., scale=1.08)
def _(v):
    y = v(); c = [(pan(y[N(6 * H / 4):N(9 * H / 4)] * ar(N(9 * H / 4) - N(6 * H / 4), .002, .02), p), t * H / 4, g) for t, p, g in ((13, -.7, .45), (14, .7, .4), (15, 0, .3))]
    return verb(echo(sat(mix((stack(v), 0), *c), 1.5), H * .5, .4, 5, .24, 600, 6000), 1.3, .2, .25, 1.2)

@song('Ilmatar', 'Airy Sixteenth Vocal Arp', 126, 4, [('nana', '0@0+2=65 2@2+2=72 1@4+2=68 3@6+2=75 4@8+2=72 5@10+2=77_ 2@12+2=70 4@14+2=72')], breath=.55, tilt=.2, scale=1.05, legato=.7, glide=.01)
def _(v): y = v(); return verb(echo(mix((pan(y, .8 * np.sin(2 * np.pi * T(len(y) / SR + .01)[:len(y)] / H / 2)), 0), (v(shift=12, seed=4, breath=.8), .006, .3)), H * .75, .55, 6, .36, 700, 7000), 2.4, .32, .15, 1.4)

@song('Vellamo_Laulu', 'Sliding Water Maid Run', 126, 4, [('helei', '2@0+3=80 1@3+1=77 4@4+3=75_ 5@7+5=72~ 0@12+2=68^ 3@14+2=70')], breath=.34, tilt=.8, scale=1.0, glide=.03)
def _(v): y = stack(v); w = warp(y, 1 + .012 * np.sin(2 * np.pi * 126 / 60 * T(len(y) / SR + .01)[:len(y)])); return verb(echo(chorus(w, .8, .003, .009, .5), H * .75, .5, 5, .3, 500, 4200), 2., .28, .3, 1.4)

@song('Marjatta', 'Soulful Long Note Answer', 126, 8, [('helei', '0@2+2=72 1@4+3=75_ 2@8+9=77~ 4@18+3=75 5@21+8=72~')], breath=.3, tilt=1.3, scale=.98, vib=.45, glide=.03)
def _(v):
    y = mix((stack(v, .7, .4), 0), (v(tr=lambda s: third(s, -2), seed=21), .013, .4), (v(tr=lambda s: third(s, -4), seed=22), .019, .35)); return verb(pump(sat(y, 1.4), 126, .35), 2.6, .3, .35, 1.6)

@song('Lauloi', 'Singing Match Boast', 126, 8, [('lauloi', '0@0+3=60_ 1@3+3=63 2@6+2=65^ 3@8+3=63 4@11+3=60 5@14+2=58 6@16+3=60^ 7@19+6=53~')], scale=1.0, breath=.14, tilt=2., rough=.14)
def _(v): y = stack(v, .6, .4); return verb(echo(sat(mix((y, 0), (vocode(v(seed=2), chord((53, 60, 63, 67), 8 * H + 1, .14) + .08 * ns(8 * H + 1), 24), 0, .35)), 1.5), H * .75, .42, 4, .2, 450, 4500), 1.4, .18, .4, 1.2)

# --------------------------------------------------------------- techno, 135
@song('Lemminkainen', 'Offbeat Yodel Hook', 135, 4, [('jola', '0@2+2=53 1@4+1=53 2@6+3=56^ 3@10+2=53 1@12+1=51 5@13+3=53y')], scale=.94, breath=.16, tilt=2., rough=.22)
def _(v): y = v(); return verb(echo(sat(mix((stack(v, .7, .35), 0), (crush(y, 7, 11000), 0, .2)), 2.2), Q * .75, .55, 6, .3, 400, 3200, True, 1.6), 1.2, .18, .55, 1.2)

@song('Sammon_Taonta', 'Forge Work Chant', 135, 4, [('sampo', '0@0+2=53 1@2+2=53 0@6+2=53 1@8+2=56^ 0@10+1=53 1@11+1=53 0@12+2=51 1@14+2=53')], scale=.86, breath=.14, tilt=2.2, rough=.4, vib=0)
def _(v):
    y = mix((stack(v, .8, .6, scale=.93), 0), (v(shift=-12, seed=31, scale=.8), .008, .5), (v(shift=7, seed=32), .012, .2)); return verb(sat(mix((y, 0), *[(raw('Vasara'), t * Q / 4, .22) for t in (4, 12)]), 2.4), 1.5, .24, .6, 1.6)

@song('Karhunpeijaiset', 'Bear Feast Men Shout', 135, 4, [('hoja_m', '2@0+3=53 3@4+3=56_ 0@8+2=53 3@12+4=51f')], scale=.95, breath=.2, tilt=3., rough=.3, vib=0, human=.008)
def _(v):
    o = [(pan(v(seed=40 + i, scale=s, human=.016, breath=.25), p), t, .5) for i, (s, p, t) in enumerate(((.84, -.8, .012), (.9, .8, .02), (.99, -.4, .006), (1.06, .45, .026), (.8, 0, .016)))]; return verb(sat(mix((v(), 0), *o, *[(raw('Taikarumpu'), b * Q, .4) for b in (0, 1, 2, 3)]), 2.2), 1.9, .26, .6, 1.8)

@song('Kullervo_Laulu', 'Dark Phrygian Drone Chant', 135, 8, [('jola', '0@0+6=53 2@6+2=54 3@8+6=53 5@14+2=51 0@16+6=53 2@22+2=54^ 1@24+2=56 3@26+5=54f')], scale=.84, breath=.22, tilt=1.6, rough=.3, vib=.1, legato=1.)
def _(v): y = mix((stack(v, .6, .4), 0), (v(shift=-12, seed=3, scale=.76, breath=.35), .012, .6)); return verb(sat(mix((y, 0), (comb(y, hz(41) * np.ones(len(y)), .8), 0, .12)), 2.6), 2.6, .3, .65, 2.)

@song('Louhen_Kutsu', 'Witch Queen Summons', 135, 8, [('louhi', '0@0+2=65 1@2+4=66f 2@8+2=65 3@10+1=65 4@11+3=68 5@14+2=66 6@16+3=65 7@20+7=60~f')], scale=.92, breath=.24, tilt=1.6, rough=.12)
def _(v): y = v(); r = ring(y, 87) ; return verb(echo(sat(mix((stack(v, .8, .4), 0), (v(shift=-12, seed=3, scale=.82), .01, .4), (r, 0, .2)), 2.), Q * .75, .5, 6, .28, 350, 3000, True, 1.5), 2.6, .3, .5, 1.8)

@song('Kultarinta', 'Clipped Yelp Sequence', 135, 4, [('hoja', '0@0+1=65 1@3+1=77 2@4+1=65 0@6+1=68 3@8+1=80 2@11+1=65 0@12+1=63 1@14+2=65y')], breath=.2, tilt=1.8, scale=1.1, vib=0, glide=.008, legato=.8)
def _(v): y = v(); return verb(echo(sat(mix((pan(y, -.15), 0), (crush(v(shift=-12, seed=3), 6, 9000), 0, .25)), 2.), Q * .75, .62, 8, .42, 600, 4500, True, 1.4), 1.1, .18, .35, 1.1)

@song('Tapiola', 'Forest Call and Response', 135, 8, [('jola', '0@0+2=53 1@2+2=56 2@4+4=60^ 3@16+2=60 1@18+2=58 5@20+4=56f', dict(scale=.92, rough=.15, breath=.15)), ('helei', '0@8+2=72 1@10+2=75 2@12+4=72~ 3@24+2=70 4@26+2=68 5@28+4=65f', dict(scale=1.05, breath=.35))], tilt=1.4)
def _(v): return verb(echo(sat(mix((stack(v, .75, .45), 0), *[(raw('Kelo'), t * Q / 4, .15) for t in (6, 14, 22, 30)]), 1.7), Q * .75, .45, 5, .28, 450, 3800), 2.4, .3, .45, 1.8)
