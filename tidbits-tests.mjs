// Checks Tidbits' ideas, twists and MIDI in plain Node. With --browser it also renders every loop
// and drives the page in Chromium:  node tidbits-tests.mjs [--browser [screenshot folder] [--ui | --renders]]
import fs from 'node:fs';
import assert from 'node:assert/strict';
import {createRequire} from 'node:module';
import {fileURLToPath} from 'node:url';
const file = fileURLToPath(new URL('tidbits.html', import.meta.url)), html = fs.readFileSync(file, 'utf8');
const TB = new Function(html.match(/tidbits-engine:start \*\/([\s\S]*?)\/\* tidbits-engine:end/)[1] + ';return TB')();
const sig = x => JSON.stringify([x.n, x.b]);
assert.equal(TB.IDEAS.length, 15); assert.equal(TB.midi('C3'), 60);
let states = 0;
for (const d of TB.IDEAS) {
  const plain = sig(TB.current(d));
  assert.ok(d.sounds.length === 10 && d.sounds.every(s => TB.SOUNDS[s]), d.id);
  for (let m = 0; m < 8; m++) {
    const on = [m & 1, m & 2, m & 4], x = TB.current(d, on), tag = `${d.id} twists ${m}`; states++;
    assert.ok(x.n.length, tag + ' went silent');
    for (const n of [...x.n, ...x.b]) assert.ok(n.p >= 21 && n.p <= 96 && n.v > 0 && n.v <= 1 && n.s >= 0 && n.s < d.steps, `${tag}: ${JSON.stringify(n)}`);
    assert.equal(new Set(x.n.map(n => n.s + '/' + n.p)).size, x.n.length, tag + ' doubles a note');
    if ([1, 2, 4].includes(m)) assert.notEqual(sig(x), plain, tag + ' does nothing');
    // Parse the MIDI: every note-on is closed, and both tracks last exactly the loop.
    const b = TB.midiFile(d, x, d.bpm, true), dv = new DataView(b.buffer); let o = 14, count = 0;
    for (let t = 0; t < dv.getUint16(10); t++) {
      const end = o + 8 + dv.getUint32(o + 4); o += 8; let at = 0; const open = new Set();
      const v = () => { let n = 0, c; do { c = b[o++]; n = n << 7 | c & 127; } while (c & 128); return n; };
      while (o < end) { at += v(); const c = b[o++]; if (c === 255) { o++; const skip = v(); o += skip; } else { const p = b[o++]; o++; if (c === 0x90) { assert.ok(!open.has(p), tag + ' overlapping MIDI'); open.add(p); count++; } else open.delete(p); } }
      assert.equal(open.size, 0, tag); assert.equal(at, d.steps * 120, tag);
    }
    assert.equal(count, x.n.length + x.b.length, tag + ' lost MIDI notes');
  }
  assert.equal(sig(TB.current(d)), plain, d.id + ' was changed by its twists');
}
console.log(`PASS 15 ideas, ${states} twist combinations, MIDI round trip.`);

