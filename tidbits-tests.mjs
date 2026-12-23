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

// The puzzle: suggestions before, after and "like this", plain and melted, for every idea, and chains of them.
{
  let made = 0, near = 0, joins = 0; const S = [0, 2, 3, 5, 7, 8, 10];
  const check = (d, src, tag, melt) => {
    const now = TB.current(d); made++; assert.ok(now.n.length, tag + ' is empty'); assert.equal(d.steps, src.d.steps); assert.equal(d.type, src.d.type);
    for (const n of [...now.n, ...now.b]) { assert.ok(Number.isFinite(n.p) && n.p >= 24 && n.p <= 100 && n.v > 0 && n.v <= 1 && n.l > 0 && n.s >= 0 && n.s < d.steps, `${tag} ${JSON.stringify(n)}`); }
    // Unmelted pieces stay in the key, apart from the borrowed chords of the dominant, the flat second and the moved hand shape.
    if (!melt && d.root !== 'shape' && !d.plan.some(c => ['V', 'II'].includes(c))) for (const n of now.n) assert.ok(S.includes(((n.p - d.ton) % 12 + 12) % 12), `${tag} leaves the key: ${n.p} over ${d.plan}`);
    if (d.type === 'chords') { const g = {}; for (const n of now.n) (g[n.s] ??= []).push(n.p); for (const c of Object.values(g)) assert.ok(c.length >= 3 && Math.max(...c) - Math.min(...c) <= 14, tag + ' voicing ' + c); }
    assert.notEqual(TB.signature(now), TB.signature(src.now), tag + ' repeats its neighbour'); for (let m = 1; m < 8; m++) assert.ok(TB.current(d, [m & 1, m & 2, m & 4]).n.length, tag); return {d, now};
  };
  for (const d0 of TB.IDEAS) {
    const src = {d: d0, now: TB.current(d0)};
    for (const where of ['before', 'after', 'like']) for (let melt = 0; melt < 4; melt++) {
      const seen = new Set(), avoid = [];
      for (let seed = 1; seed <= 12; seed++) {
        const c = {src, where, prev: where === 'after' ? src : null, next: where === 'before' ? src : null, melt, seed, avoid: [...avoid]}, d = TB.suggest(c), x = check(d, src, `${d0.id} ${where} melt ${melt} seed ${seed}`, melt);
        assert.equal(TB.signature(TB.current(TB.suggest(c))), TB.signature(x.now), 'same seed, same piece'); avoid.push(TB.signature(x.now)); seen.add(TB.signature(x.now));
        if (!melt && d0.type !== 'chords' && where !== 'like') { joins++; const [a, b] = where === 'after' ? [src.now, x.now] : [x.now, src.now]; if (Math.abs(a.n.at(-1).p - b.n[0].p) <= 12) near++; }
      }
      assert.ok(seen.size >= 11, `${d0.id} ${where}: only ${seen.size} of 12 differ`);
    }
    // Grow a chain of eight, each piece from its neighbour, and write it as one MIDI file.
    let ch = [src]; for (let i = 0; i < 7; i++) { const before = i % 3 === 2, s = before ? ch[0] : ch.at(-1), d = TB.suggest({src: s, where: before ? 'before' : 'after', prev: before ? null : s, next: before ? s : null, melt: 0, seed: 99 + i}); const x = check(d, s, d0.id + ' chain ' + i, 0); before ? ch.unshift(x) : ch.push(x); }
    const c = TB.chain(ch); assert.equal(c.d.steps, d0.steps * 8); assert.equal(c.now.n.length, ch.reduce((a, x) => a + x.now.n.length, 0)); assert.ok(TB.midiFile(c.d, c.now, 120, true).length > 200);
  }
  assert.ok(near / joins > .95, `joins within an octave: ${near}/${joins}`);
  console.log(`PASS puzzle: ${made} pieces, ${near}/${joins} joins within an octave, 15 chains of eight.`);
}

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
    for (const id of ['offbeat', 'two', 'leap']) { const d0 = TB.IDEAS.find(d => d.id === id), src = {d: d0, now: TB.current(d0)}, parts = [d0, TB.suggest({src, prev: src, where: 'after', seed: 5}), TB.suggest({src, prev: src, where: 'after', seed: 6, melt: 2})].map(d => ({d, now: TB.current(d), bpm: d0.bpm, sound: d0.sounds[0], drums: true, bed: true})), [L, R] = await TB.renderChain(parts); let e = 0, pk = 0, bad = 0; for (let i = 0; i < L.length; i++) { e += L[i] ** 2 + R[i] ** 2; pk = Math.max(pk, Math.abs(L[i]), Math.abs(R[i])); if (!Number.isFinite(L[i])) bad++; } out.push({id, mode: 'solo', loud: 0, rms: +(10 * Math.log10(e / L.length / 2)).toFixed(1), peak: +(pk / 1.6).toFixed(2), seam: 0, bad}); }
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
  // Puzzle: grow both ways, re-roll, melt, step back, remove, save, put aside and bring back.
  await page.click('#play'); assert.equal(await get(() => TIDBITS.playing), ''); const pzl = () => get(() => TIDBITS.pz.length), nm = () => page.textContent('#name'), first = await nm();
  await page.click('#after'); assert.equal(await pzl(), 2); assert.equal(await get(() => TIDBITS.sel), 1); assert.equal(await get(() => TIDBITS.playing), 'puzzle'); assert.notEqual(await nm(), first);
  await page.keyboard.press('b'); assert.equal(await pzl(), 3); assert.equal(await get(() => TIDBITS.sel), 1);
  const sg = () => get(() => TB.signature(TIDBITS.st.now)), s1 = await sg(); await page.click('#like'); assert.notEqual(await sg(), s1); await page.click('#melt'); assert.equal(await get(() => TIDBITS.st.d.melt), 1); await page.click('#undo'); await page.click('#undo'); assert.equal(await sg(), s1); assert.ok(await page.isHidden('#undo'));
  await page.click('.tile >> nth=0'); assert.equal(await nm(), first); await page.waitForTimeout(500); assert.equal(await page.locator('.tile.playing').count(), 1); if (shots) await page.screenshot({path: shots + '/tidbits-puzzle.png', fullPage: true});
  for (const id of ['midiAll', 'wavAll']) { const [dl] = await Promise.all([page.waitForEvent('download'), page.click('#' + id)]); assert.ok(fs.statSync(await dl.path()).size > 200, id); }
  await page.keyboard.press('n'); assert.equal(await pzl(), 1); await page.click('#restore'); assert.equal(await pzl(), 3); await page.reload(); assert.equal(await pzl(), 1); await page.click('#restore'); assert.equal(await pzl(), 3); await page.click('#remove'); assert.equal(await pzl(), 2);
  await page.click('#play');
  const h = await page.textContent('#name'); await page.keyboard.press('n'); assert.notEqual(await page.textContent('#name'), h); await page.waitForTimeout(300); await page.keyboard.press('Space'); assert.equal(await page.textContent('#play'), 'Play');
  await get(() => TIDBITS.pick(TB.IDEAS.find(d => d.id === 'two'))); if (shots) { await page.waitForTimeout(350); await page.screenshot({path: shots + '/tidbits-chords.png', fullPage: true}); }
  await page.setViewportSize({width: 390, height: 844}); await get(() => TIDBITS.pick(TB.IDEAS.find(d => d.id === 'leap'))); await page.waitForTimeout(350);
  assert.ok(await get(() => document.documentElement.scrollWidth <= innerWidth), 'phone overflow'); if (shots) await page.screenshot({path: shots + '/tidbits-phone.png'});
  assert.deepEqual(errs, []); await br.close(); console.log('PASS renders, playback, editing, downloads, phone layout.');
}
