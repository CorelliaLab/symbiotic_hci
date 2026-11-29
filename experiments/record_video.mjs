// Record the Watch-demo session from the real sim, frame by frame, for the project video.
//   node experiments/record_video.mjs      -> experiments/frames/*.jpg + experiments/frames/manifest.json
//   python3 experiments/make_video.py      -> media/symbiotic-racer.mp4, media/gifs/*.gif
// The page runs in record mode (?record): no real-time loop; we step sim time and render each frame.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('playwright'); // ESM ignores NODE_PATH; require finds a global install

const here = path.dirname(fileURLToPath(import.meta.url));
const SIM = path.join(here, '../sims/v0-symbiotic-racer.html');
const OUT = path.join(here, 'frames');
fs.rmSync(OUT, { recursive: true, force: true });
fs.mkdirSync(OUT, { recursive: true });
const FPS = 30;

const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 1280, height: 720 }, deviceScaleFactor: 1 });
const errors = [];
page.on('pageerror', (e) => errors.push(String(e)));
await page.goto(pathToFileURL(SIM).href + '?record');
await page.waitForFunction(() => !!window.__rec);
await page.evaluate(() => { __rec.startDemo(); __rec.closeOverlays(); });

const manifest = [];
let n = 0;
const state = () => page.evaluate(() => {
  const S = __rec.S;
  return { mode: S.mode, laps: S.laps.length, prog: S.prog - (S.lapStartProg || 0), lapActive: S.lapActive, t: S.t };
});
async function shot(seg, speed, extra = {}) {
  const file = String(n++).padStart(5, '0') + '.jpg';
  await page.screenshot({ path: path.join(OUT, file), type: 'jpeg', quality: 90 });
  manifest.push({ file, seg, speed, ...(await state()), ...extra });
}
// Advance `speed` sim-seconds per video second; effects (cue arrows, flashes) run on sim time.
async function frame(seg, speed) {
  await page.evaluate((dt) => { __rec.step(dt); __rec.render(dt * 1000); }, speed / FPS);
  await shot(seg, speed);
}
async function until(seg, speedFn, done, maxFrames = 4000) {
  for (let i = 0; i < maxFrames; i++) {
    const s = await state();
    if (done(s)) return;
    await frame(seg, speedFn(s));
  }
  throw new Error('segment ' + seg + ' did not finish');
}

// Phase 1: reaction probes, real time.
await until('probe', () => 1, (s) => s.mode !== 'probe');
// Phase 2: the unaided rating lap, 3x.
await until('calib', () => 3, (s) => s.laps >= 1);
// The calibration summary card, held still for 3.5 s.
await page.evaluate(() => __rec.render(0));
for (let i = 0; i < FPS * 3.5; i++) await shot('summary', 0);
await page.evaluate(() => __rec.closeOverlays());
// Phase 3: first training lap. Real time through the braking turn and slalom (where most cues fire), 3x elsewhere.
const slow = (s) => (s.prog > 112 && s.prog < 222 ? 1 : 3);
await until('train', slow, (s) => s.laps >= 2);
// Phase 4: fading, laps 3 to 10 at 10x.
await until('fade', () => 10, (s) => s.laps >= 10, 6000);
// A last second at the end of lap 10.
for (let i = 0; i < FPS; i++) await frame('fade', 2);

const laps = await page.evaluate(() => __rec.S.laps.map((l) => ({ n: l.n, mode: l.mode, time: l.time, made: l.made, cues: l.cues, auth: l.auth, alpha: l.alpha })));
fs.writeFileSync(path.join(OUT, 'manifest.json'), JSON.stringify({ fps: FPS, frames: manifest, laps }));
await browser.close();
console.log(`${n} frames`, errors.length ? 'page errors: ' + errors.join(' | ') : 'no page errors');
console.table(laps);
