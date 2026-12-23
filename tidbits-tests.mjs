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

// The puzzle: every written piece, every key it can be moved to, the order it is dealt in, melting, and chains.
{
  const S = [0, 2, 3, 5, 7, 8, 10], m12 = x => (x % 12 + 12) % 12, audit = process.argv.includes('--audit'); let placed = 0, bends = 0;
  assert.equal(TB.PIECES.length, 120); assert.equal(new Set(TB.PIECES.map(p => p.name)).size, 120); const sigs = new Set();
  const sound = (d, tag) => { const now = TB.current(d); assert.ok(now.n.length, tag + ' is empty'); for (const n of [...now.n, ...now.b]) assert.ok(Number.isFinite(n.p) && n.p >= 24 && n.p <= 100 && n.v > 0 && n.v <= 1 && n.l > 0 && n.s >= 0 && n.s < d.steps, `${tag} ${JSON.stringify(n)}`); return now; };
  for (const p of TB.PIECES) {
    const now = TB.current({...p, tw: [], bed: p.bed}), key = p.fam + JSON.stringify(now.n); assert.ok(!sigs.has(key), p.name + ' is written twice'); sigs.add(key); assert.equal(now.n.length, p.n.length, p.name + ' loses notes');
    for (const n of p.n) assert.ok(n.s + n.l <= p.steps + .01, `${p.name} runs over the end at ${n.s}`);
    // A held note must not sit a semitone above, or a major seventh under, what is held in the backing.
    const rub = []; for (const x of now.n) for (const y of now.b) { const o = Math.min(x.s + x.l, y.s + y.l) - Math.max(x.s, y.s), g = m12(x.p - y.p); if (o >= 2.5 && (x.p > y.p ? g === 1 : m12(y.p - x.p) === 1)) rub.push(`${x.s}:${TB.label(x.p)}/${TB.label(y.p)}`); }
    if (audit) { const out = [...new Set(p.n.filter(n => !S.includes(m12(n.p - p.ton))).map(n => n.s + ':' + TB.label(n.p)))]; if (rub.length || out.length) console.log(p.fam, '|', p.name, '| rubs', rub.join(' ') || '-', '| outside the key', out.join(' ') || '-'); }
    else assert.equal(rub.length, 0, `${p.name} rubs: ${rub}`);
    for (const home of TB.IDEAS.filter(d => d.type === p.type)) { const d = TB.place(p, home, 120), x = sound(d, p.name + ' in ' + home.key); placed++; assert.equal(x.n.length, now.n.length); assert.ok(d.n.every((n, i) => n.p - p.n[i].p === d.n[0].p - p.n[0].p), 'moved as a whole'); if (d.type === 'bass') assert.ok(Math.max(...d.n.map(n => n.p)) <= 60, p.name + ' too high for a bass'); for (let m = 1; m < 8; m++) assert.ok(TB.current(d, [m & 1, m & 2, m & 4]).n.length); }
  }
  for (const d0 of TB.IDEAS) {
    const src = {d: d0, now: TB.current(d0)};
    for (const where of ['before', 'after', 'like']) {
      const used = {}, dealt = []; for (let i = 0; i < 40; i++) { const d = TB.suggest({home: d0, where, prev: where === 'after' ? src : null, next: where === 'before' ? src : null, used, seed: (i * .37) % 1, bpm: 120}); if (d.round) break; assert.equal(d.root, d0.id); assert.equal(d.ton, d0.ton); used[d.pid] = (used[d.pid] || 0) + 1; dealt.push(d.pid); }
      assert.equal(new Set(dealt).size, dealt.length); assert.ok(dealt.length >= 11, `${d0.id} ${where}: ${dealt.length}`); assert.ok(dealt[0].startsWith(d0.id + '-'), `${d0.id} ${where} starts with ${dealt[0]}`);
    }
    for (const p of [d0, ...TB.PIECES.filter(p => p.fam === d0.id && !p.guest).map(p => TB.place(p, d0, 120))]) for (let k = 0; k < 6; k++) { let d = p; for (let i = 0; i < 4; i++) { const was = TB.current(d); d = TB.melt(d, was, (k / 6 + i * .13) % 1); assert.notEqual(TB.signature(sound(d, p.name + ' melted')), TB.signature(was), p.name + ' melt does nothing: ' + d.melts); bends++; } }
    let ch = [src]; const used = {}; for (let i = 0; i < 7; i++) { const b = i % 3 === 2, d = TB.suggest({home: d0, where: b ? 'before' : 'after', prev: b ? null : ch.at(-1), next: b ? ch[0] : null, used, seed: i / 7, bpm: 120}); used[d.pid] = 1; const x = {d, now: TB.current(d)}; b ? ch.unshift(x) : ch.push(x); }
    const c = TB.chain(ch); assert.equal(c.d.steps, ch.reduce((a, x) => a + x.d.steps, 0)); assert.equal(c.now.n.length, ch.reduce((a, x) => a + x.now.n.length, 0)); assert.ok(TB.midiFile(c.d, c.now, 120, true).length > 200);
  }
  console.log(`PASS puzzle: 105 written pieces, ${placed} placements, ${bends} melts, 15 chains of eight.`);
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
    for (const id of ['offbeat', 'two', 'leap']) { const d0 = TB.IDEAS.find(d => d.id === id), src = {d: d0, now: TB.current(d0)}, parts = [d0, TB.suggest({home: d0, prev: src, where: 'after', seed: .5}), TB.melt(d0, src.now, .2)].map(d => ({d, now: TB.current(d), bpm: d0.bpm, sound: d0.sounds[0], drums: true, bed: true})), [L, R] = await TB.renderChain(parts); let e = 0, pk = 0, bad = 0; for (let i = 0; i < L.length; i++) { e += L[i] ** 2 + R[i] ** 2; pk = Math.max(pk, Math.abs(L[i]), Math.abs(R[i])); if (!Number.isFinite(L[i])) bad++; } out.push({id, mode: 'solo', loud: 0, rms: +(10 * Math.log10(e / L.length / 2)).toFixed(1), peak: +(pk / 1.6).toFixed(2), seam: 0, bad}); }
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
  const sg = () => get(() => TB.signature(TIDBITS.st.now)), s1 = await sg(); await page.click('#like'); assert.notEqual(await sg(), s1); await page.click('#melt'); assert.equal(await get(() => TIDBITS.st.d.melts.length), 1); await page.click('#undo'); await page.click('#undo'); assert.equal(await sg(), s1); assert.ok(await page.isHidden('#undo'));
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
