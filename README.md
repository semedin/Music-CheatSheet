# Fieldwork — Music CheatSheet

Offline tools for writing electronic music (house, techno, trance, garage) in Ableton Live:
MIDI-writing studios, playable sound and drum labs, and field guides that measure what they
argue. Every page is **one self-contained `.html` file** with its own styles, data and Web Audio
synthesis. There is no server, account, install or package manager.

## Forma Arrangement Studio V2

Open [Arrangement Studio](arrangement-studio.html) offline, or choose **Arrange ↗** in the [Idea Studio](index.html) to bring its four-bar source notes into a new arrangement. You can also import the first four bars of a MIDI file from the Instruments tab. The synth preview approximates the rhythm and transition gestures. Samples, audio and plug-ins stay in the original project.

- Choose genre, tempo, target duration and feel, then Generate. Timing rounds to whole 4/4 bars. Drag a section to move it, or drag its right edge to resize. The lock trades bars with the next section, or with the previous one at the end. Click the ruler to seek. Space toggles playback.
- Click a plus or lightning bolt between blocks to select the handoff. Click a recipe for timing and production steps. Add several, change the bar counts, or use the swap button. Transitions belong to the incoming section and stay within the preceding section.
- **Smart stack** replaces the selected transition with a genre-based combination. **Surprise me** picks experimental layers. Choose from 36 production techniques and 120 programmed variations combining 20 sources with six patterns. Slide a lane or its edges in beats. The minus field ends it before the section change. Each layer has mute, intensity and an envelope. Before and After audition the same passage. Use Versions to compare up to eight snapshots locally.
- **Reference** analyzes a steady 4/4 recording locally using Blueprint and X-Ray. It also reads Blueprint v2 JSON. Click a block to hear the source, then apply its structure at your own tempo or the detected tempo. Section labels, timing, tension and instruments are estimates. Energy and space are derived from activity. The original audio stays out of project files.
- Drag curve points or use Section sliders. Click instrument cells to change how much each part plays. Click the title to rename, save or reopen a project. Generation replaces the current timeline and can be undone.
- Export the MIDI guide onto an empty track with no instrument. The Ableton pack includes individual numbered MIDI files, notes, a beat timing CSV, synthesized WAV samples (riser, downlifter and impact), transition triggers, CC 74 envelopes per lane and CC 20–22 for energy, tension and space. Map controllers to instruments or effects in your DAW. An optional experimental Live 11/12 control surface adds named colored clips to an empty arrangement and tries to add section locators if none exist. The script has not been tested in Live. Read its setup instructions and try it in a blank set first. Arranged source notes are also available as multitrack MIDI when a loop is loaded.

To rebuild the self-contained page, run `npm ci` and `npm run build` inside `arrangement-studio-src/`. The project uses the existing Orbit MIDI utilities. Run `npm test` with Python Playwright and Chromium installed, then `node site/check.mjs` from the repository root.

## Forma

Open [Forma](index.html) and press Space. The studio works offline. Browse 51 starting points across seven genre groups below the transport. **Rift** starts with a saturated kick and a rolling low end. Jump to the Build at bar 18 to hear the rise into the drop. **Black Current** pairs a repeating low riff with pitched rumble. **Afterimage** opens with an airy voice texture before the drums enter. **Cut Loose** takes out the low end for six bars, then drops into tech house. **Pressure Drop** keeps the original four-bar kick and bass.

