# Kaamos: ear candy for house and techno

Source for a 201-sound sample pack. Everything is synthesised by the Python in this folder: struck and bowed
models, ice dispersion, granular and spectral processing, a spring tank, synthetic rooms. There are no third-party
samples. The spoken words in `voice/` were made with espeak-ng (Finnish voices) and are vocoded or filtered in the pack.

The WAVs are not committed, since they come to about 300 MB. To render them (about a minute and a half on four cores):

```bash
pip install numpy scipy numba matplotlib
python3 build.py OUT          # everything; add names to render only those, e.g. build.py OUT Railo Kuikka
python3 check.py OUT          # length, seams, stray clicks, near-duplicates
python3 demo.py OUT demo.wav  # the pack over a plain groove
```

| File | Role |
| --- | --- |
| `dsp.py` | oscillators, filters, reverb, echo, mastering, export |
| `nature.py` | physical and spectral building blocks |
| `recipes.py`, `recipes2.py` | the sounds |
| `catalog.py` | which sounds ship, and in which folder |
| `sheet.py` | spectrogram contact sheets |

Format: 24-bit, 44.1 kHz, stereo, true peak at or below -1 dBFS. House material is 126 BPM and techno 135 BPM. Tonal
sounds sit in or around F minor, and the note is in the file name. Risers and reverses **end** on the downbeat, so
place the end of the clip there. Downlifters start on it.
