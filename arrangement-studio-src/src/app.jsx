import { transitionMidi } from './production'
import { Designer } from './Designer'
import { Reference } from './Reference'
import { fit, span } from './lane'
import { readLoop, parseIdea, validPhrase, phraseMidi } from './phrase'
const incoming = parseIdea()
import React, { useEffect, useRef, useState } from 'react'
import { createRoot } from 'react-dom/client'
import {
  ArrowRight,
  AudioLines,
  ChevronDown,
  ChevronLeft,
  ChevronRight,
  CloudCheck,
  Clock3,
  Download,
  FolderOpen,
  Save,
  Undo2,
  Redo2,
  Lock,
  Unlock,
  Play,
  Pause,
  SkipBack,
  Repeat2,
  Plus,
  Shuffle,
  SlidersHorizontal,
  Zap,
  Copy,
  Trash2,
  Scissors,
  Check,
  X,
  Search,
  Music2,
  Grid2x2,
  Layers,
  Headphones,
  ArrowUpRight,
  BookOpen,
  Disc3,
  WandSparkles,
  Activity,
  RefreshCcw,
  FileMusic,
  Lightbulb,
  ZoomIn,
  ZoomOut,
  MoveHorizontal,
} from 'lucide-react'
import {
  genres,
  colors,
  ink,
  types,
  ideas,
  section,
  clamp,
  clock,
  effect,
  uid,
  defaults,
  generate,
  suggestions,
  hip,
} from './music'
import { stop, play } from './audio'
import { save, pack, midi, plan } from './export'
const sum = (arr) => arr.reduce((v, s) => v + s.bars, 0)
const initial = { ...defaults, sections: generate(defaults, false) }
const key = 'forma.studio.1'
function validate(p) {
  if (
    !p ||
    (p.phrase && (!validPhrase(p.phrase) || p.tracks?.length < 9)) ||
    !Object.hasOwn(genres, p.genre) ||
    typeof p.vibe !== 'string' ||
    typeof p.title !== 'string' ||
    !Number.isInteger(p.bpm) ||
    p.bpm < 50 ||
    p.bpm > 220 ||
    !Number.isFinite(p.target) ||
    p.target < 60 ||
    p.target > 900 ||
    !Array.isArray(p.tracks) ||
    !p.tracks.every((t) => typeof t === 'string') ||
    !Array.isArray(p.sections) ||
    !p.sections.length ||
    p.sections.length > 512 ||
    sum(p.sections) > 8192
  )
    throw Error()
  for (let [j, s] of p.sections.entries()) {
    if (
      !s ||
      typeof s.id !== 'string' ||
      !Object.hasOwn(types, s.type) ||
      typeof s.name !== 'string' ||
      typeof s.notes !== 'string' ||
      !Number.isInteger(s.bars) ||
      s.bars < 1 ||
      s.bars > 1024 ||
      !Number.isInteger(s.color) ||
      !ink[s.color] ||
      !Array.isArray(s.parts) ||
      s.parts.length !== p.tracks.length ||
      !s.parts.every((n) => [0, 1, 2].includes(n)) ||
      !Array.isArray(s.levels) ||
      s.levels.length !== 3 ||
      !s.levels.every((n) => Number.isFinite(n) && n >= 0 && n <= 100) ||
      !Array.isArray(s.fx) ||
      !s.fx.every((f) => Number.isInteger(f.i) && ideas[f.i] && Number.isInteger(f.bars * 4) && f.bars > 0)
    )
      throw Error()
    s.fx = j
      ? s.fx.map((f) =>
          fit(
            { ...effect(f.i, f.bars), lead: f.lead, shape: f.shape, power: f.power, mute: f.mute },
            p.sections[j - 1].bars,
          ),
        )
      : []
  }
  return p
}
function restored() {
  try {
    return validate(JSON.parse(localStorage.getItem(key)))
  } catch {
    return initial
  }
}
function Btn({ title, children, ...rest }) {
  return (
    <button title={title} aria-label={title} {...rest}>
      {children}
    </button>
  )
}
function NumberField({ value, min, max, onChange, ...props }) {
  let [draft, set] = useState(null)
  return (
    <input
      type="number"
      min={min}
      max={max}
      value={draft ?? value}
      onChange={(e) => set(e.target.value)}
      onKeyDown={(e) => {
        if (e.key === 'Enter') e.target.blur()
      }}
      onBlur={() => {
        if (draft !== null && draft !== '') onChange(clamp(Math.round(+draft), min, max))
        set(null)
      }}
      {...props}
    />
  )
}
function Select({ list, value, onChange, label }) {
  return (
    <div className="select">
      {value}
      <ChevronDown size={14} />
      <select aria-label={label} value={value} onChange={(e) => onChange(e.target.value)}>
        {list.map((x) => (
          <option key={x}>{x}</option>
        ))}
      </select>
    </div>
  )
}
function Setup({ icon: Icon, label, children }) {
  return (
    <div className="setup">
      <Icon size={20} />
      <div>
        <small>{label}</small>
        {children}
      </div>
    </div>
  )
}
const Wave = React.memo(function Wave({ a, width }) {
  let count = Math.min(900, Math.max(16, Math.floor(width / 2.1))),
    seed = a.id.split('').reduce((x, y) => x + y.charCodeAt(0), 0),
    d = ''
  function rand() {
    seed = (seed * 16807) % 2147483647
    return seed / 2147483647
  }
  for (let i = 0; i < count; i++) {
    let x = i / count,
      amp = (0.32 + a.levels[0] / 145) * (0.42 + rand() * 0.65) * (Math.exp(-((x * 8) % 1) * 4) * 0.68 + 0.46)
    if (a.type === 'Build') amp *= 0.25 + x * 1.35
    if (a.type === 'Breakdown' || a.type === 'Break') amp *= 0.6 + 0.58 * Math.sin(Math.PI * x)
    if (a.type === 'Outro') amp *= 1.3 - x
    let h = Math.min(24, 22 * amp) + 1
    d += 'M' + (i + 0.5) + ' ' + (26 - h) + 'v' + 2 * h
  }
  return (
    <svg className="wave" viewBox={'0 0 ' + count + ' 52'} preserveAspectRatio="none">
      <path d={d} stroke={ink[a.color]} strokeWidth=".69" strokeLinecap="round" />
    </svg>
  )
})
const lines = ['Energy', 'Tension', 'Silence'],
  hues = ['#ff6327', '#8657ed', '#12a594']