- Pick a 4-bar loop or a 16, 32 or 64-bar arrangement. The lanes follow the playing page. Note and chord edits change the four-bar source phrase. The arrangement varies the accents, entries, omissions and tone. Click the bar numbers to jump and the section name to change its role. Reshape changes the sequence of sections.
- Open a note lane for a larger piano roll. Zoom into a bar with 1–4, adjust time and row height independently, or use Pan and Fit. Drag to draw, move notes, or resize at the right edge. Select a note to set velocity. Right-click or use Erase to delete. Preview the source with Loop or click a beat on the ruler. Solo and With band audition the draft, even when the edited lane is muted. Apply saves it.
- Riser builds into the end of a section. Downlifter trails from its start. Ear candy places short gestures in less crowded bars. Use the section buttons in each editor to change placements. Auto restores the section defaults. Editing Ear candy notes plays your pattern in full in enabled sections. Changing length or reshaping resets placements. The four-bar loop plays the source directly. Older saves open with the three effects muted.
- Kick has its own sound, pattern, mute and level. The Kick editor and Export offer the selected dry one-shot or all 16 kicks as WAVs in a ZIP. Drop a sample into Simpler or map it to MIDI note 36 in a Drum Rack. Use WAV stems to preserve the sound of transitions. The riser and downlifter MIDI clips include pitch bends. Set your instrument’s bend range to ±12 semitones.
- Try combinations auditions three takes at a time at the current tempo and key. More ideas offers the next set. Choose Keep this take or close to restore the previous one. Locks and manual notes protect the source parts. The arrangement can still bring parts in and out.
- Select any bass from Undercut through Plasma for the bass to use Drive and Duck. Drive adds upper harmonics. Duck moves the bass out of the way of each kick.
- Vocal lets you substitute a local audio phrase for the synthesized Voice. Choose a start time and a one-, two- or four-bar repeat. Playback uses the file’s original speed. Use a tempo-matched clip. The audio stays in this tab, so reload it when reopening a saved idea. Export WAV to preserve the sound or load the trimmed phrase on MIDI note 60 in your own sampler.

- Drag the morph pad upward for busier rhythms and to the right for brighter timbres and higher voicings. Drift moves around the pad once per loop.
- Click an instrument icon to mute. Click its sound name to change patches. Select a chord above a bar to change its harmony. Click the notes to edit a part or mix its level. Draw melody replaces the lead with a contour snapped to the key. Tap bass records a one-bar rhythm that follows the chords. Try Knock Code for a pitched, percussive bass sound.
- Lock parts you want to keep, then press N to regenerate the others. Locks hold the pattern and pad settings. Key, chord and swing changes still affect the group. Manual note edits remain at the entered pitches during chord changes. Regenerating a part clears its edits.
- Click the title to rename and press S to save a snapshot in this browser. Undo also restores the idea you had before loading a starting point.
- Open **Mix in Ableton · Track tips** inside Export for optional effects suggestions based on your patches and tempo.
- In Export, choose MIDI clips for separate editable parts, multitrack MIDI for one file, WAV for the audible mix, or stems for the synthesized parts including effects. MIDI carries the timing and velocities. Use your own instruments and a GM-mapped Drum Rack in Live. Set Live to the indicated tempo, unzip the pack and drag clips onto separate tracks at the same bar. The nine individual parts include muted lanes. The mix follows the mute buttons. Stems pass through dynamics separately and may sum differently from the full mix.

The studio uses original Web Audio synthesis, including wordless modeled vowels. No reference recordings are required. The original searchable collection is under [Library](library.html).

## Quick start

1. Keep every file in **one folder**. Pages link to each other by file name.
2. Open **[Library](library.html)** from the studio. It lists every page, the notes and the MIDI packs, with search (<kbd>/</kbd>).
3. The library and tools share a navigation bar. In Forma it is under Fieldwork tools at the bottom. **Home · Motif Studio · Breeder · Arps · Pocket · Basslines · Tech House · V2 Studio · Trance · X-Ray · Blueprint · Transplant · Outside · Hip hop · Drums · Rumble · Sound design · Field guides**.

Use headphones or monitors: several labs work below 150 Hz, where laptop speakers are silent.

## What's here

### Write ideas (MIDI studios)

