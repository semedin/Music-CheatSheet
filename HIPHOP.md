# 80s/90s hip hop toolkit

Three self-contained pages (no build step; Google Fonts is the only outside request):

| Page | What it is |
|---|---|
| [`hiphop-drums.html`](hiphop-drums.html) | 2-bar drum patterns across six eras, swing, snare push, humanize, chain mode |
| [`hiphop-chords.html`](hiphop-chords.html) | 4-bar chord/melody ideas per era, 1995/2026 sound switch, voicings, rhythms, generators |
| [`hiphop-flow.html`](hiphop-flow.html) | Finnish/English syllable flow lab, rhyme finder, style lenses, verse X-ray, idea generator |

`hiphop-src/midi-export-lib.js` is the MIDI + zip writer that is inlined into each page, kept for reuse.

## Running
Open any page in a browser. Everything plays through the Web Audio API.

## MIDI export
Export MIDI saves a .zip containing separate .mid files (drums, bass, chords, melody or syllables).
On claude.ai it uses the download bridge; opened from this folder it falls back to a plain browser download.

MIDI details: format 1, 96 ticks per quarter, tempo set from the page. Drums use this pad map (Ableton Drum Rack, C1 = 36):
C1 kick, C#1 rim, D1 snare, D#1 clap, E1 bongo, F1 tambourine, F#1 closed hat, G1 shaker, G#1 cowbell, A1 crash, A#1 open hat, B1 ride.
Swing, snare push and strum are baked into the note timing.
The flow lab's syllables file puts one note per syllable (D3 = stressed, C3 = unstressed) with the syllable as a lyric event.

## Notes
- Sounds are synthesised stand-ins; swap in real samples in your DAW.
- Patterns marked "type" are written in the feel of a famous break, not transcribed.
- Style lens texts summarise public interviews and coverage; example lines are original. No third-party lyrics are included.
