import React, { useState, useRef } from 'react'
import { Upload, AudioLines, ArrowRight } from 'lucide-react'
import { section, types, clamp, colors, effect, hip } from './music'
import { fit } from './lane'
const matches = {
  roll: 1,
  lp: 3,
  hp: 3,
  gap: 2,
  tail: 14,
  reverse: 9,
  riser: 0,
  pitchUp: 23,
  pitchDown: 7,
  kickOut: 5,
  tapeStop: 7,
  stutter: 13,
  echo: 4,
  fade: 29,
}
function projectFrom(m, genre, tracks) {
  if (
    !Array.isArray(m.moves) ||
    !Array.isArray(m.sections) ||
    m.kind !== 'fieldwork-blueprint' ||
    m.version !== 2 ||
    !m.beats?.lanes ||
    !Number.isFinite(m.bpm) ||
    !m.sections?.length ||
    m.sections.length > 512 ||
    !Number.isInteger(m.bars) ||
    m.bars > 8192
  )
    throw Error('Use an export from Blueprint version 2.')
  const result = m.sections.map((s, i) => {
    if (
      !Number.isInteger(s.start) ||
      !Number.isInteger(s.end) ||
      s.start !== (i ? m.sections[i - 1].end + 1 : 1) ||
      s.end < s.start ||
      s.end > m.bars ||
      s.end - s.start >= 512
    )
      throw Error('Check the bar ranges in this reference.')
    const start = (s.start - 1) * 4,
      end = s.end * 4
    const avg = (arr) => {
      let total = 0
      for (let k = start; k < end; k++) total += clamp(Number(arr?.[k]) || 0, 0, 1)
      return total / (end - start)
    }
    const type = Object.hasOwn(types, s.label) ? s.label : 'Groove'
    const a = section(
      hip(genre) && type === 'Drop' ? 'Hook' : hip(genre) && type === 'Groove' ? 'Verse' : type,
      s.end - s.start + 1,
    )
    const lanes = ['kick', 'bass', 'clap', 'hats', 'top', 'pads', null, null, 'fx']
    a.parts = tracks.map((_, j) =>
      lanes[j] ? Math.round(2 * avg(m.beats.lanes[lanes[j]])) : a.parts[j] || 0,
    )
    const density = Object.values(m.beats.lanes).map(avg)
    const fullness = density.reduce((sum, v) => sum + v, 0) / Math.max(1, density.length)
    const tension = avg(m.beats.tension)
    a.levels = [
      Math.round(100 * (0.55 * fullness + 0.45 * tension)),
      Math.round(100 * tension),
      Math.round(100 * (1 - fullness) ** 2),
    ]
    let moves = m.moves.filter((f) => f.k0 >= start && f.k0 < end)
    a.notes = moves.map((f) => f.at + ' · ' + f.title + ' — ' + (f.recipe || f.what || '')).join('\n')
    if (i) {
      const boundary = m.moves
        .filter(
          (f) =>
            Number.isFinite(f.k0) &&
            Number.isFinite(f.k1) &&
            f.k0 < start &&
            Math.abs(f.k1 - start) <= 4 &&
            Object.hasOwn(matches, f.type),
        )
        .sort((a, b) => b.sure - a.sure)
      for (let f of boundary) {
        let idx = matches[f.type]
        if (a.fx.some((f) => f.i === idx) || a.fx.length >= 5) continue
        a.fx.push(
          fit(
            {
              ...effect(idx, Math.max(0.25, (f.k1 - f.k0) / 4)),
              lead: Math.max(0, Math.round(start - f.k1)),
            },
            m.sections[i - 1].end - m.sections[i - 1].start + 1,
          ),
        )
      }
    }
    return a
  })
  return result
}
export function Reference({ p, apply, active, halt }) {
  const [report, set] = useState(null),
    [progress, tell] = useState(''),
    [error, fail] = useState(''),
    file = useRef(),
    player = useRef()
  React.useEffect(() => {
    if (!active) player.current?.pause()
  }, [active])
  React.useEffect(
    () => () => {
      if (report?.url) URL.revokeObjectURL(report.url)
    },
    [report],
  )
  async function analyze(input) {
    halt()
    tell('Preparing audio…')
    fail('')
    set(null)
    try {
      let model, url
      if (input?.name.endsWith('.json')) model = JSON.parse(await input.text())
      else {
        let data
        if (input) {
          let bytes = await input.arrayBuffer()
          const buffer = await new OfflineAudioContext(2, 1, 44100).decodeAudioData(bytes)
          if (buffer.duration < 12 || buffer.duration > 900)
            throw Error('Choose a reference between 12 seconds and 15 minutes.')
          data = {
            L: buffer.getChannelData(0),
            R: buffer.getChannelData(Math.min(1, buffer.numberOfChannels - 1)),
            sr: buffer.sampleRate,
          }
        } else {
          data = BPDemo.synthDemo({ fx: true })
          // Exclude the generator's extra 2.5 seconds of tail padding from the bar grid.
          const last = Math.round(data.sr * (data.truth.t0 + (data.truth.bars * 240) / data.truth.bpm))
          data.L = data.L.subarray(0, last)
          data.R = data.R.subarray(0, last)
        }
        const update =
          (offset) =>
          ({ stage, frac }) =>
            tell(stage + ' · ' + Math.round(offset + frac * (offset ? 40 : 60)) + '%')
        let an = await XR.analyze(data, update(0))
        await BP.prepare(an, update(60))
        model = BP.exportModel(an, input?.name || 'Warehouse demo')
      }
      projectFrom(model, p.genre, p.tracks)
      if (input && !input.name.endsWith('.json')) url = URL.createObjectURL(input)
      set({ model, url })
    } catch (e) {
      fail(e.message || 'Could not analyze this reference. Try a WAV file.')
    } finally {
      tell('')
    }
  }
  const m = report?.model,
    arr = m && projectFrom(m, p.genre, p.tracks)
  return (
    <section className="editor reference" hidden={!active}>
      <div className="row designbar">
        <h3>Reference track</h3>
        <button className="border push" disabled={!!progress} onClick={() => analyze(null)}>
          <AudioLines />
          Analyze demo
        </button>
        <button className="dark" disabled={!!progress} onClick={() => file.current.click()}>
          <Upload />
          Choose file
        </button>
      </div>
      <input
        hidden
        ref={file}
        type="file"
        accept="audio/*,.json"
        onChange={(e) => {
          if (e.target.files[0]) analyze(e.target.files[0])
          e.target.value = ''
        }}
      />
      <p>
        {progress ||
          error ||
          'Analyze audio on this device or load Blueprint v2 JSON. Estimates work best on steady 4/4 tracks.'}
      </p>
      {m && (
        <>
          <h3>
            {String(m.track || 'Reference')} · {m.bpm} BPM · {m.bars} bars · {m.moves.length} moves
          </h3>
          {report.url && <audio controls ref={player} src={report.url} onPlay={halt} />}
          <div className="refstrip">
            {arr.map((s, i) => (
              <button
                key={i}
                style={{ flex: s.bars, background: colors[s.color] }}
                disabled={!report.url}
                onClick={() => {
                  player.current.currentTime = Math.max(
                    0,
                    (+m.bar1 || 0) + ((m.sections[i].start - 1) * 240) / m.bpm,
                  )
                  player.current.play()
                }}
              >
                {s.name} · {s.bars}
              </button>
            ))}
          </div>
          <p>
            Energy and space are inferred from activity. Lead and vocal rows use section defaults. Moves near
            a boundary become editable lanes. Other detected moves appear in section notes.
          </p>
          <div className="row designbar">
            <button className="primary" onClick={() => apply(arr, Math.round(m.bpm))}>
              Use structure at {Math.round(m.bpm)} BPM <ArrowRight />
            </button>
            <button className="border" onClick={() => apply(arr, p.bpm)}>
              Keep my {p.bpm} BPM
            </button>
          </div>
          <p>Replaces the timeline and keeps your loop. Undo restores the prior version.</p>
          <details>
            <summary>Inspect detected moves</summary>
            {m.moves.map((x, j) => (
              <p key={j}>
                <strong>
                  {String(x.at)} · {String(x.title)}
                </strong>{' '}
                {String(x.recipe || x.what || '')}
              </p>
            ))}
          </details>
        </>
      )}
    </section>
  )
}