| Page | What it is | Notes | Built from |
|---|---|---|---|
| [`tidbits.html`](tidbits.html) | **Tidbits, 15 things to steal.** Five basslines, five chord moves and five melodies, dealt one at a time. Each has a one-line reason it works, a piano roll you can drag around, three twists, ten loudness-matched sounds, a WAV loop (just the part, or everything) and MIDI. **Build it out, half blind:** ask for a piece that comes before or after the one you like, swap it with Another like this, or Melt it for something stranger; the 105 pieces are written by hand (two before, three after and two beside each tidbit) and moved into your key, each only sees its neighbours, and the chain exports as one MIDI or WAV. Note names follow Ableton (C3 = MIDI 60). | | hand-edited (tested by `tidbits-tests.mjs`) |
| [`wow.html`](wow.html) | **Wow, the bassline cheat sheet.** A loop editor (draw a bassline and all six sections rewrite themselves), a bank of the 28 rhythms basslines are built from, a crate and share links, and 45 bassline lanes, 27 of them techno (peak-time rumble, warehouse, hypnotic, deep, broken, hard groove, hard techno, reverse bass, acid and hard acid, psy, melodic, rominimal, Detroit, dub, tribal, EBM, ghetto tech, tekno…) and 18 house: 27 from 2025–26 floors (tech house, speed garage warp, afro, Latin tech, log drum, peak-time rumble, hard groove, hard techno, acid and more) and 18 classics and revivals (French filter, 2-step, deep house, Italo, electro house, Detroit, dub techno, EBM, rave hoover, electro, bleep). 149 written ideas plus a generator in the lane's grammar. Every idea is rewritten for six sections of a track: intro, drop, break, build, second drop, outro. Any lane can take any of 58 voices, seven chord movements, three breaks, six fills and five accent shapes; the kick is tuned to the root. A talking filter on the wow notes, a why-it-works sheet and sound recipe per lane, and MIDI and WAV for one section or all 64 bars. | [WOW.md](WOW.md) | `wow-src/` |
| [`breeder.html`](breeder.html) | **Breeder, grow a groove.** Eight whole loops (drums, bassline, riff, chords) in any of Orbit's 14 genres, or bred from your own MIDI. Star the ones that move you and breed: children cross over gene group by gene group (the riff's rhythm from one parent, its notes from the other) and mutate inside the genre's grammar; each slot keeps the best of six candidates for genre fit and difference from its siblings. Locks, drift (a family can migrate to another genre), a family tree, every child's mutation log, lineage MIDI, seamless WAV loops, and straight into Transplant. | [BREEDER.md](BREEDER.md) | `breeder-src/` |
| [`talk.html`](talk.html) | **Talk, tech house bass and hooks.** A formant bass that says wah, ow and yeah: 14 loops that never touch the kick, a generator in the same grammar, and eight moves that keep one loop alive across a 32-bar drop. Then a mic booth: say three words, get eight chart-style hooks (chopped, pitched, stuttered, thrown) that take turns with the bass. MIDI with bend and CCs, WAV stems, syllables for a Drum Rack. | [TALK.md](TALK.md) | `talk-src/` |
| [`pocket.html`](pocket.html) | **Pocket, a foundation for your riff.** Send a riff directly from Orbit with its patch and harmony intact. Riff-derived house foundations or root-led rave support, 16-bar development, bass-step edits, MIDI and WAV stems. | [POCKET.md](POCKET.md) | `pocket-src/` |
| [`orbit.html`](orbit.html) | **Orbit, the arpeggio studio (latest).** Arps, riffs and sequences for 14 genres (333 patterns: 85 tech house, 45 techno incl. sparse three-note riffs, plus the new Dub techno and Detroit techno), each tagged intro, build, break or drop and searchable that way: a note cycle turning against a step pattern, voiced through your key and progression or your own chord MIDI. A measured genre fingerprint with fixes, a cycle counter, a generator, 10 evolution lanes exported as CC, 37 sounds with Serum 2 and Ableton recipes, MIDI and WAV out, **Sounds out** for Simpler and Sampler, and the **Song sketch**: any idea rewritten for intro, build, drop, break, drop 2 and outro, each section measured, played through and exported as one arranged MIDI. | [ORBIT.md](ORBIT.md) | `arp-src/` |
| [`fieldwork-v3.html`](fieldwork-v3.html) | **Motif Studio (V3, latest).** Write a two-bar motif, then grow it into an 8- or 16-bar phrase. 69 styles, 120 artist perspectives, 59 preview voices, 19 drum kits; MIDI and WAV export. | [VERSION-3.md](VERSION-3.md) | `v3-src/` |
| [`trance.html`](trance.html) | **Trance, beyond the ordinary.** All 12 supplied melodies plus 16 studies across eight trance styles, six treatments each (168 sketches) with chords, bass and drums; 24 artist perspectives, 16 sound recipes, arrangement maps, MIDI and ZIP export. | [TRANCE.md](TRANCE.md) | `trance-src/` |
| [`studio-v2.html`](studio-v2.html) | **V2 Studio.** 1,760 recipes across 24 genres and 32 artist profiles; five coordinated parts, 48 instruments, 16 drum kits. | [VERSION-2.md](VERSION-2.md), [ARTIST-STUDIES.md](ARTIST-STUDIES.md) | `v2-src/` |
| [`melody-v2.html`](melody-v2.html) · [`chords-v2.html`](chords-v2.html) · [`bass-v2.html`](bass-v2.html) | The V2 melody, harmony and bass workbenches. | [VERSION-2.md](VERSION-2.md) | `v2-src/` |

