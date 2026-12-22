import { variations, fit } from './lane'
export const genres = {
  'Tech House': 128,
  'Peak Time Techno': 140,
  'Hypnotic Techno': 136,
  'Melodic Techno': 124,
  'Hard Techno': 150,
  'Deep House': 122,
  'Afro House': 120,
  'Progressive House': 126,
  House: 125,
  Techno: 134,
  'Hip-Hop': 90,
  'Boom Bap': 94,
  Trap: 144,
  'Lo-Fi Hip-Hop': 80,
  Drill: 142,
}
export const hip = (g) => /Hip|Bap|Trap|Drill/.test(g)
export const colors = ['#ffb48e', '#ffd679', '#c6b6ff', '#f6a8ce', '#85dfc2', '#99cdfc', '#fb958b', '#c1dc81']
export const ink = ['#eb5d20', '#cf8300', '#8262df', '#da488f', '#09936d', '#327fd9', '#dd4637', '#67981a']
export const instruments = [
  'Kick',
  'Bass / 808',
  'Clap / Snare',
  'Hi-hats',
  'Percussion',
  'Chords',
  'Lead / Sample',
  'Vocals',
  'Atmosphere',
]
export const types = {
  Intro: [
    0,
    26,
    12,
    43,
    '201110001',
    'Tease one sound from the hook through a narrow filter. Leave the low end open.',
  ],
  Groove: [1, 58, 37, 8, '222220101', 'Lock the bass to the kick. Open the hats in the second phrase.'],
  Breakdown: [
    2,
    23,
    57,
    51,
    '000011202',
    'Let the chord tail breathe. Hide the pulse, then hint at it with a short delay.',
  ],
  Build: [3, 71, 94, 15, '102221112', 'Shorten the drum divisions. Trade bass weight for brighter mids.'],
  Drop: [
    4,
    94,
    23,
    3,
    '222222212',
    'Give the kick and bass the first beat alone. Answer the main riff every fourth bar.',
  ],
  Break: [5, 38, 66, 40, '001101122', 'Pull the sub and expose a fragment of the main motif.'],
  Outro: [
    0,
    25,
    11,
    38,
    '201210001',
    'Strip out the hook, then the bass. Leave a clean drum phrase for the next mix.',
  ],
  Verse: [
    5,
    52,
    32,
    14,
    '222211021',
    'Carve a pocket for the vocal. Drop a drum hit under the last word of each couplet.',
  ],
  Hook: [
    4,
    89,
    18,
    6,
    '222212222',
    'Double the lead and widen the backing vocals. Change the last line on the repeat.',
  ],
  Bridge: [2, 41, 73, 28, '011002121', 'Move the sample down an octave and switch to half-time accents.'],
  Switch: [
    6,
    81,
    48,
    13,
    '222122120',
    'Keep the snare as an anchor while changing the bass rhythm and sample.',
  ],
  Peak: [6, 100, 30, 1, '222222212', 'Bring out the counter-rhythm saved for the final payoff.'],
}
export const clamp = (n, l, h) => Math.max(l, Math.min(h, n))
export const clock = (s) => Math.floor(Math.round(s) / 60) + ':' + String(Math.round(s) % 60).padStart(2, '0')
export const uid = () => Math.random().toString(36).slice(2)
export function section(type, bars = 16) {
  const [color, e, t, s, states] = types[type]
  return {
    id: uid(),
    name: type,
    type,
    color,
    bars,
    levels: [e, t, s],
    parts: [...states].map(Number),
    fx: [],
    notes: '',
  }
}
export const ideas =
  `Noise riser|Sweep|4|Lift|Open a high-pass on pink noise over the phrase. Cut the tail a sixteenth before the downbeat.|Layer a reversed breath under the noise. Automate the stereo width from mono to wide, then snap back to mono.
Snare roll|Drums|2|Lift|Double the snare rate from eighths to sixteenths. Leave the last beat empty.|Draw an upward velocity ramp. Pitch only the final three hits up 2, 4 and 7 semitones.
Vacuum drop|Space|1|Wild|Freeze the last chord, then suck it into silence. Let the kick land completely dry.|Bounce a reverb tail, reverse it and fade out fast on beat four. Mute all returns for the first hit.
Filter sweep|Sweep|8|Blend|Gradually thin the outgoing loop. Let the new bass arrive as the filter resets.|Map a high-pass from 30 to 450 Hz. Keep resonance low to protect the kick.
Delay throw|Echo|1|Blend|Send the final syllable to a dotted eighth delay. Let the repeats cross the bar line.|Automate just the last word into a return. Filter the repeats above 400 Hz and ride feedback down.
Kick cut|Space|1|Lift|Pull the kick for the last two beats and bring it back with the bass.|Keep the hats counting. Try cutting the sub half a beat before the kick disappears.
Ghost downbeat|Space|2|Wild|Promise a drop, then play only a tiny closed hat on the one.|Print the full drop to audio. Move its first kick to beat two and fill the hole with room tone.
Tape brake|Pitch|1|Release|Pitch the whole loop down an octave as it grinds to a stop.|Resample one bar. Disable warp and draw a steep descending transposition envelope on the last beat.
Dub tunnel|Echo|4|Blend|Feed a single stab into a filtered quarter-note echo and let it become the next groove.|Automate a notch through the return, keep feedback below runaway and duck the return from the new kick.
Reverse cymbal|Sweep|2|Lift|Reverse an open crash and align its loudest point with the next one.|Cut the original transient off the reversed clip and put a short dry clap at the join.
Triplet detour|Drums|1|Wild|Turn the last four straight hats into six triplets, then snap back to straight time.|Program a temporary 1/8T grid. Keep the kick straight to underline the rhythmic illusion.
Bass handoff|Pitch|2|Blend|Let a sustained root slide into the new bass register.|Glide down a fifth on the last offbeat, ducking the old sub before the new note starts.
Bit crush|Pitch|2|Wild|Reduce a bright loop to digital dust. Reveal full resolution on the next hit.|On a parallel bus sweep sample rate toward 3 kHz, crossfade to it, then hard mute the bus.
Stutter edit|Drums|1|Lift|Retrigger the last vocal consonant in tightening slices.|Slice the consonant to a pad. Repeat at 1/8, then 1/16, then 1/32 with alternating pan.
Reverb bloom|Echo|4|Release|Send the last chord into a long hall while fading the dry signal.|High-pass the return, freeze it for two beats and release as the new motif enters.
Airlock|Space|1|Release|Gate the entire beat to a single inhale before the next phrase.|Use a one-shot breath in place of the last snare. Close the gate just before the one.
Polymeter pivot|Drums|4|Wild|Accent every third sixteenth against the kick. Resolve in unison.|Loop a three-step rim pattern for three bars. In bar four play four even hits.
Sub mirage|Pitch|2|Wild|Fade out the fundamental while leaving its upper harmonics in motion.|Duplicate the bass, saturate and high-pass the copy. Crossfade to the copy and restore the clean low end on the one.
Room switch|Echo|2|Wild|Move from a huge warehouse to a tiny booth in one beat.|Print a long wet drum loop. Swap it with a mono slapback version on the last snare.
Hat exchange|Drums|4|Blend|Trade closed hats for the incoming shaker one offbeat at a time.|Keep the combined level steady. Transfer swing to the new part over four bars.
Rumble drain|Sweep|4|Release|Filter the techno rumble away until only its metallic tail is left.|High-pass the rumble return alone. Mute the source kick for the final beat.
Acid spiral|Sweep|4|Lift|Push the cutoff of a short resonant riff up in uneven steps.|Sequence accents every three steps. Limit the resonance peak and reset the cutoff at the join.
Scratch answer|Pitch|1|Wild|Make the last word scratch an answer to itself.|Alternate forward and reversed eighth slices in Simpler. Pitch the last pair down a fourth.
808 staircase|Pitch|2|Lift|Walk the 808 up in short slides before a deep root note.|Use a mono glide patch with overlapping notes. Keep the last glide short and leave the kick space.
Rhyme pocket|Space|1|Blend|Mute drums under the punchline so the voice leads into the next bar.|Cut on the stressed syllable. Return the snare as a pickup to the new section.
Sample peel|Sweep|4|Release|Strip the beat back to the original sample, including its background noise.|Unmute the unprocessed chop as you close the filter on the resampled beat.
Phantom crowd|Echo|4|Wild|Build a crowd chant from a stack of your own whispered hook.|Offset five takes by 10–40 ms, vary pitch slightly and swell a room send. Kill it on the one.
Inside out|Space|2|Wild|Let the gaps between kick hits trigger a hidden pad.|Feed a muted kick into a sidechain compressor. Remove the kick audio first, then release the pumping pad.
Clap pickup|Drums|1|Blend|Use a low ghost clap just before the main clap to pull the beat forward.|Place a quiet hit a sixteenth early. Alternate the timbre on the next phrase.
Downlifter|Sweep|2|Release|Drop a high noise wash through a closing low-pass into the break.|Shape the fall with a curved envelope and let a short filtered tail cross the join.
Frozen vowel|Echo|2|Lift|Stretch one vowel into a rising pad before the new hook.|Loop 80 ms with crossfades. Open the filter, layer a fifth, and release at the boundary.
False ending|Space|2|Wild|End the track for a beat, including the room tail, then restart in full swing.|Automate a Utility to silence after a decisive stab. Bring back only a pickup hat before the restart.
Tom cascade|Drums|2|Release|Answer the disappearing kick with descending tuned toms.|Tune three toms to root, fifth and octave. Space the last notes farther apart.
Keyhole|Sweep|1|Wild|Collapse the mix into telephone bandwidth, then fling it wide open.|Narrow a band-pass around 1 kHz and sum to mono. Bypass both devices precisely at the join.
Vinyl seam|Echo|2|Blend|Carry a bed of vinyl crackle over a sample change.|Match the noise to the quieter sample. Fade it out after the first snare of the incoming phrase.
Octave shadow|Pitch|4|Blend|Introduce the next riff an octave down, hidden underneath the old one.|Low-pass the duplicate and bring it forward on alternate beats. Replace it with the original on the one.`
    .split('\n')
    .map((line, i) => {
      let [name, kind, b, mood, tip, detail] = line.split('|')
      return { i, name, kind, bars: +b, mood, tip, detail }
    })
