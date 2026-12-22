// Timeline units are quarter-note beats, with zero at the next section.
export const shapes = ['Linear', 'Late', 'Early', 'Pulse', 'Fall', 'Arch']
const range = (n, l, h) => Math.max(l, Math.min(h, n))
export function fit(f, bars) {
  const len = range(Number.isFinite(f.bars) ? Math.round(f.bars * 4) : 4, 1, Math.min(128, bars * 4))
  return {
    ...f,
    bars: len / 4,
    lead: range(Number.isInteger(f.lead) ? f.lead : 0, 0, bars * 4 - len),
    power: range(Number.isFinite(f.power) ? Math.round(f.power) : 100, 0, 100),
    shape: shapes.includes(f.shape) ? f.shape : 'Linear',
    mute: f.mute === true,
  }
}
export const span = (f) => f.bars + (f.lead || 0) / 4
export const live = (f) => !f.mute && f.power !== 0
export function envelope(shape, t) {
  return shape === 'Late'
    ? t * t
    : shape === 'Early'
      ? Math.sqrt(t)
      : shape === 'Pulse'
        ? (0.2 + 0.8 * t) * (0.6 - 0.4 * Math.cos(8 * Math.PI * t))
        : shape === 'Fall'
          ? 1 - t
          : shape === 'Arch'
            ? Math.sin(t * Math.PI)
            : t
}
export function activity(f, remaining) {
  const d = remaining - 4 * (f.lead || 0)
  if (!live(f) || d < 1 || d > f.bars * 16) return null
  const step = f.bars * 16 - d
  const r = (step + 1) / (f.bars * 16)
  const amount = envelope(f.shape, r)
  return { step, d, r, amount, gain: ((f.power ?? 100) / 100) * (0.32 + 0.68 * amount) }
}
export function gate(f, remaining, lane) {
  const x = activity(f, remaining)
  if (!x) return 1
  if (
    (f.i === 5 && lane < 2 && x.d <= 8) ||
    (f.kind === 'Space' && x.d <= Math.min(8, Math.ceil(f.bars * 4)))
  )
    return 1 - (f.power ?? 100) / 100
  return 1
}
const sources = [
  ['Rim', 37, 'Drums', 'Put a woody rim on a Drum Rack pad. Shorten its decay to 70 ms.'],
  ['Glass', 81, 'Echo', 'Freeze a struck glass, trim the attack and add a dotted eighth Echo at 20% wet.'],
  ['Rail', 56, 'Drums', 'Cut a metallic knock to 90 ms and tune it down seven semitones.'],
  ['Breath', 76, 'Sweep', 'Chop an inhale at its loudest point. Sweep Auto Filter from 600 Hz to 7 kHz.'],
  ['Vinyl', 42, 'Drums', 'Gate a crackle sample to the hats. Pan alternate grains left and right.'],
  [
    'Acid',
    48,
    'Pitch',
    'Set a saw to mono with 45 ms glide. Push filter resonance to 35% and open the cutoff.',
  ],
  ['Sub', 33, 'Pitch', 'Use a sine with a 90 ms pitch drop. Sidechain it to the kick and keep the sub mono.'],
  [
    'Vowel',
    64,
    'Echo',
    'Loop 60 ms from a vowel in Simpler. Use 12 ms fades and a filtered ping-pong delay.',
  ],
  [
    'Clap',
    39,
    'Drums',
    'Layer a dry clap over a 30 ms room return. Keep only the high layer for quiet hits.',
  ],
  ['Tom', 45, 'Drums', 'Tune the floor tom to the root. Shorten its tail until the kick stays clear.'],
  ['Shaker', 70, 'Drums', 'Cut every second transient softer and delay the quiet hits by 13 ms.'],
  ['Air', 82, 'Sweep', 'Band-pass a hiss sample and map velocity to the center frequency from 2 to 9 kHz.'],
  ['Bell', 72, 'Pitch', 'Set a short FM bell to a 2.01 carrier ratio. Map velocity to modulation depth.'],
  ['Kick tail', 36, 'Pitch', 'Print the rumble, remove its attack and pitch it as a new bass instrument.'],
  [
    'Chord',
    60,
    'Echo',
    'Bounce a minor stab. Use a high-passed feedback return at 28% with a three-sixteenth delay.',
  ],
  ['Tape', 55, 'Pitch', 'Resample the last synth stab. Disable warp and shorten the release to 80 ms.'],
  [
    'Laser',
    84,
    'Sweep',
    'Use a resonant band-pass on a click. Map a 110 ms envelope to drop the cutoff two octaves.',
  ],
  ['Water', 69, 'Echo', 'Pitch a water droplet to the fifth and send it into a 1.4 second hall.'],
  ['Brush', 40, 'Drums', 'Reverse a brushed snare. Offset the sample start so the peak lands on the grid.'],
  ['Phone', 67, 'Sweep', 'Print a vocal through a narrow 1.2 kHz band-pass and saturate the midrange.'],
]
const patterns = [
  [
    'ratchet',
    'Lift',
    2,
    'Late',
    'Double the repeats in the second half and leave the last sixteenth empty.',
    [0, 4, 8, 12],
    [0, 2, 4, 6, 8, 10, 11, 12, 13, 14],
  ],
  [
    'orbit',
    'Wild',
    3,
    'Pulse',
    'Run a three-step loop against straight kicks. Reset it on the new downbeat.',
    [],
    [],
  ],
  [
    'relay',
    'Blend',
    4,
    'Arch',
    'Trade a two-hit call with a quieter answer that lands an eighth early.',
    [0, 3, 10, 14],
    [2, 5, 8, 11],
  ],
  [
    'dissolve',
    'Release',
    2,
    'Fall',
    'Space the hits farther apart until the last repeat disappears into the room.',
    [0, 1, 3, 6, 10, 15],
    [3, 12],
  ],
  [
    'mirror',
    'Wild',
    2,
    'Early',
    'Reverse the onset order halfway through and answer the last hit an octave up.',
    [0, 3, 4, 7, 11],
    [4, 8, 11, 12, 15],
  ],
  [
    'skip',
    'Lift',
    1,
    'Linear',
    'Accent a 3–3–2 pattern, then insert a quiet pickup on the last sixteenth.',
    [0, 3, 6, 8, 11, 14, 15],
    [0, 3, 6, 8, 11, 14, 15],
  ],
]
export const variations = sources.flatMap(([voice, note, kind, setup], index) =>
  patterns.map(([style, mood, bars, shape, tip], pattern) => ({
    name: voice + ' ' + style,
    kind,
    mood,
    bars,
    shape,
    tip,
    pattern,
    note,
    voice,
    index,
    detail:
      setup +
      ' ' +
      (pattern === 1
        ? 'Use a three-sixteenth loop with accents on every fourth hit.'
        : 'Place hits on sixteenths ' +
          patterns[pattern][5].map((n) => n + 1).join(', ') +
          ' in the opening bar.') +
      ' Use the exported transition MIDI to drive the rhythm and CC 74 to shape the motion.',
  })),
)
export function strike(f, x) {
  if (f.pattern == null) {
    if (f.kind !== 'Drums') return null
    let spacing = f.i === 16 || f.i === 32 ? 3 : f.i === 28 ? 8 : x.r > 0.72 ? 1 : x.r > 0.35 ? 2 : 4
    if (x.step % spacing !== 0) return null
    return {
      n: f.i === 32 ? 45 + Math.round(6 * (1 - x.r)) : f.i === 28 ? 39 : f.i === 16 ? 37 : 38,
      v: Math.round(114 * x.gain),
      drum: true,
    }
  }
  let k = x.step % 16
  if (f.pattern === 1 ? x.step % 3 : !patterns[f.pattern][x.r > 0.5 ? 6 : 5].includes(k)) return null
  if (f.pattern === 0 && x.d === 1) return null
  const drum = f.kind === 'Drums'
  const pitch = drum
    ? 0
    : f.pattern === 4 && x.d === 1
      ? 12
      : [0, 3, 7, 12][Math.min(3, Math.floor(x.amount * 4))]
  return { n: f.note + pitch, v: Math.max(1, Math.round(116 * x.gain * (k % 4 ? 0.76 : 1))), drum }
}