### Listen & analyse

| Page | What it is | Notes | Built from |
|---|---|---|---|
| [`outside.html`](outside.html) | **Outside, hear your track everywhere but the studio.** Drop in your mix and walk it through a club night while it plays: the booth, the floor, the sub stack, the back bar, the toilets, the smoking area, the queue, a festival field, the car home, a Bluetooth speaker, a laptop and a phone. Each place is a modelled room and playback system, with synthesised crowds, road noise and doors that swing. A report scores all twelve, says what broke (the bass note, the kick, mono, the gaps in the low end, low-mid build-up) and ranks the fixes as steps in Live. Flip to the studio and back with one key, A/B a reference in the same room, export the report and a WAV of the drop in any place. | [OUTSIDE.md](OUTSIDE.md) | `outside-src/` |
| [`hiphop-drums.html`](hiphop-drums.html), [`hiphop-chords.html`](hiphop-chords.html), [`hiphop-flow.html`](hiphop-flow.html) | **80s/90s hip hop toolkit.** An MPC-style drum machine across six eras (swing, snare push, humanize, chain mode), 4-bar chord and melody ideas per era with a 1995/2026 sound switch, and a Finnish/English rap flow lab that places syllables on the beat, finds rhymes and plays the rhythm over a boom bap loop. Each page exports MIDI as a zip. | [HIPHOP.md](HIPHOP.md) | `hiphop-src/` |
| [`xray.html`](xray.html) | **X-Ray, look inside a reference track.** Drop in an MP3, WAV, FLAC or AAC. Get tempo, key, the arrangement in bars, drum pattern and swing, chords, kick note, LUFS and tonal balance; A/B it loudness-matched against your mix; export a skeleton MIDI for Ableton. | [XRAY.md](XRAY.md) | hand-edited (tested by `xray-tests.mjs`) |
| [`blueprint.html`](blueprint.html) | **Blueprint, the arrangement and every move in it.** Drop in a reference track. Get its arrangement drawn bar by bar, every transition move found (filter sweeps with the cutoff traced, risers, rolls, gaps, delay throws, stutters, tape stops, sidechain, width, fades) and a recipe for each in Live; export it as MIDI with CC74 automation. | [BLUEPRINT.md](BLUEPRINT.md) | `blueprint-src/` |

### Arrange

