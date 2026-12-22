import React, { useState } from 'react'
import {
  Play,
  Volume2,
  VolumeX,
  RefreshCcw,
  X,
  GripVertical,
  Plus,
  Dices,
  WandSparkles,
  Copy,
  ClipboardPaste,
} from 'lucide-react'
import { shapes, fit, span, envelope } from './lane'
import { clamp, ideas, effect, hip } from './music'
const theme = { Drums: '#8555dc', Echo: '#347fd0', Sweep: '#ef692d', Space: '#109d81', Pitch: '#cf518b' }
export function Designer({ a, prev, genre, change, swap, recipe, preview, library, buffer, copy }) {
  const [draft, setDraft] = useState(null)
  const fx = a.fx
  const beats = Math.min(prev.bars * 4, Math.max(32, Math.ceil(Math.max(0, ...fx.map(span))) * 4))
  const patch = (f, props) => change(fx.map((v) => (v.id === f.id ? fit({ ...f, ...props }, prev.bars) : v)))
  function drag(e, f, mode) {
    e.preventDefault()
    e.stopPropagation()
    const origin = e.clientX,
      scale = beats / e.currentTarget.closest('.rail').clientWidth
    let edited = f
    function move(ev) {
      const delta = Math.round((ev.clientX - origin) * scale),
        len = f.bars * 4
      if (mode === 'left') edited = { ...f, bars: clamp(len - delta, 1, beats - f.lead) / 4 }
      else if (mode === 'right') {
        const d = clamp(delta, 1 - len, f.lead)
        edited = { ...f, bars: (len + d) / 4, lead: f.lead - d }
      } else edited = { ...f, lead: clamp(f.lead - delta, 0, beats - len) }
      setDraft(edited)
    }
    const done = (ev) => {
      window.removeEventListener('pointermove', move)
      window.removeEventListener('pointerup', done)
      window.removeEventListener('pointercancel', done)
      if (ev.type === 'pointerup' && edited !== f) patch(f, edited)
      setDraft(null)
    }
    window.addEventListener('pointermove', move)
    window.addEventListener('pointerup', done)
    window.addEventListener('pointercancel', done)
  }
  function stack(wild) {
    let ids = hip(genre) ? [23, 13, 24] : /Techno/.test(genre) ? [21, 16, 5] : [0, 1, 2]
    if (a.levels[0] < prev.levels[0]) ids = [29, 14, 15]
    if (wild) {
      let pool = ideas.filter((v) => v.mood === 'Wild' && !fx.some((x) => x.i === v.i))
      const pick = () => pool.splice(Math.floor(Math.random() * pool.length), 1)[0].i
      if (pool.length >= 2) ids = [pick(), pick(), hip(genre) ? 24 : 6]
    }
    change(
      [...new Set(ids)].map((id, j) =>
        fit(
          {
            ...effect(id),
            lead: j === 0 ? 1 : 0,
            power: [72, 86, 100][j],
            shape: ideas[id].shape || (j === 0 ? 'Early' : 'Late'),
          },
          prev.bars,
        ),
      ),
    )
  }
  return (
    <>
      <div className="designbar row">
        <button
          className="border"
          title="Replace lanes with a genre-based stack"
          onClick={() => stack(false)}
        >
          <WandSparkles />
          Smart stack
        </button>
        <button
          className="border"
          title="Replace lanes with an experimental stack"
          onClick={() => stack(true)}
        >
          <Dices />
          Surprise me
        </button>
        {fx.length > 0 && (
          <button onClick={() => copy(fx)}>
            <Copy />
            Copy stack
          </button>
        )}
        {buffer && (
          <button onClick={() => change(buffer.map((f) => fit({ ...f, id: effect(f.i).id }, prev.bars)))}>
            <ClipboardPaste />
            Paste
          </button>
        )}
        <div className="row push">
          <button className="border" onClick={() => preview(true)}>
            <Play />
            Before
          </button>
          <button className="dark" onClick={() => preview(false)}>
            <Play />
            After
          </button>
        </div>
      </div>
      {fx.length > 0 && (
        <section className="designer">
          <div className="lane labels">
            <strong>Transition designer</strong>
            <div className="marks">
              {Array.from({ length: Math.min(8, beats / 4) }, (_, j) => (
                <small key={j}>−{+((beats / 4) * (1 - j / Math.min(8, beats / 4))).toFixed(1)}</small>
              ))}
              <small>0</small>
            </div>
            <small>Bars to {a.name}</small>
          </div>
          {fx.map((item) => {
            let f = draft?.id === item.id ? draft : item
            let color = theme[f.kind]
            return (
              <div key={f.id} className={'lane ' + (f.mute ? 'quiet' : '')}>
                <div className="row">
                  <button
                    title={f.mute ? 'Enable lane' : 'Mute lane'}
                    onClick={() => patch(f, { mute: !f.mute })}
                  >
                    {f.mute ? <VolumeX /> : <Volume2 />}
                  </button>
                  <button className="laneName" onClick={() => recipe(f)}>
                    {f.name}
                  </button>
                </div>
                <div className="rail" style={{ '--ticks': Math.min(64, beats) }}>
                  <div
                    className="strip"
                    style={{
                      right: (f.lead / beats) * 100 + '%',
                      width: (f.bars * 400) / beats + '%',
                      background: color + '24',
                      color,
                    }}
                    onPointerDown={(e) => drag(e, f, 'slide')}
                    title="Drag to move, drag ends to resize"
                  >
                    <svg viewBox="0 0 100 32" preserveAspectRatio="none">
                      <path
                        fill={color}
                        fillOpacity=".42"
                        d={
                          'M0 32 ' +
                          Array.from(
                            { length: 101 },
                            (_, k) =>
                              'L' + k + ' ' + (32 - (31 * envelope(f.shape, k / 100) * f.power) / 100),
                          ).join(' ') +
                          ' L100 32Z'
                        }
                      />
                    </svg>
                    <b onPointerDown={(e) => drag(e, f, 'left')} />
                    <GripVertical size={14} />
                    <b onPointerDown={(e) => drag(e, f, 'right')} />
                  </div>
                </div>
                <div className="row laneTools">
                  <label title="Duration in beats">
                    <input
                      aria-label="Duration beats"
                      type="number"
                      min={1}
                      max={Math.min(128, prev.bars * 4)}
                      value={f.bars * 4}
                      onChange={(e) => patch(f, { bars: +e.target.value / 4 })}
                    />{' '}
                    beats
                  </label>
                  <label title="End this many beats early">
                    −
                    <input
                      aria-label="End early"
                      type="number"
                      min="0"
                      max={prev.bars * 4 - f.bars * 4}
                      value={f.lead}
                      onChange={(e) => patch(f, { lead: +e.target.value })}
                    />
                  </label>
                  <select
                    aria-label="Envelope"
                    value={f.shape}
                    onChange={(e) => patch(f, { shape: e.target.value })}
                  >
                    {shapes.map((x) => (
                      <option key={x}>{x}</option>
                    ))}
                  </select>
                  <input
                    aria-label="Intensity"
                    type="range"
                    min="0"
                    max="100"
                    value={f.power}
                    onChange={(e) => patch(f, { power: +e.target.value })}
                  />
                  <small>{f.power}%</small>
                  <button title="Swap transition" onClick={() => swap(f)}>
                    <RefreshCcw size={14} />
                  </button>
                  <button title="Remove transition" onClick={() => change(fx.filter((x) => x.id !== f.id))}>
                    <X size={15} />
                  </button>
                </div>
              </div>
            )
          })}
          <div className="row foot">
            <button onClick={library}>
              <Plus />
              Add lane
            </button>
            <small>Drag lanes or edges by beat. The minus field sets how many beats early a lane ends.</small>
          </div>
        </section>
      )}
    </>
  )
}
