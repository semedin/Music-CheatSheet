import { activity, live, span, strike } from './lane'
import { hip } from './music'

export function transitionMidi(p) {
  let beats = 0,
    markers = [],
    tracks = []
  const overview = { name: 'Energy 20 - Tension 21 - Space 22', notes: [], cc: [] }
  p.sections.forEach((s, j) => {
    markers.push({ t: beats, text: s.name })
    for (let k = 0; k < 3; k++) {
      let start = p.sections[j - 1]?.levels[k] ?? s.levels[k]
      for (let b = 0; b < s.bars; b++) {
        let t = Math.min(1, (b + 1) / Math.max(1, s.bars / 2))
        overview.cc.push({ t: beats + b * 4, cc: 20 + k, v: 1.27 * (start + (s.levels[k] - start) * t) })
      }
    }
    for (const f of s.fx.filter(live)) {
      const track = { name: j + 1 + ' ' + f.name, ch: f.kind === 'Drums' ? 9 : 0, notes: [], cc: [] }
      for (let n = 0; n < f.bars * 16; n++) {
        const x = activity(f, span(f) * 16 - n)
        const t = beats - span(f) * 4 + n / 4
        track.cc.push({ t, cc: 74, v: (x.amount * 127 * (f.power ?? 100)) / 100 })
        const note = strike(f, x)
        if (note) track.notes.push({ n: note.n, v: note.v, d: 0.16, t })
      }
      track.cc.push({ t: beats - (f.lead || 0), cc: 74, v: 0 })
      tracks.push(track)
    }
    beats += s.bars * 4
  })
  return OT.writeMidi([overview, ...tracks], { name: p.title, bpm: p.bpm, beats, markers })
}
// Dry mono PCM assets for Simpler or Arrangement View. Phase is continuous even while pitch slides.
export function renderWav(type, bpm, bars = 1) {
  const sr = 44100,
    duration = type === 'Impact' ? 2.4 : (bars * 240) / bpm,
    count = Math.round(sr * duration)
  const data = new ArrayBuffer(44 + 2 * count),
    out = new DataView(data)
  const str = (i, s) => [...s].forEach((ch, j) => out.setUint8(i + j, ch.charCodeAt(0)))
  const u32 = (i, n) => out.setUint32(i, n, true),
    u16 = (i, n) => out.setUint16(i, n, true)
  str(0, 'RIFF')
  u32(4, 36 + count * 2)
  str(8, 'WAVEfmt ')
  u32(16, 16)
  u16(20, 1)
  u16(22, 1)
  u32(24, sr)
  u32(28, sr * 2)
  u16(32, 2)
  u16(34, 16)
  str(36, 'data')
  u32(40, count * 2)
  let phase = 0,
    low = 0,
    seed = 281
  for (let i = 0; i < count; i++) {
    const t = i / sr,
      u = i / count
    seed = (seed * 16807) % 2147483647
    let noise = seed / 1073741824 - 1
    const cut = type === 'Downlifter' ? 1 - u : u
    low += (noise - low) * (0.01 + 0.86 * cut * cut)
    const hz = type === 'Impact' ? 46 + 145 * Math.exp(-32 * t) : 95 * 2 ** (3 * cut)
    phase += (2 * Math.PI * hz) / sr
    const tone = Math.sin(phase)
    let val =
      type === 'Impact'
        ? 0.63 * tone * Math.exp(-4.3 * t) + noise * 0.3 * Math.exp(-7 * t)
        : (0.55 * low + 0.14 * tone) * cut ** 1.5
    const fade = Math.min(1, i / 55, (count - i - 1) / 450)
    out.setInt16(44 + 2 * i, Math.round(val * fade * 31000), true)
  }
  return new Uint8Array(data)
}

export function productionFiles(z, p) {
  z.file('Transition lanes.mid', transitionMidi(p))
  for (const name of ['Riser', 'Downlifter', 'Impact']) {
    let bars = hip(p.genre) ? 2 : 4
    z.file(
      'Audio/' + name + (name === 'Impact' ? '' : ' ' + bars + ' bars ' + p.bpm + ' BPM') + '.wav',
      renderWav(name, p.bpm, bars),
    )
  }
  let start = 0,
    rows = ['Destination bar,Start beat (zero based),Length in beats,Technique,Shape,Intensity,Muted']
  for (const s of p.sections) {
    for (const f of s.fx)
      rows.push([start / 4 + 1, start - 4 * span(f), f.bars * 4, f.name, f.shape, f.power, f.mute].join(','))
    start += s.bars * 4
  }
  z.file('Transition timing.csv', rows.join('\n'))
}