| Page | What it is | Notes | Built from |
|---|---|---|---|
| [`transplant.html`](transplant.html) | **Transplant, your loop in someone else's arrangement.** Drop in a reference track (or pick one of six shapes) and your loop's MIDI. The reference is measured in the page, and its arrangement is rebuilt on your own parts: each one comes in and out where the reference's lane does (extra layers on phrase lines, where the reference gets fuller), and every move lands on your notes: the roll on your clap, the sweep on your riff as CC74, the throw on your hit, the gap before the drop. A/B it against the reference at the same bar, loudness-matched; see how close the shape is; export arranged MIDI per track, FX audio named by bar, stems and a plan for Live. Blueprint hands its analysis straight over. | [TRANSPLANT.md](TRANSPLANT.md) | `transplant-src/` |

### Drums & low end

| Page | What it is | Notes | Built from |
|---|---|---|---|
| [`drum-library.html`](drum-library.html) | **The Kit, drum studio.** 48 style studies, 192 pattern takes, nine synthesized kits, morph lab, Splice search guidance, MIDI export. | [DRUM-STUDIO.md](DRUM-STUDIO.md) | `drum-library-src/` |
| [`rumble.html`](rumble.html) | **Rumble lab.** 24 sound studies, 10 motion modes, editable sub pattern, one-track Ableton racks, WAV stems. | [RUMBLE.md](RUMBLE.md) | hand-edited |
| [`low-end.html`](low-end.html) | Low End: kick and bass as one instrument. | [V1 guides](FIELD-GUIDES-V1.md) | hand-edited |
| [`groove-cheatsheet.html`](groove-cheatsheet.html) · [`groove-vol2.html`](groove-vol2.html) | Groove (placement, length, velocity) and the Pattern Bank. | [V1 guides](FIELD-GUIDES-V1.md) | hand-edited |

### Sound design

| Page | What it is | Notes | Built from |
|---|---|---|---|
| [`serum-v2.html`](serum-v2.html) | **Sound Design V2 for Serum 2.** 48 recipes, step-by-step builds, eight techno rumble studies, glossary, eight-week course. | [SOUND-DESIGN-V2.md](SOUND-DESIGN-V2.md), [handbook](Serum-2-Sound-Design-Handbook.md) | `sound-design-src/` |
| [`serum.html`](serum.html) | The original Serum 2 guide (the "90% path"). | [V1 guides](FIELD-GUIDES-V1.md) | hand-edited |
| [`patch-lab.html`](patch-lab.html) · [`sampling.html`](sampling.html) | Patch (synth from scratch) and The Cut (sampling and warping). | [V1 guides](FIELD-GUIDES-V1.md) | hand-edited |

### Field guides (V1)

Melody, harmony and playing: [`melody.html`](melody.html), [`chords.html`](chords.html),
[`between.html`](between.html), [`inkey.html`](inkey.html), [`keyboard.html`](keyboard.html).
Arrange and finish: [`arrangement.html`](arrangement.html), [`buildorder.html`](buildorder.html),
[`the-move.html`](the-move.html), [`disco-house-cheatsheet.html`](disco-house-cheatsheet.html).
The original V1 index, with its "I have a problem" table and reading paths, is
[`field-guides-v1.html`](field-guides-v1.html). Every guide is described in
**[FIELD-GUIDES-V1.md](FIELD-GUIDES-V1.md)**.

### MIDI packs

| File | Contents |
|---|---|
| [`Fieldwork-V3-1104-Style-Studies.zip`](Fieldwork-V3-1104-Style-Studies.zip) | 1,104 MIDI files: 552 original ideas, each as melody + full sketch |
| [`Fieldwork-V3-960-Artist-Studies.zip`](Fieldwork-V3-960-Artist-Studies.zip) | 960 MIDI files: 480 artist-perspective ideas, melody + full sketch |
| [`Fieldwork-Trance-168-Sketches.zip`](Fieldwork-Trance-168-Sketches.zip) | 168 four-part trance sketches |
| [`Fieldwork-V2-504-MIDI-Library.zip`](Fieldwork-V2-504-MIDI-Library.zip) | 480 genre clips + 24 five-part sketches |
| [`Fieldwork-V2-Artist-Studies-1312-MIDI.zip`](Fieldwork-V2-Artist-Studies-1312-MIDI.zip) | 1,280 clips + 32 five-part sketches |

