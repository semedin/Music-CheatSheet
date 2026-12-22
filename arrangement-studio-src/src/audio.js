import { activity, strike, gate } from './lane'
import { hip } from './music'
let ctx, master, noise, timer
export function stop() {
  clearInterval(timer)
  if (master) {
    master.gain.setTargetAtTime(0, ctx.currentTime, 0.009)
    let node = master
    setTimeout(() => node.disconnect(), 200)
    master = null
  }
}
export function play(p, from, end, loop, progress, done) {
  stop()
  ctx ??= new AudioContext()
  ctx.resume()
  master = ctx.createGain()
  master.gain.value = 0.45
  master.connect(ctx.destination)
  if (!noise) {
    noise = ctx.createBuffer(1, ctx.sampleRate, ctx.sampleRate)
    let buf = noise.getChannelData(0)
    for (let i = 0; i < buf.length; i++) buf[i] = Math.random() * 2 - 1
  }
  let step = 60 / p.bpm / 4,
    origin = ctx.currentTime + 0.05,
    next = origin,
    n = 0,
    rap = hip(p.genre)
  let start = Math.floor(from * 16),
    last = end * 16
  let scale = 1
  function hit(t, type, f, len, v, to, filter = 0) {
    v *= scale
    if (v <= 0) return
    let src = type === 'noise' ? ctx.createBufferSource() : ctx.createOscillator(),
      gain = ctx.createGain()
    if (type === 'noise') src.buffer = noise
    else {
      src.type = type
      src.frequency.setValueAtTime(f, t)
      if (to) src.frequency.exponentialRampToValueAtTime(to, t + len * 0.6)
    }
    gain.gain.setValueAtTime(0, t)
    gain.gain.linearRampToValueAtTime(v, t + 0.004)
    gain.gain.exponentialRampToValueAtTime(0.0001, t + len)
    if (filter) {
      let bp = ctx.createBiquadFilter()
      bp.type = 'bandpass'
      bp.frequency.value = filter
      src.connect(bp)
      bp.connect(gain)
    } else src.connect(gain)
    gain.connect(master)
    src.start(t)
    src.stop(t + len)
  }
  const phrase = Array.from({ length: 64 }, () => [])
  for (let note of p.phrase || []) phrase[Math.floor(note[1] / 120)].push(note)
  function tick(pos, t) {
    let j = 0
    while (j < p.sections.length - 1 && pos >= p.sections[j].bars * 16) pos -= p.sections[j++].bars * 16
    let a = p.sections[j],
      k = pos % 16,
      remain = a.bars * 16 - pos
    let [e, tens, s] = a.levels,
      vol = (0.44 + e / 165) * (1 - s / 125)
    let fx = p.sections[j + 1]?.fx || []
    for (let x of fx) {
      let stroke = activity(x, remain)
      if (!stroke) continue
      let { d, amount: r, gain } = stroke
      scale = gain
      if (x.pattern != null) {
        const note = strike(x, stroke)
        if (note) {
          const freq = 440 * 2 ** ((note.n - 69) / 12)
          scale = note.v / 127
          if (note.drum) {
            hit(t, 'noise', 0, 0.12, 0.19, 0, 700 + 150 * x.index)
            hit(t, 'triangle', freq * 3, 0.16, 0.22, freq)
          } else if (x.kind === 'Sweep') hit(t, 'noise', 0, 0.27, 0.25, 0, 400 + 7200 * r)
          else {
            hit(t, 'triangle', freq, 0.21, 0.23, freq * (1 + r * 0.035))
            if (x.kind === 'Echo') hit(t + step * 3, 'sine', freq, 0.42, 0.12)
          }
        }
        continue
      }
      if (x.i === 10 && d <= 8) {
        if (d === 8) for (let q = 0; q < 6; q++) hit(t + (q * step * 8) / 6, 'noise', 0, 0.1, 0.26, 0, 7100)
        continue
      }
      if (x.i === 16) {
        if (d % 3 === 0) hit(t, 'triangle', 810, 0.15, 0.25, 440)
        continue
      }
      if (x.i === 32) {
        if (d % 3 === 0) hit(t, 'sine', 180 + 160 * r, 0.28, 0.36, 110 - 55 * r)
        continue
      }
      if (x.i === 13) {
        if (r > 0.5) hit(t, 'triangle', 880, 0.09, 0.19, 340)
        continue
      }
      if (x.i === 23) {
        if (k % 2 === 0) hit(t, 'triangle', 55, 0.24, 0.31, 55 * Math.pow(2, r))
        continue
      }
      if (x.i === 21) {
        hit(t, 'sawtooth', 110 + 55 * Math.floor(r * 4), 0.11, 0.07, 220, 900 + 2000 * r)
        continue
      }
      if (x.i === 34) {
        hit(t, 'noise', 0, 0.23, 0.033, 0, 2700)
        continue
      }
      if (x.i === 5) {
        continue
      }
      if (x.kind === 'Sweep')
        hit(t, 'noise', 0, 0.28, 0.18 * r, 0, 500 + 7800 * (x.mood === 'Release' ? 1 - r : r))
      if (x.kind === 'Pitch' && k % 2 === 0)
        hit(t, 'triangle', 110, 0.24, 0.21, 55 * Math.pow(4, x.mood === 'Release' ? 1 - r : r))
      if (x.kind === 'Drums' && (r > 0.74 || k % 2 === 0))
        hit(t, 'noise', 0, 0.14, 0.12 + r * 0.23, 0, 1300 + r * 1700)

      if (x.kind === 'Echo' && d % 6 === 0)
        for (let l = 0; l < 4; l++) hit(t + l * step * 3, 'sine', 659, 0.43, 0.15 / (l + 1))
    }
    scale = 1
    let v = (i) => fx.reduce((gain, f) => gain * gate(f, remain, i), ((a.parts[i] || 0) * vol) / 2),
      root = [55, 55, 65.41, 49][Math.floor(pos / 16) % 4]
    if (p.phrase) {
      for (const [i, tick, d, n, vel] of phrase[pos % 64]) {
        let when = t + ((tick % 120) / 120) * step,
          length = Math.min(1.25, (d / 120) * step),
          gain = (v(i) * vel) / 127
        if (i === 0) hit(when, 'sine', 158, 0.39, 0.9 * gain, 34)
        else if (i >= 2 && i <= 4)
          hit(when, 'noise', 0, i === 2 ? 0.18 : 0.09, 0.32 * gain, 0, i === 3 ? 7800 : 1950)
        else
          hit(
            when,
            i === 1 ? 'triangle' : 'sine',
            440 * 2 ** ((n - 69) / 12),
            length,
            (i === 1 ? 0.54 : 0.17) * gain,
          )
      }
      return
    }
    if (rap ? [0, 7, 10, 14].includes(k) : k % 4 === 0) hit(t, 'sine', 158, 0.39, 0.96 * v(0), 34)
    if (/Trap|Drill/.test(p.genre) ? k === 8 : k === 4 || k === 12) {
      hit(t, 'noise', 0, 0.19, 0.54 * v(2), 0, 1750)
      hit(t, 'triangle', 187, 0.13, 0.2 * v(2), 98)
    }
    if (k % 2 === 0 || tens > 80)
      hit(t, 'noise', 0, k % 4 === 2 ? 0.121 : 0.05, 0.19 * v(3) * (k % 4 === 2 ? 1 : 0.5), 0, 8650)
    if ([3, 9, 15].includes(k)) hit(t, 'triangle', 410, 0.082, 0.14 * v(4), 270)
    if (rap ? [0, 7, 10].includes(k) : [2, 6, 9, 14].includes(k))
      hit(t, 'triangle', root, step * (rap ? 7 : 3), 0.52 * v(1))
    if ([2, 10].includes(k)) for (let f of [4, 4.76, 6]) hit(t, 'triangle', root * f, 0.43, 0.094 * v(5))
    if ([0, 3, 7, 10, 14].includes(k))
      hit(t, 'sine', root * [8, 6, 9, 8, 12][[0, 3, 7, 10, 14].indexOf(k)], 0.37, 0.16 * v(6))
    if (k === 6) hit(t, 'triangle', root * 6, 0.36, 0.15 * v(7), root * 5)
    if (k % 4 === 0) hit(t, 'noise', 0, 0.63, 0.055 * v(8), 0, 790)
  }
  function position(count) {
    return loop ? start + (count % (last - start)) : start + count
  }
  function run() {
    if (next < ctx.currentTime - 0.3) {
      n = Math.floor((ctx.currentTime - origin) / step)
      next = origin + n * step
    }
    while (next < ctx.currentTime + 0.11) {
      let pos = position(n)
      if (pos >= last) break
      tick(pos, next)
      n++
      next = origin + n * step
    }
    let pos = position(Math.max(0, (ctx.currentTime - origin) / step))
    if (pos >= last) {
      stop()
      done()
    } else progress(pos / 16)
  }
  timer = setInterval(run, 28)
  run()
}
