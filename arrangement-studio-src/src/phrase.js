import { gate } from './lane'
import { clamp, defaults, generate, genres, hip } from './music'

export function parseIdea() {
  if (!location.hash.startsWith('#idea=')) return null
  try {
    const { name, genre, bpm, notes } = JSON.parse(decodeURIComponent(location.hash.slice(6)))
    const aliases = {
      'Hip Hop': 'Hip-Hop',
      'Lo-fi Hip Hop': 'Lo-Fi Hip-Hop',
      'Peak Techno': 'Peak Time Techno',
    }
    const style = Object.hasOwn(genres, genre)
      ? genre
      : Object.hasOwn(aliases, genre)
        ? aliases[genre]
        : 'House'
    if (!Array.isArray(notes) || notes.length > 4096 || typeof name !== 'string' || !Number.isFinite(bpm))
      return null
    let phrase = notes.map(([i, t, d, n, v]) => {
      const lane =
        i === 3 ? ([38, 39, 40].includes(n) ? 2 : [42, 44, 46].includes(n) ? 3 : 4) : [5, 6, 1, 4, 7, 0][i]
      return [lane, clamp(t, 0, 7679), clamp(d, 1, 7680), n, clamp(v, 1, 127)]
    })
    if (!validPhrase(phrase)) return null
    const p = {
      ...defaults,
      genre: style,
      title: name.slice(0, 48),
      bpm: clamp(Math.round(bpm), 50, 220),
      target: hip(style) ? 180 : 300,
      phrase,
    }
    return { ...p, sections: generate(p, false) }
  } catch {
    return null
  }
}
export function validPhrase(notes) {
  return (
    Array.isArray(notes) &&
    notes.length <= 4096 &&
    notes.every(
      (row) =>
        Array.isArray(row) &&
        row.length === 5 &&
        row.every((v, i) => Number.isInteger(v) && v >= 0 && v <= [8, 7679, 7680, 127, 127][i]),
    )
  )
}
export function phraseMidi(p) {
  let tracks = p.tracks.map((name, i) => ({ name, ch: [0, 2, 3, 4].includes(i) ? 9 : i, notes: [] })),
    markers = [],
    beats = 0
  for (const [j, s] of p.sections.entries()) {
    markers.push({ t: beats, text: s.name })
    let fx = p.sections[j + 1]?.fx || []
    for (let b = 0; b < s.bars; b += 4) {
      for (const [i, t, d, n, v] of p.phrase) {
        let start = b * 4 + t / 480,
          remain = s.bars * 4 - start
        let level = fx.reduce((g, f) => g * gate(f, Math.ceil(remain * 4), i), 1)
        if (!level) continue
        for (const f of fx) {
          const edge = (f.lead || 0) + Math.min(f.i === 5 ? 2 : 1, f.bars * 4)
          if (remain > edge && gate(f, Math.ceil(edge * 4), i) === 0) remain -= edge
        }
        if (!s.parts[i] || remain <= 0) continue
        tracks[i].notes.push({
          t: beats + start,
          d: Math.min(d / 480, remain),
          n,
          v: level * ((v * s.parts[i]) / 2) * (0.55 + s.levels[0] / 210) * (1 - s.levels[2] / 125),
        })
      }
    }
    beats += s.bars * 4
  }
  return OT.writeMidi(
    tracks.filter((track) => track.notes.length),
    { bpm: p.bpm, beats, markers, name: p.title },
  )
}

// Expand one- and two-bar loops to the same four-bar cycle used by Idea Studio.
export function readLoop(bytes) {
  const song = OT.readMidi(bytes)
  const notes = [],
    length = Math.max(...song.tracks.map((t) => t.beats))
  const cycle = length <= 4.01 ? 4 : length <= 8.01 ? 8 : 16
  for (const track of song.tracks) {
    const pitch = track.notes.reduce((sum, n) => sum + n.n, 0) / (track.notes.length || 1)
    for (const note of track.notes) {
      let { n, v, t, d, ch } = note
      let lane =
        ch === 9 || /drum|kick|snare|percussion|hat/i.test(track.name)
          ? [35, 36].includes(n)
            ? 0
            : [38, 39, 40].includes(n)
              ? 2
              : [42, 44, 46].includes(n)
                ? 3
                : 4
          : /bass|808/i.test(track.name) || pitch < 49
            ? 1
            : /chord|pad|key/i.test(track.name)
              ? 5
              : 6
      for (let beat = t; beat < 16; beat += cycle) {
        notes.push([lane, Math.min(7679, Math.round(beat * 480)), clamp(Math.round(d * 480), 1, 7680), n, v])
        if (notes.length > 1024) throw Error('Use a simpler loop with up to 1,024 notes per four bars.')
      }
    }
  }
  if (!notes.length) throw Error('No MIDI notes in the first four bars.')
  return { notes, tempo: song.bpm ? clamp(Math.round(song.bpm), 50, 220) : null }
}
