// Headless harness: loads the sim's own <script id="core"> block (no second implementation)
// and flies the sim's own synthetic pilot (SYM.makePilot) through it.
//   node experiments/harness.mjs        -> quick sanity table
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';

const here = dirname(fileURLToPath(import.meta.url));
export const SIM = join(here, '../sims/v0-symbiotic-racer.html');

export function loadCore(file = SIM) {
  const html = readFileSync(file, 'utf8');
  const m = html.match(/<script id="core">([\s\S]*?)<\/script>/);
  if (!m) throw new Error('core script block not found');
  const g = {};
  new Function('window', 'globalThis', m[1])(undefined, g);
  return g.SYM;
}

// Pilot presets: delayed, scaled, noisy copies of the expert (see makePilot in the sim).
export const PILOTS = {
  expert: { delay: 0, gain: 1, noise: 0, thrBias: 0 },
  skilled: { delay: 0.15, gain: 0.92, noise: 0.08, thrBias: 0 },
  intermediate: { delay: 0.3, gain: 0.85, noise: 0.15, thrBias: 0 },
  beginner: { delay: 0.4, gain: 0.7, noise: 0.28, thrBias: -0.02 },
  novice: { delay: 0.6, gain: 0.6, noise: 0.35, thrBias: -0.04 },
};

// Run a session. `cfg` overrides SYM.CFG for this run (restored afterwards).
// Returns the session, the laps and an event log.
export function runSession(SYM, { pilot = {}, mode = 'probe', assist = 'adaptive', cues = true, laps = 1, maxT = 900, seed = 7, cfg = {}, onTick = null } = {}) {
  const saved = { ...SYM.CFG };
  Object.assign(SYM.CFG, cfg);
  try {
    SYM.setSeed(seed);
    const S = new SYM.Session({ mode });
    S.assist = assist; S.cuesOn = cues;
    const P = SYM.makePilot(S, { seed, ...pilot });
    const dt = 1 / 120, log = [];
    S.uStar = SYM.expert(S.d, S.ref, S.near);
    while (S.laps.length < laps && S.t < maxT) {
      const u = P.input(dt);
      S.tick(dt, u);
      for (const e of S.ev) { P.onEvent(e); if (e.type !== 'skill') log.push(e); }
      S.ev.length = 0;
      if (onTick) onTick(S, u);
    }
    return { S, laps: S.laps, log, pilot: P };
  } finally {
    Object.assign(SYM.CFG, saved);
  }
}

export const mean = (a) => (a.length ? a.reduce((s, x) => s + x, 0) / a.length : NaN);
export const std = (a) => { const m = mean(a); return Math.sqrt(mean(a.map((x) => (x - m) ** 2))); };

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const SYM = loadCore();
  const ref = SYM.buildRef(SYM.GATES), beats = SYM.buildBeats(ref);
  console.log(`track ${ref.L.toFixed(0)} m, reference lap ${ref.lapTime.toFixed(2)} s, ${beats.length} beats`);
  for (const [name, p] of Object.entries(PILOTS)) for (const assist of ['off', 'adaptive']) {
    const { laps } = runSession(SYM, { pilot: { ...p, respondsToCues: false }, mode: 'calib', assist, laps: 3 });
    console.log(`${name.padEnd(12)} ${assist.padEnd(8)} ${laps.map((l) => `${l.time.toFixed(1)}s ${l.made}/12`).join(' | ')}`);
  }
}
