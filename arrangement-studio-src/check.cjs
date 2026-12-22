const assert = require('node:assert/strict')
const build = require('esbuild').buildSync({
  entryPoints: ['src/music.js'],
  bundle: true,
  format: 'cjs',
  write: false,
})
const music = {}
Function('module', build.outputFiles[0].text)(music)
const { generate, defaults, genres, ideas } = music.exports
let count = 0
for (const [genre, tempo] of Object.entries(genres)) {
  for (const bpm of [50, tempo, 220]) {
    for (const vibe of ['Driving', 'Minimal', 'Experimental', 'Hypnotic', 'Explosive']) {
      for (let target = 60; target <= 900; target += 15) {
        const sections = generate({ ...defaults, target, bpm, genre, vibe })
        assert.equal(
          sections.reduce((sum, s) => sum + s.bars, 0),
          Math.round((target * bpm) / 240),
        )
        sections.forEach((s, j) => {
          assert(s.bars > 0 && s.bars <= 512)
          assert(s.levels.every((n) => n >= 0 && n <= 100))
          assert(s.fx.every((f) => f.bars <= sections[j - 1].bars))
        })
        count++
      }
    }
  }
}
console.log(count, 'generated arrangements checked,', ideas.length, 'recipes')

const lane = {}
Function(
  'module',
  require('esbuild').buildSync({ entryPoints: ['src/lane.js'], bundle: true, format: 'cjs', write: false })
    .outputFiles[0].text,
)(lane)
const { fit, activity, span, strike, gate } = lane.exports
assert.equal(new Set(ideas.map((f) => f.name)).size, 156)
ideas.forEach((idea, i) => {
  assert.equal(idea.i, i)
  const f = fit({ ...idea, lead: 3, power: 80 }, 16)
  assert.equal(activity(f, 12), null)
  assert.equal(activity(f, span(f) * 16 + 1), null)
  assert.equal(activity({ ...f, mute: true }, 13), null)
  const hits = []
  for (let k = 13; k <= span(f) * 16; k++) {
    let x = activity(f, k)
    assert(x.gain >= 0 && x.gain <= 0.81)
    let n = strike(f, x)
    if (n) hits.push(n)
  }
  if (i >= 36) assert(hits.length)
  assert(hits.every((x) => x.n >= 0 && x.n <= 127 && x.v >= 1 && x.v <= 127))
})
const gap = fit({ ...ideas[2], lead: 1 }, 2)
assert.equal(gate(gap, 5, 0), 0)
assert.equal(gate(gap, 4, 0), 1)
assert.equal(gate({ ...gap, mute: true }, 6, 0), 1)
console.log('All lane boundaries, pattern triggers, and silence offsets verified')