## How the folder fits together

```
index.html              ← Forma studio, generated from forma-src/ and arp-src/theory.js
library.html            ← searchable library, generated from site/catalog.mjs
site/catalog.mjs        ← the list of every page, note and MIDI pack, plus the top-bar items
site/build.mjs          ← writes index.html, library.html and the shared top bar into every page and template
site/check.mjs          ← link check: fails on broken links or pages missing from the home page
site/hub.css            ← styles for library.html

*-src/                  ← sources for the generated pages (see table below)
material/               ← source MIDI for trance.html
*.md                    ← release notes, handbooks and the TODO list of pages to build
```

**The library and top bar come from one list.** `site/catalog.mjs` is the only place that
says which pages exist and how they're grouped. `node site/build.mjs` turns it into
`library.html` and writes the same top bar (between `<!-- site-nav:start -->` and
`<!-- site-nav:end -->`) into every root page and every build template. The bar highlights
the current page by itself, so the block is identical everywhere. Top-bar items whose file
isn't in the folder are left out, and home-page cards for missing files show as "not in this
folder yet".

**Some pages are generated. Edit their source, not the HTML:**

| Page(s) | Source | Build |
|---|---|---|
| `studio-v2.html`, `melody-v2.html`, `chords-v2.html`, `bass-v2.html` | `v2-src/` | `node v2-src/build.mjs` (`--pack` also rebuilds the V2 zips) |
| `fieldwork-v3.html` | `v3-src/` | `node v3-src/build.mjs` (`--pack` also rebuilds the V3 zips) |
| `serum-v2.html` | `sound-design-src/` | `node sound-design-src/build.mjs` |
| `drum-library.html` | `drum-library-src/` | `node drum-library-src/build.mjs` |
| `trance.html` | `trance-src/` + `material/` | `node trance-src/build.mjs` (`node trance-src/pack.mjs` rebuilds the zip) |
| `blueprint.html` | `blueprint-src/` + X-Ray's engine from `xray.html` + `transplant-src/handoff.js` | `node blueprint-src/build.mjs` |
| `wow.html` | `wow-src/` | `node wow-src/build.mjs` |
| `outside.html` | `outside-src/` | `node outside-src/build.mjs` |
| `breeder.html` | `breeder-src/` + Orbit's theory, patches, bank and engine + Transplant's loop reader and audio | `node breeder-src/build.mjs` |
| `transplant.html` | `transplant-src/` + X-Ray's and Blueprint's engines + Orbit's theory and patches | `node transplant-src/build.mjs` |
| `pocket.html` | `pocket-src/` + Orbit theory/MIDI helpers | `node pocket-src/build.mjs` |
| `talk.html` | `talk-src/` + Orbit theory/MIDI helpers | `node talk-src/build.mjs` |
| `orbit.html` | `arp-src/` | `node arp-src/build.mjs` |
| `index.html`, `library.html` + top bar everywhere | `forma-src/`, `arp-src/theory.js`, `site/` | `node site/build.mjs` |

Every other `.html` file is edited directly.

## Adding or changing a page

1. Add the `.html` file to the root folder (or its source folder plus a build script that writes it there).
2. Add an entry to a section in `site/catalog.mjs`. Add it to `NAV` as well if it needs a top-bar slot, and add its notes file to `DOCS`.
3. Run `node site/build.mjs`, then `node site/check.mjs`.

After any other page build, run `node site/build.mjs` again. The templates already carry the
top bar, so it's usually a no-op, but it also picks up a page that has just appeared.

## Checks and tests

All of these run with plain Node (no install):