function Curves({ arr, total, width, hide, onEdit }) {
  const y = (v) => 9 + (100 - v) * 0.86
  return (
    <div className="curves">
      <svg viewBox={'0 0 ' + width + ' 104'} preserveAspectRatio="none">
        {[0, 25, 50, 75, 100].map((v) => (
          <path
            key={v}
            stroke="#ebeae7"
            d={'M0 ' + y(v) + 'h' + width}
            strokeDasharray={v % 100 ? '3 4' : ''}
          />
        ))}
        {lines.map((l, k) => {
          if (hide[k]) return null
          let x = 0,
            pts = arr.map((a) => {
              let w = (width * a.bars) / total
              x += w
              return [x - w / 2, y(a.levels[k])]
            })
          let d = 'M0 ' + pts[0][1]
          pts.forEach(([x, y], i) => {
            let [px, py] = pts[i - 1] || [0, y],
              m = (px + x) / 2
            d += ' C' + m + ' ' + py + ' ' + m + ' ' + y + ' ' + x + ' ' + y
          })
          d += ' H' + width
          return (
            <g key={l}>
              <defs>
                <linearGradient id={'g' + k} x2="0" y2="1">
                  <stop stopColor={hues[k]} stopOpacity=".09" />
                  <stop offset="1" stopColor={hues[k]} stopOpacity="0" />
                </linearGradient>
              </defs>
              <path d={d + 'V104 H0Z'} fill={'url(#g' + k + ')'} />
              <path
                d={d}
                fill="none"
                stroke={hues[k]}
                strokeWidth="2.1"
                strokeDasharray={k === 2 ? '5 4' : ''}
              />
              {pts.map(([x, v], i) => (
                <circle
                  key={i}
                  cx={x}
                  cy={v}
                  r="3.6"
                  fill="white"
                  stroke={hues[k]}
                  strokeWidth="2"
                  onPointerDown={(e) => onEdit(e, i, k)}
                >
                  <title>
                    {arr[i].name} · {l} {arr[i].levels[k]}%
                  </title>
                </circle>
              ))}
            </g>
          )
        })}
      </svg>
    </div>
  )
}
function Art({ kind }) {
  const group = ['Sweep', 'Drums', 'Space', 'Echo', 'Pitch'].indexOf(kind)
  return (
    <svg
      className="art"
      viewBox="0 0 124 86"
      fill="none"
      stroke={['#f86428', '#8156e8', '#079a84', '#3280eb', '#e44a88'][group]}
      strokeWidth="1.25"
    >
      {Array.from({ length: 20 }, (_, i) => {
        const f = i / 19
        return group === 0 ? (
          <path key={i} d={`M${1 + i * 2} 80 Q${64 + i * 2} ${80 - i * 2} 113 ${4 + i * 3.65}`} />
        ) : group === 1 ? (
          <ellipse
            key={i}
            cx={24 + 3.78 * i}
            cy={52 - 0.9 * i}
            rx={6 + i * 0.6}
            ry={10 + i * 1.22}
            transform={`rotate(18 ${24 + 3.78 * i} ${52 - 0.9 * i})`}
          />
        ) : group === 2 ? (
          <ellipse
            key={i}
            cx="68"
            cy="43"
            rx={8 + i * 2.35}
            ry={4 + i * 1.3}
            transform={`rotate(${-16 + i * 5} 68 43)`}
          />
        ) : group === 3 ? (
          <circle key={i} cx={47 + i * 1.6} cy="43" r={4 + i * 1.93} />
        ) : (
          <path key={i} d={`M5 ${25 + i * 2}Q35 ${-30 + i * 5} 60 43 T120 ${25 + i * 2}`} />
        )
      })}
    </svg>
  )
}
function App() {
  const loopFile = useRef(),
    [loaded, setLoaded] = useState(null)
  const [locked, LockLength] = useState(false)
  const [p, setP] = useState(restored),
    [history, H] = useState([]),
    [future, F] = useState([]),
    [tab, T] = useState('Transitions'),
    [idx, I] = useState(4),
    [modal, M] = useState(incoming ? 'Arrange idea' : ''),
    [msg, notify] = useState(''),
    [zoom, Z] = useState(1),
    [hide, Hide] = useState([]),
    [position, seek] = useState(0),
    [running, R] = useState(false),
    [loop, L] = useState(false),
    [w, W] = useState(1100),
    [snap, S] = useState(4),
    [offset, O] = useState(0),
    [filter, Q] = useState('All'),
    [query, U] = useState(''),
    [detail, D] = useState(null),
    [swap, B] = useState(null),
    [drag, G] = useState(null),
    [saved, A] = useState(true)
  const [buffer, copy] = useState(null)
  const [versions, setVersions] = useState(() => {
    try {
      const v = JSON.parse(localStorage.getItem('forma.versions') || '[]')
      return v.slice(0, 8).map((x) => validate(x))
    } catch {
      return []
    }
  })
  function replaceVersions(next) {
    setVersions(next)
    try {
      localStorage.setItem('forma.versions', JSON.stringify(next))
    } catch {
      say('Snapshot kept in memory only')
    }
  }
  const viewport = useRef(),
    file = useRef(),
    timeout = useRef(),
    panel = useRef()
  const arr = p.sections,
    total = sum(arr),
    width = Math.max(w * zoom, (total * 53) / Math.min(...arr.map((x) => x.bars)), arr.length * 85),
    i = clamp(idx, tab === 'Transitions' && arr.length > 1 ? 1 : 0, arr.length - 1),
    a = arr[i],
    prev = arr[i - 1],
    start = sum(arr.slice(0, i)),
    duration = clock((total * 240) / p.bpm)
  const say = (s) => {
    notify(s)
    clearTimeout(timeout.current)
    timeout.current = setTimeout(() => notify(''), 2700)
  }
  function halt() {
    stop()
    R(false)
  }
  function run(from = position, to = total, repeat = loop, project = p) {
    halt()
    if (from >= to) from = 0
    R(true)
    seek(tab === 'Versions' && project !== p ? 0 : from)
    try {
      play(
        project,
        from,
        to,
        repeat,
        project.sections === arr || tab !== 'Versions' ? seek : () => {},
        () => {
          R(false)
          seek(0)
        },
      )
    } catch {
      halt()
      say('Audio unavailable in this browser')
    }
  }
  function jump(bar) {
    let pos = clamp(bar, 0, total)
    if (running) run(pos)
    else seek(pos)
  }
  function commit(next) {
    if (next.sections.length > 512 || sum(next.sections) > 8192) {
      say('Maximum 512 sections or 8,192 bars')
      return
    }
    halt()
    H((h) => [...h.slice(-69), p])
    F([])
    let normalized = next.sections.map((s, j) => ({
      ...s,
      fx: j ? s.fx.map((f) => fit(f, next.sections[j - 1].bars)) : [],
    }))
    setP({ ...next, sections: normalized })
    seek((v) => Math.min(v, sum(normalized)))
  }
  function update(changes) {
    commit({ ...p, ...changes })
  }
  function edit(j, props) {
    update({ sections: arr.map((x, k) => (k === j ? { ...x, ...props } : x)) })
  }
  function undo(redo = false) {
    let list = redo ? future : history
    if (!list.length) return
    halt()
    seek(0)
    setP(list.at(-1))
    ;(redo ? F : H)(list.slice(0, -1))
    ;(redo ? H : F)((h) => [...h, p])
    M('')
  }
  function choose(j, t) {
    T(t)
    I(j)
    O(0)
    Q('All')
    U('')
    B(null)
  }
  function insert(x, j) {
    let all = [...arr]
    all.splice(j, 0, x)
    update({ sections: all })
    choose(j, 'Section')
    M('')
  }
  function move(j, k) {
    if (k < 0 || k >= arr.length || j === k) return
    let all = [...arr]
    all.splice(k, 0, ...all.splice(j, 1))
    update({ sections: all })
    choose(k, 'Section')
  }
  function pointer(e, moveFn, end) {
    e.preventDefault()
    e.stopPropagation()
    function finish(ev) {
      window.removeEventListener('pointermove', moveFn)
      window.removeEventListener('pointerup', finish)
      window.removeEventListener('pointercancel', finish)
      G(null)
      end(ev)
    }
    window.addEventListener('pointermove', moveFn)
    window.addEventListener('pointerup', finish)
    window.addEventListener('pointercancel', finish)
  }
  function curve(e, j, k) {
    let rect = e.target.ownerSVGElement.getBoundingClientRect(),
      levels = [...arr[j].levels]
    pointer(
      e,
      (ev) => {
        levels[k] = clamp(Math.round((95 - ((ev.clientY - rect.top) / rect.height) * 104) / 0.86), 0, 100)
        G({ j, levels: [...levels], caption: lines[k] + ' ' + levels[k] + '%' })
      },
      () => edit(j, { levels }),
    )
  }
  function resizeResult(j, bars) {
    const k = j === arr.length - 1 ? j - 1 : j + 1
    const next = arr.slice()
    if (locked && k >= 0) {
      bars = clamp(bars, Math.max(1, arr[j].bars + arr[k].bars - 512), arr[j].bars + arr[k].bars - 1)
      next[k] = { ...arr[k], bars: arr[k].bars + arr[j].bars - bars }
    }
    next[j] = { ...arr[j], bars }
    return next
  }
  function resize(e, j) {
    let bars = arr[j].bars
    pointer(
      e,
      (ev) => {
        bars = clamp(
          arr[j].bars + Math.round((((ev.clientX - e.clientX) / width) * total) / snap) * snap,
          1,
          512,
        )
        let preview = resizeResult(j, bars)
        G({ j, preview, caption: preview[j].bars + ' bars' })
      },
      () => {
        if (bars !== arr[j].bars) update({ sections: resizeResult(j, bars) })
      },
    )
  }
  function reorder(e, j) {
    if (e.button !== 0) return
    let k = j
    pointer(
      e,
      (ev) => {
        let b =
          ((ev.clientX - viewport.current.getBoundingClientRect().left + viewport.current.scrollLeft) /
            width) *
          total
        k = arr.findIndex((s, v) => sum(arr.slice(0, v + 1)) > b)
        if (k < 0) k = arr.length - 1
        G({ j, k })
      },
      (ev) => {
        if (ev.type === 'pointercancel') return
        if (j === k) choose(j, 'Section')
        else move(j, k)
      },
    )
  }
  function laneFor(f) {
    const current = a.fx.find((x) => x.id === swap)
    const item = effect(f.i, Math.min(f.bars, prev.bars))
    return current
      ? {
          ...item,
          bars: current.bars,
          lead: current.lead,
          shape: current.shape,
          power: current.power,
          mute: current.mute,
        }
      : item
  }
  function apply(f) {
    let item = laneFor(f),
      fx = swap ? a.fx.map((x) => (x.id === swap ? item : x)) : [...a.fx, item]
    edit(i, { fx })
    B(null)
    M('')
    say(f.name + ' added')
  }
  function audition(f, dry = false) {
    if (!f) say(dry ? 'Before · transitions bypassed' : 'After · active lanes playing')
    let fx = f?.id ? a.fx : f ? [...a.fx.filter((x) => x.id !== swap && x.i !== f.i), laneFor(f)] : a.fx
    run(start - Math.min(prev.bars, Math.max(2, ...fx.map(span))), start + Math.min(2, a.bars), false, {
      ...p,
      sections: arr.map((x, j) =>
        j === i ? { ...x, fx: dry ? [] : fx } : j === i + 1 ? { ...x, fx: [] } : x,
      ),
    })
  }
  function dialog(name) {
    B(null)
    U('')
    Q('All')
    M(name)
  }
  useEffect(() => {
    let obs = new ResizeObserver(([e]) => W(e.contentRect.width))
    obs.observe(viewport.current)
    return () => {
      obs.disconnect()
      stop()
    }
  }, [])
  useEffect(() => {
    try {
      localStorage.setItem(key, JSON.stringify(p))
      A(true)
    } catch {
      A(false)
    }
  }, [p])
  useEffect(() => {
    let handler = (e) => {
      if (e.key === 'Escape') {
        B(null)
        M('')
        return
      }
      if (modal || ['INPUT', 'SELECT', 'TEXTAREA'].includes(e.target.tagName)) return
      if (e.code === 'Space') {
        e.preventDefault()
        running ? halt() : run()
      }
      if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'z') {
        e.preventDefault()
        undo(e.shiftKey)
      }
    }
    window.addEventListener('keydown', handler)
    return () => window.removeEventListener('keydown', handler)
  })
  const picks = prev ? suggestions(prev, a, p.genre) : []
  const filtered = picks.filter(
    (f) =>
      (filter === 'All' || f.kind === filter || f.mood === filter) &&
      [f.tip, f.name, f.kind, f.detail].join(' ').toLowerCase().includes(query.toLowerCase()),
  )
  const shown = [...picks.slice(offset), ...picks.slice(0, offset)].slice(0, 3)
  const display = (drag?.preview || arr).map((x, j) => (drag?.j === j ? { ...x, ...drag } : x)),
    dt = sum(display)
  let step = [1, 2, 4, 8, 16, 32, 64, 128, 256, 512].find((s) => (s * width) / dt > 48) || 512
  function card(f) {
    let used = a.fx.some((x) => x.i === f.i)
    return (
      <div
        key={f.i}
        tabIndex={0}
        onKeyDown={(e) => {
          if (e.key === 'Enter' && e.target === e.currentTarget) {
            D(f)
            M('Recipe')
          }
        }}
        className={'idea ' + (used ? 'used' : '')}
        onClick={() => {
          D(f)
          M('Recipe')
        }}
      >
        <Art kind={f.kind} />
        <div className="row meta">
          <span className={'tag ' + f.kind}>{f.mood === 'Wild' ? 'Wild card' : f.kind}</span>
          {f.bars} bar{f.bars === 1 ? '' : 's'}
        </div>
        <h3>{f.name}</h3>
        <p>{f.tip}</p>
        <div className="row">
          <button
            className="tiny"
            disabled={used}
            onClick={(e) => {
              e.stopPropagation()
              apply(f)
            }}
          >
            {used ? <Check /> : <Plus />}
            {used ? 'Added' : swap ? 'Replace' : 'Add'}
          </button>
          <Btn
            title={'Audition ' + f.name}
            onClick={(e) => {
              e.stopPropagation()
              audition(f)
            }}
          >
            <Headphones />
          </Btn>
          <ArrowUpRight className="push" />
        </div>
      </div>
    )
  }
  useEffect(() => {
    let el = viewport.current
    if (!el || w >= width || tab === 'Instruments' || tab === 'Insights') return
    let x = (width * (start + (tab === 'Section' ? a.bars / 2 : 0))) / total
    if (x > el.scrollLeft + w - 24 || x < el.scrollLeft + 24) el.scrollLeft = Math.max(0, x - w / 2)
  }, [i, tab, width])
  useEffect(() => {
    if (!running || w >= width) return
    let el = viewport.current,
      x = (width * position) / total
    if (x > el.scrollLeft + w || x < el.scrollLeft) el.scrollLeft = Math.max(0, x - w * 0.15)
  }, [position])
  function create() {
    let sections = generate(p)
    update({ sections })
    choose(
      Math.max(
        1,
        sections.findIndex((s) => ['Drop', 'Hook'].includes(s.type)),
      ),
      'Transitions',
    )
    seek(0)
    Z(1)
    viewport.current.scrollLeft = 0
    say('New arrangement generated · Undo to restore')
  }
  return (
    <>
      <header>
        <div className="shell row">
          <div className="brand">
            <svg width="35" height="32" viewBox="0 0 35 32" fill="#ff6022">
              <path d="M0 29 10 3H18L8 29ZM11 29 21 3H29L19 29ZM22 29 29 11H35L29 29Z" />
            </svg>
            Forma
          </div>
          <i />
          <button className="project" onClick={() => dialog('Project')}>
            <span>{p.title}</span>
            <ChevronDown size={15} />
          </button>
          <div className="push row saved">
            <CloudCheck />
            {saved ? 'Saved' : 'Save manually'}
          </div>
          <Btn title="Undo" disabled={!history.length} onClick={() => undo()}>
            <Undo2 />
          </Btn>
          <Btn title="Redo" disabled={!future.length} onClick={() => undo(true)}>
            <Redo2 />
          </Btn>
          <i />
          <button className="dark" onClick={() => dialog('Export')}>
            <Download />
            Export
            <ChevronDown size={14} />
          </button>
        </div>
      </header>
      <main className="shell">
        <section className="config row">
          <Setup icon={Disc3} label="Genre">
            <Select
              label="Genre"
              list={Object.keys(genres)}
              value={p.genre}
              onChange={(genre) => update({ genre, bpm: genres[genre], target: hip(genre) ? 180 : 300 })}
            />
          </Setup>
          <Setup icon={Activity} label="Tempo">
            <div className="row">
              <NumberField
                aria-label="Tempo"
                value={p.bpm}
                min={50}
                max={220}
                onChange={(bpm) => update({ bpm })}
              />{' '}
              BPM
            </div>
          </Setup>
          <Setup icon={Clock3} label="Target length">
            <Select
              label="Target length"
              list={Array.from({ length: 57 }, (_, j) => clock(60 + j * 15))}
              value={clock(p.target)}
              onChange={(s) => update({ target: +s.split(':')[0] * 60 + +s.split(':')[1] })}
            />
          </Setup>
          <Setup icon={SlidersHorizontal} label="Feel">
            <Select
              label="Feel"
              list={['Driving', 'Minimal', 'Hypnotic', 'Explosive', 'Experimental']}
              value={p.vibe}
              onChange={(vibe) => update({ vibe })}
            />
          </Setup>
          <button className="primary" onClick={create}>
            <WandSparkles />
            Generate
          </button>
        </section>
        <section className="timeline">
          <div className="row toolbar">
            <Btn
              title="Back to start"
              onClick={() => {
                halt()
                seek(0)
                viewport.current.scrollLeft = 0
              }}
            >
              <SkipBack fill="currentColor" size={16} />
            </Btn>
            <Btn
              className="round dark"
              title={running ? 'Pause' : 'Play arrangement'}
              onClick={() => (running ? halt() : run())}
            >
              {running ? <Pause size={16} fill="currentColor" /> : <Play size={16} fill="currentColor" />}
            </Btn>
            <Btn
              title="Loop from current position"
              className={loop ? 'accent' : ''}
              onClick={() => {
                L(!loop)
                if (running) run(position, total, !loop)
              }}
            >
              <Repeat2 />
            </Btn>
            <div className="time">
              {clock((position * 240) / p.bpm)} <span>/ {duration}</span>
            </div>
            <i />
            <span className="stats">
              {arr.length} sections <b>·</b> {total} bars <b>·</b> 4/4
            </span>
            <div className="row push tools">
              <button onClick={() => dialog('Add section')}>
                <Plus />
                Add section
              </button>
              <i />
              <Btn
                title="Keep total length when resizing"
                className={locked ? 'accent' : ''}
                disabled={arr.length < 2}
                onClick={() => {
                  LockLength(!locked)
                  say(
                    locked
                      ? 'Free resizing'
                      : 'Resize trades bars with the next section or previous at the end',
                  )
                }}
              >
                {locked ? <Lock size={15} /> : <Unlock size={15} />}
              </Btn>
              <div className="row snap">
                <Grid2x2 size={15} />
                <Select
                  label="Resize snap"
                  value={snap + ' bar' + (snap > 1 ? 's' : '')}
                  list={['1 bar', '2 bars', '4 bars', '8 bars', '16 bars']}
                  onChange={(s) => S(parseInt(s))}
                />
              </div>
              <i />
              <Btn title="Zoom out" disabled={zoom === 1} onClick={() => Z(Math.max(1, zoom - 0.5))}>
                <ZoomOut />
              </Btn>
              <Btn title="Zoom in" disabled={zoom >= 5} onClick={() => Z(zoom + 0.5)}>
                <ZoomIn />
              </Btn>
            </div>
          </div>
          <div className="viewport" ref={viewport}>
            <div className="canvas" style={{ width }}>
              <div
                className="ruler"
                onClick={(e) =>
                  jump(
                    Math.floor(((e.clientX - e.currentTarget.getBoundingClientRect().left) / width) * total),
                  )
                }
              >
                {Array.from({ length: Math.ceil(dt / step) }, (_, j) => (
                  <span key={j} style={{ left: ((j * step) / dt) * 100 + '%' }}>
                    {j * step + 1}
                  </span>
                ))}
              </div>
              <div className="clips">
                {display.map((s, j) => {
                  let pct = (s.bars / dt) * 100,
                    compact = (pct * width) / 100 < 98
                  return (
                    <div
                      key={s.id}
                      role="button"
                      aria-label={s.name + ' section'}
                      tabIndex={0}
                      onKeyDown={(e) => {
                        if (e.key === 'Enter') choose(j, 'Section')
                      }}
                      className={
                        'clip ' +
                        (compact ? 'compact ' : '') +
                        ((tab === 'Section' && i === j) || drag?.k === j ? 'selected' : '')
                      }
                      style={{ width: pct + '%', background: colors[s.color] }}
                      onPointerDown={(e) => reorder(e, j)}
                      title={s.name + ' · Click to edit or drag to move'}
                    >
                      <strong>{s.name}</strong>
                      <span>{s.caption || s.bars + ' bars'}</span>
                      <Wave a={s} width={(width * pct) / 100} />
                      <div className="grip" onPointerDown={(e) => resize(e, j)} title="Drag to resize"></div>
                    </div>
                  )
                })}
              </div>
              <div className="seams">
                {display.slice(1).map((s, j) => (
                  <Btn
                    key={s.id}
                    className={
                      'seam ' +
                      (s.fx.length ? 'filled ' : '') +
                      (tab === 'Transitions' && i === j + 1 ? 'active' : '')
                    }
                    title={
                      display[j].name +
                      ' → ' +
                      s.name +
                      ' · ' +
                      (s.fx.map((f) => f.name).join(' + ') || 'Add transition')
                    }
                    style={{ left: (sum(display.slice(0, j + 1)) / dt) * 100 + '%' }}
                    onClick={() => choose(j + 1, 'Transitions')}
                  >
                    {s.fx.length ? <Zap size={14} fill="currentColor" /> : <Plus size={16} />}
                  </Btn>
                ))}
              </div>
              <Curves arr={display} total={dt} width={width} hide={hide} onEdit={curve} />
              {display.slice(1).map((x, k) => (
                <div
                  className="guide"
                  key={k}
                  style={{ left: (sum(display.slice(0, k + 1)) / dt) * 100 + '%' }}
                />
              ))}
              <div className="needle" style={{ left: (position / total) * 100 + '%' }} />
            </div>
          </div>
          <div className="legend row">
            {lines.map((l, k) => (
              <button
                key={l}
                style={{ opacity: hide[k] ? 0.38 : 1 }}
                onClick={() => {
                  let next = [...hide]
                  next[k] = !hide[k]
                  Hide(next)
                }}
              >
                <em
                  style={{ borderColor: hues[k], color: hues[k], borderStyle: k === 2 ? 'dashed' : 'solid' }}
                />
                {l}
              </button>
            ))}
            <span className="push row">
              <MoveHorizontal size={15} />
              Drag sections to move or resize
            </span>
          </div>
        </section>
        <div ref={panel} className="tabs row">
          {[
            ['Transitions', Zap],
            ['Section', Layers],
            ['Instruments', Grid2x2],
            ['Insights', Lightbulb],
            ['Reference', AudioLines],
            ['Versions', Copy],
          ].map(([t, Icon]) => (
            <button key={t} className={t === tab ? 'current' : ''} onClick={() => choose(i, t)}>
              <Icon />
              {t}
            </button>
          ))}
        </div>
        <Reference
          p={p}
          halt={halt}
          active={tab === 'Reference'}
          apply={(sections, bpm) => {
            update({
              sections,
              bpm: clamp(bpm, 50, 220),
              target: clamp(Math.round((sum(sections) * 240) / clamp(bpm, 50, 220) / 15) * 15, 60, 900),
            })
            seek(0)
            Z(1)
            choose(1, 'Transitions')
          }}
        />
        {tab === 'Transitions' &&
          (prev ? (
            <>
              <div className="row subhead">
                <Btn
                  className="border"
                  title="Previous transition"
                  disabled={i <= 1}
                  onClick={() => choose(i - 1, tab)}
                >
                  <ChevronLeft />
                </Btn>
                <h2 className="row">
                  <b style={{ background: colors[prev.color] }} />
                  {prev.name}
                  <ArrowRight />
                  <b style={{ background: colors[a.color] }} />
                  {a.name}
                </h2>
                <Btn
                  className="border"
                  title="Next transition"
                  disabled={i >= arr.length - 1}
                  onClick={() => choose(i + 1, tab)}
                >
                  <ChevronRight />
                </Btn>
                <Btn title="Preview transition" onClick={() => (running ? halt() : audition())}>
                  {running ? <Pause /> : <Headphones />}
                </Btn>
                <div className="push row">
                  <button
                    onClick={() => {
                      O((offset + 3) % picks.length)
                    }}
                  >
                    <Shuffle />
                    New ideas
                  </button>
                  <button className="border" onClick={() => dialog('Transition library')}>
                    <BookOpen />
                    Library <span>{ideas.length}</span>
                  </button>
                </div>
              </div>
              <Designer
                key={a.id}
                a={a}
                prev={prev}
                genre={p.genre}
                buffer={buffer}
                copy={(fx) => {
                  copy(fx)
                  say('Stack copied')
                }}
                change={(fx) => edit(i, { fx })}
                swap={(f) => {
                  dialog('Transition library')
                  B(f.id)
                }}
                recipe={(f) => {
                  B(null)
                  D(f)
                  M('Recipe')
                }}
                preview={(dry) => audition(null, dry)}
                library={() => dialog('Transition library')}
              />
              <div className="cards">{shown.map(card)}</div>
            </>
          ) : (
            <section>Add another section to create a transition.</section>
          ))}
        {tab === 'Section' && (
          <section className="editor" key={a.id}>
            <div className="row edits">
              <Btn title="Move left" disabled={!i} onClick={() => move(i, i - 1)}>
                <ChevronLeft />
              </Btn>
              <input
                aria-label="Section name"
                value={a.name}
                maxLength="36"
                onChange={(e) => edit(i, { name: e.target.value })}
              />
              <Btn title="Move right" disabled={i === arr.length - 1} onClick={() => move(i, i + 1)}>
                <ChevronRight />
              </Btn>
              <NumberField
                aria-label="Section bars"
                min={1}
                max={512}
                value={a.bars}
                onChange={(bars) => update({ sections: resizeResult(i, bars) })}
              />
              bars
              <div className="palette row">
                {colors.map((c, k) => (
                  <Btn
                    title={'Color ' + (k + 1)}
                    key={c}
                    style={{ background: c }}
                    onClick={() => edit(i, { color: k })}
                  >
                    {a.color === k && <Check size={14} />}
                  </Btn>
                ))}
              </div>
              <div className="row push">
                <button onClick={() => insert({ ...a, id: uid(), fx: [] }, i + 1)}>
                  <Copy />
                  Duplicate
                </button>
                <button
                  disabled={a.bars < 2}
                  onClick={() => {
                    let next = [...arr]
                    next.splice(
                      i,
                      1,
                      { ...a, bars: Math.floor(a.bars / 2) },
                      { ...a, bars: Math.ceil(a.bars / 2), id: uid(), fx: [] },
                    )
                    update({ sections: next })
                  }}
                >
                  <Scissors />
                  Split
                </button>
                <Btn
                  title="Delete section"
                  disabled={arr.length < 2}
                  onClick={() => {
                    update({ sections: arr.filter((_, k) => k !== i) })
                    I(Math.max(0, i - 1))
                  }}
                >
                  <Trash2 />
                </Btn>
              </div>
            </div>
            <div className="columns">
              <div>
                {lines.map((l, k) => (
                  <label className="row slider" key={l}>
                    {l}
                    <input
                      type="range"
                      min="0"
                      max="100"
                      value={a.levels[k]}
                      style={{ accentColor: hues[k] }}
                      onChange={(e) =>
                        edit(i, { levels: a.levels.map((v, j) => (j === k ? +e.target.value : v)) })
                      }
                    />
                    {a.levels[k]}%
                  </label>
                ))}
              </div>
              <div>
                <p>{types[a.type][5]}</p>
                <textarea
                  value={a.notes}
                  placeholder="Production notes…"
                  onChange={(e) => edit(i, { notes: e.target.value })}
                />
              </div>
            </div>
          </section>
        )}
        {tab === 'Instruments' && (
          <section className="editor">
            <div className="row edits">
              <h3>Instrument activity</h3>
              <span>Click to cycle through off, partial and full</span>
              <button className="border push" onClick={() => loopFile.current.click()}>
                <Music2 />
                Import MIDI loop
              </button>
              <button
                className="border"
                onClick={() =>
                  update({
                    tracks: [...p.tracks, 'New track'],
                    sections: arr.map((s) => ({ ...s, parts: [...s.parts, 0] })),
                  })
                }
              >
                <Plus />
                Add track
              </button>
            </div>
            <div className="scroll">
              <table>
                <thead>
                  <tr>
                    <th />
                    {arr.map((s) => (
                      <th key={s.id}>{s.name}</th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  {p.tracks.map((tr, k) => (
                    <tr key={k}>
                      <td>
                        <input
                          aria-label={'Track ' + (k + 1)}
                          value={tr}
                          onChange={(e) =>
                            update({ tracks: p.tracks.map((t, j) => (j === k ? e.target.value : t)) })
                          }
                        />
                      </td>
                      {arr.map((s, j) => (
                        <td key={s.id}>
                          <Btn
                            title={tr + ' · ' + s.name + ' · ' + ['Off', 'Partial', 'Full'][s.parts[k]]}
                            style={{
                              background:
                                s.parts[k] === 2
                                  ? colors[s.color]
                                  : s.parts[k] === 1
                                    ? 'linear-gradient(90deg,' + colors[s.color] + ' 50%,#f2f2ef 50%)'
                                    : '#f2f2ef',
                            }}
                            onClick={() =>
                              edit(j, { parts: s.parts.map((v, n) => (n === k ? (v + 1) % 3 : v)) })
                            }
                          />
                        </td>
                      ))}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
            <p>
              {p.phrase
                ? 'Previewing the imported phrase. Only rows with source notes can play.'
                : 'The preview uses the first nine rows as fixed synth voices. Extra rows are for planning and export.'}
            </p>
          </section>
        )}
        {tab === 'Versions' && (
          <section className="editor">
            <div className="row designbar">
              <h3>Compare arrangements</h3>
              <button
                className="dark push"
                disabled={versions.length >= 8}
                onClick={() => replaceVersions([p, ...versions])}
              >
                <Plus />
                Save version
              </button>
            </div>
            <p>
              Up to eight versions in this browser. Each colored strip fits the full track. Click a block to
              hear it.
            </p>
            {[p, ...versions].map((v, index) => (
              <div className="version" key={index}>
                <div className="row">
                  <strong>
                    {index ? 'V' + (versions.length - index + 1) : 'Current'} · {v.title}
                  </strong>
                  <small>
                    {v.bpm} BPM · {clock((sum(v.sections) * 240) / v.bpm)}
                  </small>
                  {!!index && (
                    <>
                      <button
                        className="border push"
                        onClick={() => {
                          commit(v)
                          seek(0)
                          Z(1)
                          say('Version loaded')
                        }}
                      >
                        Load
                      </button>
                      <Btn
                        title="Delete version"
                        onClick={() => replaceVersions(versions.filter((_, k) => k !== index - 1))}
                      >
                        <Trash2 />
                      </Btn>
                    </>
                  )}
                </div>
                <div className="refstrip">
                  {v.sections.map((s, k) => (
                    <button
                      key={s.id}
                      style={{ flex: s.bars, background: colors[s.color] }}
                      onClick={() => {
                        const bar = sum(v.sections.slice(0, k))
                        run(bar, bar + s.bars, false, v)
                      }}
                    >
                      {s.name} · {s.bars}
                    </button>
                  ))}
                </div>
              </div>
            ))}
          </section>
        )}
        {tab === 'Insights' && (
          <section className="editor insights">
            <h3>Arrangement notes</h3>
            {Math.abs((total * 240) / p.bpm - p.target) > 1 && (
              <p>
                At {p.bpm} BPM, try {Math.round((p.target * p.bpm) / 240)} bars for a length near{' '}
                {clock(p.target)}.
              </p>
            )}
            {arr.map((x, j) => {
              let b = sum(arr.slice(0, j)) + 1,
                former = arr[j - 1]
              return (
                <div key={x.id}>
                  <button onClick={() => choose(j, 'Section')}>
                    Bar {b} · {x.name}
                    <ArrowUpRight size={14} />
                  </button>
                  <p>
                    <span style={{ whiteSpace: 'pre-line' }}>{x.notes || types[x.type][5]}</span>{' '}
                    {x.bars >= 16
                      ? 'At bar ' +
                        (b + Math.floor(x.bars / 2)) +
                        ', ' +
                        (hip(p.genre)
                          ? 'mute the sample for a snare hit.'
                          : 'swap one percussion layer for its reversed tail.')
                      : ''}{' '}
                    {j > 0 &&
                    x.parts[0] &&
                    x.parts[1] &&
                    former.parts[0] &&
                    former.parts[1] &&
                    former.bars + x.bars >= 32
                      ? 'Kick and bass run through both sections. Try Kick cut at bar ' + b + '. '
                      : ''}
                    {['Drop', 'Hook', 'Peak'].includes(x.type) &&
                    arr
                      .slice(0, j)
                      .some(
                        (z) => ['Drop', 'Hook', 'Peak'].includes(z.type) && z.parts.join() === x.parts.join(),
                      )
                      ? 'This payoff repeats the same layers. Save a lead or vocal response for this pass. '
                      : ''}
                    {j > 0 && x.levels[0] - former.levels[0] >= 35 && !x.fx.some((f) => !f.mute)
                      ? 'Large energy jump with no transition. Try a short vacuum drop or keep the hard cut. '
                      : ''}
                    {former && former.levels[1] > 75 && x.levels[1] > 70
                      ? 'Tension stays high here. Try a beat of silence.'
                      : ''}{' '}
                    {former && former.parts.join() === x.parts.join()
                      ? 'The instrument layers repeat. Try holding back a part.'
                      : ''}
                  </p>
                </div>
              )
            })}
          </section>
        )}
      </main>
      <input
        type="file"
        accept=".mid,.midi"
        hidden
        ref={loopFile}
        onChange={async (e) => {
          const source = e.target.files[0]
          if (!source) return
          try {
            const result = readLoop(await source.arrayBuffer())
            setLoaded({ ...result, name: source.name })
            M('Import loop')
          } catch (err) {
            say(err.message)
          }
          e.target.value = ''
        }}
      />
      <input
        type="file"
        ref={file}
        hidden
        accept=".json"
        onChange={async (e) => {
          try {
            let project = validate(JSON.parse(await e.target.files[0].text()))
            commit(project)
            seek(0)
            Z(1)
            choose(1, 'Transitions')
            M('')
            say('Project opened')
          } catch {
            say('Choose a valid Forma project file')
          }
          e.target.value = ''
        }}
      />
      {modal && (
        <div
          className="overlay"
          onMouseDown={(e) => {
            if (e.target === e.currentTarget) {
              B(null)
              M('')
            }
          }}
        >
          <section
            role="dialog"
            aria-modal="true"
            className={'dialog ' + (modal === 'Transition library' ? 'wide' : '')}
          >
            <div className="row">
              <h2>{modal === 'Recipe' ? detail.name : swap ? 'Replace transition' : modal}</h2>
              <Btn
                className="push"
                title="Close"
                onClick={() => {
                  B(null)
                  M('')
                }}
              >
                <X />
              </Btn>
            </div>
            {modal === 'Arrange idea' && (
              <>
                <h3>{incoming.title}</h3>
                <p>
                  Use this four-bar phrase at {incoming.bpm} BPM in a new {incoming.genre} arrangement. The
                  preview uses synth voices for the source notes. Original effects and samples stay in Idea
                  Studio.
                </p>
                <p>Save your current project first to keep a copy.</p>
                <button className="option" onClick={() => save(JSON.stringify(p), p.title + '.json')}>
                  <Save />
                  Save current project
                </button>
                <button
                  className="primary"
                  onClick={() => {
                    commit(incoming)
                    choose(
                      incoming.sections.findIndex((s) => ['Drop', 'Hook'].includes(s.type)),
                      'Transitions',
                    )
                    M('')
                    seek(0)
                    try {
                      window.history.replaceState(null, '', location.pathname)
                    } catch {}
                  }}
                >
                  Arrange {incoming.title}
                </button>
              </>
            )}
            {modal === 'Import loop' && (
              <>
                <h3>{loaded.name}</h3>
                <p>
                  Repeat the first four bars through your sections, following the instrument grid. One- and
                  two-bar loops repeat to fill the phrase. Tempo stays at {p.bpm} BPM.
                </p>
                <p>{[...new Set(loaded.notes.map((n) => p.tracks[n[0]]))].join(' · ')}</p>
                <button
                  className="primary"
                  onClick={() => {
                    update({ phrase: loaded.notes })
                    M('')
                    seek(0)
                    T('Instruments')
                  }}
                >
                  Use this loop
                </button>
              </>
            )}
            {modal === 'Project' && (
              <>
                <label>
                  Project name
                  <input maxLength="48" value={p.title} onChange={(e) => update({ title: e.target.value })} />
                </label>
                <button className="option" onClick={() => loopFile.current.click()}>
                  <Music2 />
                  Import MIDI loop
                </button>
                <button className="option" onClick={() => save(JSON.stringify(p), p.title + '.json')}>
                  <Save />
                  Save project file
                </button>
                {p.phrase && (
                  <button
                    className="option"
                    onClick={() => {
                      update({ phrase: null })
                      M('')
                    }}
                  >
                    Switch to built-in synth patterns
                  </button>
                )}
                <button className="option" onClick={() => file.current.click()}>
                  <FolderOpen />
                  Open project file
                </button>
                <p>
                  Changes save locally in this browser when storage is available. Download a file to keep a
                  version.
                </p>
              </>
            )}
            {modal === 'Add section' && (
              <>
                <p>Insert after {a.name}</p>
                <div className="choices">
                  {Object.keys(types).map((t) => (
                    <button
                      key={t}
                      style={{ background: colors[types[t][0]] }}
                      onClick={() => {
                        let x = section(t, hip(p.genre) ? 8 : 16)
                        x.parts = p.tracks.map((_, k) => x.parts[k] || 0)
                        insert(x, i + 1)
                      }}
                    >
                      {t}
                    </button>
                  ))}
                </div>
              </>
            )}
            {modal === 'Export' && (
              <>
                <p>
                  {p.title} · {p.bpm} BPM · {total} bars · {duration}
                </p>
                <button className="option" onClick={() => pack(p)}>
                  <AudioLines />
                  Ableton guide pack <span>ZIP</span>
                </button>
                <p>
                  Includes transition patterns, MIDI CC envelopes, WAV effects, notes, a project backup and an
                  experimental Live 11/12 control surface script for named, colored clips. Untested in Live.
                  Read the setup instructions before installing.
                </p>
                {p.phrase && (
                  <button className="option" onClick={() => save(phraseMidi(p), p.title + ' - Arranged.mid')}>
                    <Music2 />
                    Arranged loop notes <span>MID</span>
                  </button>
                )}
                <button
                  className="option"
                  onClick={() => save(transitionMidi(p), p.title + ' - Transitions.mid')}
                >
                  <SlidersHorizontal />
                  Transition patterns &amp; curves <span>MID</span>
                </button>
                <p>
                  Pattern triggers and CC 74 per active lane. Map CC 20, 21 and 22 to follow energy, tension
                  and space.
                </p>
                <button className="option" onClick={() => save(midi(p), p.title + '.mid')}>
                  <FileMusic />
                  MIDI section guide <span>MID</span>
                </button>
                <p>
                  One note per section with tempo and markers. Use an empty MIDI track. Live may omit marker
                  names and colors.
                </p>
                <button className="option" onClick={() => save(plan(p), p.title + '.txt')}>
                  <BookOpen />
                  Production notes <span>TXT</span>
                </button>
                <button className="option" onClick={() => save(JSON.stringify(p), p.title + '.json')}>
                  <Save />
                  Editable project <span>JSON</span>
                </button>
              </>
            )}
            {modal === 'Transition library' && (
              <>
                <p>
                  {prev.name} → {a.name} · {filtered.length} ideas
                </p>
                <input
                  placeholder="Search techniques…"
                  value={query}
                  onChange={(e) => {
                    U(e.target.value)
                    O(0)
                  }}
                />
                <div className="row filters">
                  {[
                    'All',
                    'Sweep',
                    'Drums',
                    'Space',
                    'Echo',
                    'Pitch',
                    'Wild',
                    'Lift',
                    'Blend',
                    'Release',
                  ].map((q) => (
                    <button
                      className={q === filter ? 'dark' : 'border'}
                      key={q}
                      onClick={() => {
                        Q(q)
                        O(0)
                      }}
                    >
                      {q}
                    </button>
                  ))}
                </div>
                <div className="cards">{filtered.map(card)}</div>
                {!filtered.length && <p>No matches. Try another filter or search term.</p>}
              </>
            )}
            {modal === 'Recipe' && (
              <>
                <div className="recipe">
                  <Art kind={detail.kind} />
                  <span className={'tag ' + detail.kind}>
                    {detail.mood} · {detail.kind}
                  </span>
                  <p>{detail.tip}</p>
                </div>
                <h4>
                  Bar {start + 1 - Math.min(span(detail), prev.bars)} → {start + 1 - (detail.lead || 0) / 4} ·{' '}
                  {a.name}
                </h4>
                <p>{detail.detail}</p>
                <p>
                  Preview sketches the {detail.kind.toLowerCase()} effect with synth sounds. Use these steps
                  to recreate the full technique in your DAW.
                </p>
                <div className="row">
                  <button className="border" onClick={() => (running ? halt() : audition(detail))}>
                    {running ? <Pause /> : <Headphones />}Preview
                  </button>
                  <button
                    className="primary push"
                    disabled={a.fx.some((f) => f.i === detail.i)}
                    onClick={() => apply(detail)}
                  >
                    {a.fx.some((f) => f.i === detail.i) ? 'Added' : swap ? 'Replace' : 'Add transition'}
                  </button>
                </div>
              </>
            )}
          </section>
        </div>
      )}
      {msg && (
        <div className="toast" role="status">
          {msg}
        </div>
      )}
    </>
  )
}
createRoot(document.getElementById('root')).render(<App />)
