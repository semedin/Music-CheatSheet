import { productionFiles } from './production'
import { span, live } from './lane'
import { phraseMidi } from './phrase'
import JSZip from 'jszip'
import { ink } from './music'
export function save(data, name) {
  const link = document.createElement('a')
  link.href = URL.createObjectURL(new Blob([data]))
  link.download = name
  link.click()
  setTimeout(() => URL.revokeObjectURL(link.href), 3000)
}
export function midi(p) {
  const ascii = (s) => Array.from(new TextEncoder().encode(s))
  const int = (n, b) => Array.from({ length: b }, (_, i) => (n >> ((b - i - 1) * 8)) & 255)
  const vl = (n) => {
    let a = [n & 127]
    while ((n >>= 7)) a.unshift(128 | (n & 127))
    return a
  }
  const text = (k, s) => {
    let b = ascii(s)
    return [255, k, ...vl(b.length), ...b]
  }
  let seq = [
    0,
    ...text(3, p.title),
    0,
    255,
    81,
    3,
    ...int(Math.round(60000000 / p.bpm), 3),
    0,
    255,
    88,
    4,
    4,
    2,
    24,
    8,
  ]
  p.sections.forEach((s, i) => {
    let note = 36 + (i % 60)
    seq.push(
      0,
      ...text(6, s.name),
      0,
      ...text(1, ink[s.color] + ' ' + s.fx.map((f) => f.name).join(' + ')),
      0,
      144,
      note,
      Math.round(1 + s.levels[0] * 1.25),
      ...vl(s.bars * 1920),
      128,
      note,
      0,
    )
  })
  seq.push(0, 255, 47, 0)
  return new Uint8Array([
    ...ascii('MThd'),
    0,
    0,
    0,
    6,
    0,
    0,
    0,
    1,
    1,
    224,
    ...ascii('MTrk'),
    ...int(seq.length, 4),
    ...seq,
  ])
}
export function plan(p) {
  let bar = 1
  return [
    p.title,
    p.genre + ' • ' + p.bpm + ' BPM • 4/4',
    '',
    ...p.sections.flatMap((s) => {
      let first = bar
      bar += s.bars
      return [
        ...s.fx.map(
          (f) =>
            (live(f) ? '' : '[Muted] ') +
            'Beat ' +
            (1 + (first - 1 - span(f)) * 4) +
            ' → ' +
            (1 + (first - 1) * 4 - (f.lead || 0)) +
            ' / ' +
            f.name +
            ' · ' +
            f.shape +
            ' ' +
            f.power +
            '% — ' +
            f.tip +
            ' ' +
            f.detail,
        ),
        'Bars ' + first + '–' + (bar - 1) + ' / ' + s.name,
        'Energy, tension, silence (%)  ' + s.levels.join(', '),
        p.tracks
          .map((t, i) => (s.parts[i] ? t + (s.parts[i] === 1 ? ' (partial)' : '') : ''))
          .filter(Boolean)
          .join(' · '),
        s.notes,
        '',
      ]
    }),
  ].join('\n')
}
export async function pack(p) {
  let z = new JSZip()
  productionFiles(z, p)
  z.file('Guide.mid', midi(p))
  z.file('Production notes.txt', plan(p))
  z.file('Forma.json', JSON.stringify(p))
  if (p.phrase) z.file('Arranged phrase.mid', phraseMidi(p))
  p.sections.forEach((s, i) => {
    let label = s.name.replace(/[^A-Za-z0-9 _-]/g, '').slice(0, 40) || 'Section'
    let title = String(i + 1).padStart(2, '0') + ' ' + label + ' ' + s.bars + ' bars'
    z.file('Individual clips/' + title + '.mid', midi({ ...p, title: s.name, sections: [s] }))
  })
  let clips = p.sections.map((x) => [x.name, x.bars * 4, parseInt(ink[x.color].slice(1), 16)])
  z.file(
    'FormaGuide/__init__.py',
    `# Ableton Live 11/12 Remote Script
from _Framework.ControlSurface import ControlSurface
CLIPS = ${JSON.stringify(clips)}
class FormaGuide(ControlSurface):
    def __init__(self, c_instance):
        super(FormaGuide, self).__init__(c_instance)
        self.schedule_message(5, self.place)
    def place(self):
        song = self.song()
        name = "Forma • ${p.sections[0].id.replace(/[^a-z0-9]/gi, '')}"
        if any(t.name == name or len(t.arrangement_clips) for t in song.tracks):
            self.show_message("Open an empty set for Forma Guide")
            return
        if song.signature_numerator != 4 or song.signature_denominator != 4:
            self.show_message("Forma needs a 4/4 set")
            return
        if song.is_playing:
            self.show_message("Stop playback before adding the guide")
            return
        song.begin_undo_step()
        try:
            song.create_midi_track(-1)
            track = song.tracks[-1]
            track.name = name
            pos = 0.0
            for title, length, rgb in CLIPS:
                track.create_midi_clip(pos, float(length))
                clip = track.arrangement_clips[-1]
                clip.name = title
                clip.color = rgb
                pos += length
            # Add locators only on a blank cue list. Do not toggle a pre-existing locator.
            if not song.cue_points and hasattr(song, "set_or_delete_cue"):
                original = song.current_song_time
                try:
                    beat = 0.0
                    for title, length, rgb in CLIPS:
                        song.current_song_time = beat
                        if abs(song.current_song_time - beat) > 0.001:
                            break
                        if not any(abs(c.time - beat) < 0.001 for c in song.cue_points):
                            song.set_or_delete_cue()
                            cue = next((c for c in song.cue_points if abs(c.time - beat) < 0.001), None)
                            if cue is None:
                                break
                            cue.name = title
                        beat += length
                finally:
                    song.current_song_time = original
            self.show_message("Forma guide added. Disable the FormaGuide control surface.")
        finally:
            song.end_undo_step()
def create_instance(c_instance):
    return FormaGuide(c_instance)
`,
  )
  z.file(
    'Read me.txt',
    `FORMA / ${p.bpm} BPM / 4/4
Guide.mid is a standard single-track MIDI file. Each note spans one section. Import at bar 1 on an empty MIDI track with no instrument. MIDI marker visibility depends on the DAW. For exact names and timings see Production notes.txt.

Transition lanes.mid is aligned to bar 1. Its conductor track holds section markers. CC 20, 21 and 22 carry energy, tension and space. Each active transition has a separate CC 74 lane. Drum fills and patterned recipes also have trigger notes. Assign instruments or samples yourself. CCs require mapping or compatible instruments. Some DAWs hide CC-only tracks. Transition timing.csv gives placement in beats from zero.
The Audio folder contains three synthesized 44.1 kHz mono samples. End the riser at a section change and start the impact or downlifter on the first beat. They are reusable sounds, not a render of the whole performance.

Individual clips contains one named MIDI file for each section, in timeline order. Drag these consecutively onto an empty MIDI track to use the filenames as clip labels. Set clip colors manually or use the optional helper below. If you brought notes from Idea Studio, Arranged phrase.mid contains the arranged source parts without synth sounds or rendered transition effects.

Optional experimental Ableton Live 11/12 control surface (Python 3, requires track.create_midi_clip). Not tested in Live. Only install scripts you trust. This script adds a track when the control surface loads with an empty arrangement. If no locators exist, it also attempts to add named section locators. It does not change tempo or edit your existing tracks.

1. Save your work. Copy the FormaGuide folder with __init__.py into User Library/Remote Scripts (create Remote Scripts if needed). Restart Live.
2. Open a blank 4/4 set at ${p.bpm} BPM. Under Settings > Link, Tempo & MIDI, select FormaGuide in a spare Control Surface slot, with Input and Output set to None.
3. Check Arrangement View for the new track with named empty MIDI clips. Live may map colors to its palette. Immediately set that Control Surface slot back to None before opening any other set, even if the script fails. Undo or discard this scratch set if needed.
4. Save the guide set and drag its track into your production from Live's browser. Remove the FormaGuide folder when done.
`,
  )
  save(await z.generateAsync({ type: 'blob' }), 'Forma-Ableton.zip')
}
