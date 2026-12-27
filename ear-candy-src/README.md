# Kaamos: ear candy for house and techno

Source for a 574-file sample pack, 12 key kits (1188 files) and 495 speech chops. Everything is synthesised by the Python in this folder: struck and bowed
models, ice dispersion, granular and spectral processing, a spring tank, synthetic rooms. The voices
are the exception: `voice/` holds lines rendered from the Finnish Suopuhe diphone voices (recorded speakers, GNU LGPL,
packaged by Debian/Ubuntu as `festvox-suopuhe-lj` and `-mv`), which `human.py` re-performs. `voice/say.sh` makes them.

The WAVs are not committed, since they come to about 600 MB, and 900 MB for the key kits. To render them (a few minutes on four cores):

```bash
pip install numpy scipy numba pyworld matplotlib
python3 build.py OUT          # everything; add names to render only those, e.g. build.py OUT Railo Kuikka
python3 build.py KITS --keys   # tuned one-shots and riffs in all 12 minor keys
python3 check.py OUT          # length, seams, stray clicks, near-duplicates
python3 demo.py OUT demo.wav  # the pack over a plain groove
```

| File | Role |
| --- | --- |
| `dsp.py` | oscillators, filters, reverb, echo, mastering, export |
| `nature.py` | physical and spectral building blocks |
| `recipes.py`, `recipes2.py`, `recipes3.py` | the sounds; `recipes3.py` is the Kalevala set |
| `human.py`, `voices.py`, `riffs.py` | the voice engine, the sounds made with it, and the sung riffs with their scores |
| `catalog.py` | which sounds ship, in which folder, at which lengths and in which keys |
| `chops.py` | chops of a John F. Kennedy recording you supply: `python3 chops.py RECORDING.wav OUT` |
| `talk.py` | chops and cross-talk from three 1950s recordings you supply, plus the JFK one; usage at the top of the file |
| `talk2.py` | second batch: LSD interview, popularity film, street poll on looks, Bertrand Russell, and everybody together; `--keys` renders its tuned sounds in all 12 minor keys |
| `talk3.py` | third batch: a film on LSD research, every voice together with the Joiku riffs, and 20 words sung on F to play from a keyboard; also has `--keys` |
| `talk4.py` | fourth batch: teenagers in 1966, their answers from the other voices, and 10 more playable words; also has `--keys` |
| `sheet.py` | spectrogram contact sheets |

Format: 24-bit, 44.1 kHz, stereo, true peak at or below -1 dBFS. House material is 126 BPM and techno 135 BPM. Risers, falls and
reverses are performed at several lengths (`LENGTHS`), not stretched. `dsp.DUR` does the same for free-length sounds, `dsp.KEY` moves every tuned note. Tuned files carry
`smpl` root notes and loops carry `acid` tempo tags. Tonal sounds sit in or around F minor, and the note is in the file name. Risers and reverses **end** on the downbeat, so
place the end of the clip there. Downlifters start on it.

# Eramaa: Finnish nature for house and techno

A second pack built with the same tools: wood, rock, water, air, fire, ice, storm and wildlife as raw material for risers, drops, bass, drums, loops, intros and outros.
Nothing in it is recorded.

```bash
python3 eramaa_build.py OUT          # the pack, 385 files, about 80 seconds on four cores; add names to render only those
python3 eramaa_build.py OUT --keys   # its tuned sounds in the three keys (of E, F, G and A minor) they do not have there
python3 eramaa_check.py OUT          # lengths, format, loop seams, clicks, near-duplicates; also takes --keys
```

| File | Role |
| --- | --- |
| `elements.py` | the materials: fire, timber, splinters, creaks, stone, gravel, bubbles, streams, wind, leaves, thunder |
| `eramaa.py` | studio tools (sidechain, gates, resonators) and risers, buildups, drops, downlifters |
| `eramaa2.py` | impacts, reverses, transitions, ear candy, bass, drums |
| `eramaa3.py` | loops, stabs, intros, outros, atmospheres |

# Helsinki x Berlin: one night, two cities

A third pack from the same tools: eight complete drops between 22:47 and 07:20, the bridges between their tempos, and the two cities as instruments.

```bash
python3 hxb_build.py OUT             # 465 WAV and 38 MIDI files, about two minutes on four cores; add parts of names to render only those
python3 hxb_check.py OUT             # exact lengths, peaks, loop seams, stems against the drops, every hook and bass note against its MIDI
python3 hxb_demo.py OUT demo.wav     # all eight drops in one take, joined by the bridges
```

| File | Role |
| --- | --- |
| `hxb_core.py` | ladder filter, drum synths, twelve instruments, the two-language voice engine, loudness-based desk and master, MIDI writer |
| `hxb_kits.py` | the eight kits: scores, stems, hooks in a Helsinki, a Berlin and a shared version |
| `hxb_fx.py` | city FX, tempo bridges, drums made of objects, vocals, ear candy, playable one-shots, atmospheres |
| `voice/say_hxb.sh`, `voice/hxb/` | the raw spoken lines (Festival's Finnish voices, SVOX Pico for German and English) |

Lengths registered in `LOOP` make every filter run round the loop point, so loops close without a fade.

# Sampo: techno and tech house

No vocals, printed loud. Real drummers' timing and recorded instruments go in, kits come out.

- `sampo_core.py`: grooves, recorded instruments, tape and vinyl, record sampling, kicks and basses
- `sampo_crate.py`: eight invented records, written as scores
- `sampo_kits.py`: the ten kits, the desk and a limiter that cannot overshoot
- `sampo_more.py`, `sampo_fx.py`: grooves, basslines, flips, stabs, one-shots, ear candy, effects
- `sampo_build.py OUT [part of a name]`: about 4 minutes for everything; `sampo_check.py OUT`: checks; `sampo_demo.py OUT demo.wav`: the preview
- `sampo/grooves.json`: hits taken from the Groove MIDI Dataset (Google, CC BY 4.0)

Needs `apt install fluidsynth fluid-soundfont-gm sonic-pi-samples` and `pip install soundfile`.