ideas.push(...variations.map((v, i) => ({ ...v, i: i + ideas.length })))
export const effect = (i, bars) => fit({ ...ideas[i], bars: bars || ideas[i].bars, id: uid() }, 32)
export function suggestions(a, b, g) {
  let mood = b.levels[0] - a.levels[0] > 18 ? 'Lift' : a.levels[0] - b.levels[0] > 15 ? 'Release' : 'Blend'
  let top = hip(g)
    ? mood === 'Lift'
      ? [23, 13, 22]
      : mood === 'Release'
        ? [25, 7, 24]
        : [24, 34, 10]
    : mood === 'Lift'
      ? [0, 1, 2]
      : mood === 'Release'
        ? [14, 20, 18]
        : [3, 8, 16]
  if (/Techno/.test(g) && mood === 'Lift') top = [21, 1, 17]
  return [
    ...top,
    ...ideas
      .filter((x) => !top.includes(x.i))
      .sort((x, y) => Number(y.mood === mood) - Number(x.mood === mood))
      .map((x) => x.i),
  ].map((i) => ideas[i])
}
export const defaults = {
  genre: 'Tech House',
  bpm: 128,
  target: 300,
  vibe: 'Driving',
  title: 'Midnight Drive',
  tracks: instruments,
}
export function generate(p, random = true) {
  let rap = hip(p.genre),
    fast = /Trap|Drill/.test(p.genre)
  let seq = rap
    ? 'Intro4 Verse16 Hook8 Verse16 Hook8 Bridge8 Hook8 Outro4'
    : 'Intro16 Groove16 Breakdown16 Build16 Drop32 Break16 Peak32 Outro16'
  if (/Techno/.test(p.genre)) seq = 'Intro16 Groove32 Build16 Drop32 Breakdown16 Build16 Peak32 Outro16'
  if (/Deep|Afro|Progressive/.test(p.genre))
    seq = 'Intro16 Groove32 Break16 Drop32 Breakdown16 Build8 Peak24 Outro16'
  let total = Math.round((p.target * p.bpm) / 240),
    unit = total >= 120 ? 8 : total >= 48 ? 4 : 1
  if (total < 55)
    seq = rap ? 'Intro4 Verse16 Hook8 Verse8 Hook8 Outro4' : 'Intro8 Groove8 Build8 Drop16 Outro8'
  else if (random && Math.random() < 0.5)
    seq = rap
      ? seq.replace('Bridge8', 'Switch8')
      : seq.replace('Peak32', 'Build8 Peak24').replace('Build16 Build8', 'Break16 Build8')
  let parts = seq.split(' ').map((item) => section(item.match(/[a-z]+/i)[0], +item.match(/\d+/)[0]))
  let weight = parts.reduce((s, x) => s + x.bars, 0),
    left = total
  parts.forEach((x, i) => {
    let w = x.bars
    x.bars =
      i === parts.length - 1
        ? left
        : clamp(Math.round((w * left) / weight / unit) * unit, unit, left - unit * (parts.length - i - 1))
    left -= x.bars
    weight -= w
    if (rap && x.type === 'Intro') x.parts = [0, 0, 0, 1, 0, 2, 2, 1, 2]
    if (fast) x.parts[3] = 2
    if (/Afro/.test(p.genre)) x.parts[4] = 2
    if (/Melodic|Progressive/.test(p.genre)) x.parts[5] = 2
    if (p.vibe === 'Minimal') {
      x.parts[5] = 0
      x.parts[7] = 0
      x.levels[2] += 12
    }
    if (p.vibe === 'Hypnotic') {
      x.parts[4] = 2
      x.levels[0] = Math.round(30 + 0.55 * x.levels[0])
    }
    if (p.vibe === 'Explosive') {
      x.levels[0] += x.levels[0] > 60 ? 10 : -12
      x.levels[1] += 10
    }
    if (p.vibe === 'Experimental') {
      x.parts.reverse()
      x.levels[2] += 15
    }
    x.parts = p.tracks.map((_, j) => x.parts[j] ?? 1)
    x.levels = x.levels.map((v) => clamp(v + (random ? Math.round(Math.random() * 18 - 9) : 0), 0, 100))
    if (i && i < parts.length - 1 && i % 2 === 1) {
      let idea = suggestions(parts[i - 1], x, p.genre)[random ? Math.floor(Math.random() * 3) : 0]
      if (p.vibe === 'Experimental')
        idea = ideas.filter((a) => a.mood === 'Wild')[
          Math.floor(Math.random() * ideas.filter((a) => a.mood === 'Wild').length)
        ]
      x.fx = [effect(idea.i, Math.min(idea.bars, parts[i - 1].bars))]
    }
  })
  return parts
}
