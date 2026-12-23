// End-to-end smoke test of the browser build with real key presses. Usage: node tests/web/smoke.js <dev build folder>
// Needs playwright (npm i playwright) and a dev build (tools/web/build.sh <folder> dev), which has the FastForward hook.
const { chromium } = require('playwright');
const http = require('http'), fs = require('fs'), path = require('path'), assert = require('assert');
const dir = path.resolve(process.argv[2]);
const types = { '.js': 'text/javascript', '.wasm': 'application/wasm', '.json': 'application/json', '.html': 'text/html', '.css': 'text/css', '.png': 'image/png', '.mp3': 'audio/mpeg', '.woff2': 'font/woff2' };

(async () => {
  const server = http.createServer((q, r) => { const f = path.join(dir, decodeURIComponent(q.url.split('?')[0]).replace(/\/$/, '/index.html')); if (!f.startsWith(dir) || !fs.existsSync(f)) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'content-type': types[path.extname(f)] || 'application/octet-stream' }); r.end(fs.readFileSync(f)); }).listen(0);
  const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const page = await browser.newPage({ viewport: { width: 960, height: 540 }, locale: 'de-DE' }), errors = [];
  page.on('pageerror', e => errors.push(e.message)); page.on('console', m => { if (m.type() === 'error') errors.push(m.text()); }); page.on('response', r => { if (r.status() >= 400) errors.push(`${r.status()} ${r.url()}`); });
  const state = () => page.evaluate(() => game.state), until = (s, t = 15000) => page.waitForFunction(x => window.game?.state === x, s, { timeout: t });
  const step = async (name, f) => { await f(); console.log('ok  ', name); };
  try {
    await page.goto(`http://localhost:${server.address().port}/`);
    await step('boots to the title in the system language', async () => { await until('title', 60000); assert.match(await page.textContent('#screen'), /Expedition starten/); });
    await step('keyboard starts an expedition', async () => { await page.keyboard.press('Enter'); await until('expedition'); await page.keyboard.press('Enter'); await until('run'); });
    await step('leader walks with the D key', async () => { await page.keyboard.down('d'); await page.waitForFunction(() => game.snap.x > 2, null, { timeout: 20000 }); await page.keyboard.up('d'); });
    await step('Escape pauses, freezes the clock and resumes', async () => { await page.keyboard.press('Escape'); await until('pause'); const t = await page.evaluate(() => game.snap.time); await page.waitForTimeout(600); assert.strictEqual(await page.evaluate(() => game.snap.time), t); await page.keyboard.press('Escape'); await until('run'); });
    await step('level-up offers three cards and a key picks one', async () => { await page.evaluate(() => { for (let i = 0; i < 30000 && game.snap.phase === 0; i++) game.snap = game.api.step(1 / 60, Math.cos(i / 80), Math.sin(i / 80)); game.checkPhase(); }); assert.strictEqual(await state(), 'levelup'); assert.strictEqual(await page.locator('.card').count(), 3); await page.keyboard.press('Enter'); await page.waitForFunction(() => game.state !== 'levelup' || game.snap.phase === 1); });
    for (const w of [0, 1, 2, 3]) await step(`world ${w + 1} renders a busy fight`, async () => { await page.evaluate(i => { game.start(i, i, false); game.state = 'run'; game.ui.show(''); game.api.FastForward(60); }, w); await page.waitForTimeout(900); assert.ok(await page.evaluate(() => game.gfx.renderer.info.render.triangles) > 500); });
    await step('ending a run awards points and survives a reload', async () => { await page.evaluate(() => { game.state = 'run'; game.act('abandon'); }); await until('results'); const runs = await page.evaluate(() => game.save().totalRuns); assert.ok(runs >= 1); await page.reload(); await until('title', 60000); assert.strictEqual(await page.evaluate(() => game.save().totalRuns), runs); });
    await step('every menu opens', async () => { for (const s of ['research', 'bestiary', 'options', 'credits', 'expedition']) { await page.evaluate(x => game.go(x), s); assert.ok((await page.textContent('#screen h2')).length > 2, s); } });
    assert.deepStrictEqual([...new Set(errors)], []);
    console.log('PASS');
  } catch (e) { console.error('FAIL', e.message, [...new Set(errors)].slice(0, 5)); process.exitCode = 1; await page.screenshot({ path: 'smoke-failure.png' }).catch(() => { }); }
  await browser.close(); server.close();
})();
