# Kaamos: ear candy for house and techno

Source for a 308-file sample pack, plus 31 speech chops. Everything is synthesised by the Python in this folder: struck and bowed
models, ice dispersion, granular and spectral processing, a spring tank, synthetic rooms. The voices
are the exception: `voice/` holds lines rendered from the Finnish Suopuhe diphone voices (recorded speakers, GNU LGPL,
packaged by Debian/Ubuntu as `festvox-suopuhe-lj` and `-mv`), which `human.py` re-performs. `voice/say.sh` makes them.

The WAVs are not committed, since they come to about 300 MB. To render them (about a minute and a half on four cores):

```bash
pip install numpy scipy numba pyworld matplotlib
python3 build.py OUT          # everything; add names to render only those, e.g. build.py OUT Railo Kuikka
python3 check.py OUT          # length, seams, stray clicks, near-duplicates
python3 demo.py OUT demo.wav  # the pack over a plain groove
```

| File | Role |
| --- | --- |
| `dsp.py` | oscillators, filters, reverb, echo, mastering, export |
| `nature.py` | physical and spectral building blocks |
| `recipes.py`, `recipes2.py` | the sounds |
| `human.py`, `voices.py` | the voice engine, and the sounds made with it |
| `catalog.py` | which sounds ship, in which folder and at which lengths |
| `chops.py` | chops of a John F. Kennedy recording you supply: `python3 chops.py RECORDING.wav OUT` |
| `sheet.py` | spectrogram contact sheets |

Format: 24-bit, 44.1 kHz, stereo, true peak at or below -1 dBFS. House material is 126 BPM and techno 135 BPM. Risers, falls and
reverses are performed at several lengths (`LENGTHS`), not stretched. Tonal sounds sit in or around F minor, and the note is in the file name. Risers and reverses **end** on the downbeat, so
place the end of the clip there. Downlifters start on it.