if (process.argv.includes('--browser')) {
  const shots = process.argv[process.argv.indexOf('--browser') + 1], {chromium} = createRequire(import.meta.url)('playwright');
  const br = await chromium.launch(), page = await br.newPage({viewport: {width: 1200, height: 900}}), errs = [];
  page.on('pageerror', e => errs.push(e.message)); page.on('console', m => m.type() === 'error' && errs.push(m.text()));
  await page.goto('file://' + file + '#offbeat');
  if (!process.argv.includes('--ui')) {
  const rows = await page.evaluate(async () => {
    // Loudest 400 ms after a rough K-weighting (cut the lows, lift the highs), in dB.
    const loud = (L, R) => { let best = 0; const w = 17640, e = new Float64Array(L.length + 1); let lo = [0, 0], hp = [0, 0]; for (let i = 0; i < L.length; i++) { let q = 0; [L[i], R[i]].forEach((x, c) => { lo[c] += (x - lo[c]) * .0055; const y = x - lo[c]; hp[c] += (y - hp[c]) * .2; q += (hp[c] + (y - hp[c]) * 1.58) ** 2; }); e[i + 1] = e[i] + q; if (i >= w) best = Math.max(best, e[i + 1] - e[i + 1 - w]); } return 10 * Math.log10(best / w / 2); };
    const out = [], jobs = TB.IDEAS.flatMap(d => ['full', 'solo'].map(mode => [d, mode]))
      .concat(Object.entries({tresillo: 'bass', shape: 'chords', topnote: 'chords', three: 'melody'}).flatMap(([id, type]) => TB.CHOICES[type].map(s => [TB.IDEAS.find(d => d.id === id), s])));
    const worker = async () => { while (jobs.length) { const [d, mode] = jobs.shift();
      const full = mode === 'full', [L, R] = await TB.render({d, bpm: d.bpm, sound: TB.SOUNDS[mode] ? mode : d.sounds[0], now: TB.current(d), drums: full, bed: full});
      let e = 0, pk = 0, bad = 0; for (let i = 0; i < L.length; i++) { e += L[i] ** 2 + R[i] ** 2; pk = Math.max(pk, Math.abs(L[i]), Math.abs(R[i])); if (!Number.isFinite(L[i])) bad++; }
      out.push({id: d.id, mode, loud: +loud(L, R).toFixed(1), rms: +(10 * Math.log10(e / L.length / 2)).toFixed(1), peak: +pk.toFixed(2), seam: +Math.abs(L[0] - L.at(-1)).toFixed(3), bad});
    } };
    await Promise.all([1, 2, 3, 4].map(worker)); // four renders at a time
    return out;
  });
  console.table(rows);
  // Switching sounds must not jump in level (chords: averaged over short stabs and held notes).
  const level = {}; for (const r of rows) if (!['full', 'solo'].includes(r.mode)) { const k = {tresillo: 'bass', three: 'melody'}[r.id] || 'chords'; ((level[k] ??= {})[r.mode] ??= []).push(r.loud); }
  const gaps = Object.fromEntries(Object.entries(level).map(([k, m]) => { const a = Object.entries(m).map(([n, x]) => [n, x.reduce((p, c) => p + c) / x.length]), mid = a.map(x => x[1]).sort((p, c) => p - c)[a.length >> 1]; return [k, Object.fromEntries(a.map(([n, x]) => [n, +(x - mid).toFixed(1)]))]; }));
  console.log(gaps);
  if (!process.argv.includes('--measure')) for (const [k, m] of Object.entries(gaps)) for (const [n, x] of Object.entries(m)) assert.ok(Math.abs(x) <= 2, `${k} ${n} is ${x} dB off the others`);
  for (const r of rows) { assert.equal(r.bad, 0); assert.ok(r.rms > -36 && r.peak < 1, JSON.stringify(r)); assert.ok(r.seam < .04, 'loop seam ' + JSON.stringify(r)); }
  console.log('PASS every loop renders clean.'); }
  if (process.argv.includes('--renders')) { await br.close(); process.exit(); }
  const get = f => page.evaluate(f), count = () => get(() => TIDBITS.st.now.n.length);
  await page.click('#play'); await page.waitForTimeout(700); assert.equal(await page.textContent('#play'), 'Stop'); assert.equal(await page.getAttribute('#head', 'visibility'), 'visible');
  const n0 = await count(); await page.click('#twists button:nth-child(1)'); assert.equal(await count(), n0 - 1);
  if (shots) await page.screenshot({path: shots + '/tidbits-bass.png'});
  await page.click('#roll .n >> nth=0'); assert.equal(await count(), n0 - 2, 'click removes');
  const box = await page.locator('#roll .n').nth(0).boundingBox(), was = await get(() => TIDBITS.st.now.n[0].p);
  await page.mouse.move(box.x + 5, box.y + 5); await page.mouse.down(); await page.mouse.move(box.x + 5, box.y - box.height * 1.5, {steps: 4}); await page.mouse.up();
  assert.ok(await get(() => TIDBITS.st.now.n[0].p) > was, 'drag raises pitch'); assert.equal(await count(), n0 - 2);
  const rb = await page.locator('#roll').boundingBox(); await page.mouse.click(rb.x + rb.width * .055, rb.y + 6); assert.equal(await count(), n0 - 1, 'click adds');
  await page.click('#reset'); assert.equal(await count(), n0);
  for (const id of ['wav', 'wavSolo', 'midi']) { const [dl] = await Promise.all([page.waitForEvent('download'), page.click('#' + id)]); assert.ok(fs.statSync(await dl.path()).size > 60, id); }
  assert.equal(await page.locator('#sounds button').count(), 10); await page.keyboard.press('s'); assert.equal(await get(() => TIDBITS.st.sound), await get(() => TIDBITS.st.d.sounds[1]));
  const h = await page.textContent('#name'); await page.keyboard.press('n'); assert.notEqual(await page.textContent('#name'), h); await page.waitForTimeout(300); await page.keyboard.press('Space'); assert.equal(await page.textContent('#play'), 'Play');
  await get(() => TIDBITS.pick(TB.IDEAS.find(d => d.id === 'two'))); if (shots) { await page.waitForTimeout(350); await page.screenshot({path: shots + '/tidbits-chords.png', fullPage: true}); }
  await page.setViewportSize({width: 390, height: 844}); await get(() => TIDBITS.pick(TB.IDEAS.find(d => d.id === 'leap'))); await page.waitForTimeout(350);
  assert.ok(await get(() => document.documentElement.scrollWidth <= innerWidth), 'phone overflow'); if (shots) await page.screenshot({path: shots + '/tidbits-phone.png'});
  assert.deepEqual(errs, []); await br.close(); console.log('PASS renders, playback, editing, downloads, phone layout.');
}