```
node forma-src/test.mjs          # generated music, editing and MIDI round trips
node site/check.mjs              # links, top bar, every page on the home page
node v2-src/test.mjs             # V2 studios
node v3-src/test.mjs             # V3 Motif Studio engine
node drum-library-src/test.mjs   # drum studio
node rumble-tests.mjs            # rumble lab
node tidbits-tests.mjs           # Tidbits: every idea and twist, ranges, MIDI (add --browser to render and drive the page)
node xray-tests.mjs              # X-Ray analysis engine against known answers
node blueprint-src/test.mjs      # Blueprint's move detectors against a planted demo and an effect-free control
node wow-src/test.mjs            # Wow: 149 written and 13,500 generated basslines, the pattern bank on every lane, the editor's normaliser, every option, MIDI
node outside-src/test.mjs        # Outside: filters, rooms, loudness, mono loss, every check, and the seven planted problems found in one demo mix and none in the fixed one
node breeder-src/test.mjs        # Breeder: seeding, the grammar under 2,800 mutations, crossover, locks, selection, drift, exports
node transplant-src/test.mjs     # Transplant: lanes, shapes, Blueprint files, MIDI loops, the arrangement grammar, the analysed demo
node trance-src/test.mjs         # trance room
node talk-src/test.mjs           # Talk: bass grammar, moves, syllables, pitch, hooks, MIDI
node pocket-src/test.mjs         # Pocket responses, timing, import/export and session validation
node arp-src/test.mjs            # Orbit: theory, engine, bank against its genres, generator, export
```

`pocket-src/browser-check.mjs` checks Pocket with Playwright and saves QA artifacts under `/tmp/pocket-qa`. `talk-src/browser-check.mjs` does the same for Talk (`/tmp/talk-qa`), including offline renders of the mix, each part and all eight hooks. `wow-src/browser-check.mjs` does the same for Wow (`/tmp/wow-qa`): playback, lane and section switches, the whole-track mode, offline renders of all 45 lanes, the editor, the pattern bank, the crate, a share link, the option selects, the wow, sub and space knobs, exports and a phone layout. `outside-src/browser-check.mjs` does the same for Outside (`/tmp/outside-qa`): all thirteen places played and measured from the analysers, the door held open, loudness matching, offline renders of every place, a file upload, a reference with its A/B, every download and a phone layout. `breeder-src/browser-check.mjs` does the same for Breeder (`/tmp/breeder-qa`): breeding, bar-synced swaps across tempos, locks, offline renders, exports, a MIDI loop, a reload and the hand-off to Transplant. `transplant-src/browser-check.mjs` does the same for Transplant (`/tmp/transplant-qa`): playback, MIDI upload, painting, offline renders of the drop, the build, the break and every FX, a silent gap, every download, the in-page analysis of the demo track with its A/B, and the hand-off from Blueprint.

`v3-src/browser-check.mjs`, `drum-library-src/browser-check.mjs`,
`sound-design-src/check.mjs`, `trance-src/check.mjs` and `arp-src/browser-check.mjs` (Playwright) drive a real browser and write reports into each `qa/` folder.

## Conventions

- **Offline and standalone.** Every page carries its own CSS, JavaScript and synthesis engine.
  There are no audio files: every sound is synthesized at runtime with the Web Audio API.
  Some pages request Google Fonts and fall back to system fonts when offline; Splice search
  links need a connection.
- **MIDI export** is written byte by byte in JavaScript and downloaded as a `Blob`, so it
  works from `file://`.
- **Saving.** The V2 Studio, drum studio, Rumble, Sound Design V2, Trance, Orbit, Talk and Outside keep sessions, notes or
  favourites in `localStorage`, and several studios export/import session files. The V1
  guides keep everything in memory only.
- **Browsers.** Everything works in current Chrome, Edge, Firefox and Safari. Audio starts
  after the first click or <kbd>space</kbd>. Web MIDI input (`keyboard.html`) needs Chrome or Edge. Talk's microphone needs HTTPS (the GitHub Pages site) or localhost.

## Release history

- **Outside**: the translation check. Twelve modelled places from the booth to a phone speaker, walked while the track plays, with synthesised rooms, walls, doors and crowds; a report that scores each place and ranks the fixes; a reference A/B in the same room. Validated against a demo mix with seven planted problems and the same mix fixed. See [OUTSIDE.md](OUTSIDE.md).
- **Breeder**: grow a groove by interactive evolution on Orbit's genres. Crossover by gene group, mutation inside the genre's grammar, quality-diversity selection, drift with genre migration, locks, a family tree, lineage MIDI, WAV loops, breeding from your own MIDI, and a hand-off to Transplant (which now accepts loops from Breeder). The shared audio player now swaps plans on the next bar line, re-anchored across tempo changes. See [BREEDER.md](BREEDER.md).
- **Transplant**: your loop in someone else's arrangement. A reference track (measured in the page), a Blueprint file or one of six shapes; your loop's MIDI with Drum Racks split by pad; parts that follow the reference's lanes and stack by fullness on phrase lines; every move rebuilt on your notes; a loudness-matched A/B; shape match, change rate and lane fidelity measured; arranged MIDI, FX audio, stems and a plan. Blueprint's JSON is now version 2 (exact beats and lanes per beat) and Blueprint hands its analysis to Transplant. See [TRANSPLANT.md](TRANSPLANT.md).
- **Orbit 1.3**: 333 patterns (154 before): techno from 8 to 45 with sparse drop riffs, tech house from 49 to 85, every genre at least 14, and two new genres, Dub techno and Detroit techno. The **Song sketch** turns any idea into a measured club track, short edit or long journey and exports it as one arranged MIDI. See [ORBIT.md](ORBIT.md).
- **Talk**: the tech house room. A talking formant bass with 14 loops, a generator and eight phrase moves; a mic booth that cuts your line into syllables and gives eight hook treatments; the bass makes room for the vocal, measured. See [TALK.md](TALK.md).
- **Orbit 1.2**: 18 more sounds (short hits and plucks, long pads, swells and held leads), length and section tags, a sound browser, every combo measured for intro, build, break or drop with a section-aware fingerprint, section search and sort in the bank, the generator writing for a section, and 25 new break, build and intro patterns.
- **Orbit 1.1**: Sounds out (WAV one-shots, multisamples, chord stabs, patch pack, seamless loops and stems) and new tools: Turing loops, echo cascades, feels, strum, five more scales, three new pools, Morse rhythms, riff import, live MIDI keyboard, draw on the orbit, autopilot, wild card.
- **Orbit**: the arpeggio studio, with 129 patterns across 12 genres, a measured genre fingerprint, a generator, chord MIDI import and Serum 2 / Ableton recipes. See [ORBIT.md](ORBIT.md).
- **Blueprint**: the arrangement of a reference track and every move in its transitions, validated against a planted demo and an effect-free control. See [BLUEPRINT.md](BLUEPRINT.md).
- **X-Ray**: a reference-track analyser with MP3 support, A/B against your mix and a skeleton MIDI export. See [XRAY.md](XRAY.md).
- **Trance**: a standalone trance writing room and a 168-sketch MIDI pack. See [TRANCE.md](TRANCE.md).
- **V3, Motif Studio**: motif-first phrase writing, 69 styles, 120 artist perspectives and two new MIDI packs. See [VERSION-3.md](VERSION-3.md).
- **Sound Design V2, drum studio, Rumble**: standalone labs with their own notes ([SOUND-DESIGN-V2.md](SOUND-DESIGN-V2.md), [DRUM-STUDIO.md](DRUM-STUDIO.md), [RUMBLE.md](RUMBLE.md)).
- **V2.1, Artist Studies**: 1,280 artist-inspired recipes, 48 instruments and 16 drum kits. See [ARTIST-STUDIES.md](ARTIST-STUDIES.md).
- **V2, the workbenches**: 480 recipes across 24 genres in four studios. See [VERSION-2.md](VERSION-2.md).
- **V1, field guides**: sixteen single-file reference guides with built-in labs. See [FIELD-GUIDES-V1.md](FIELD-GUIDES-V1.md).
