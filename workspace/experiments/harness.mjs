// Headless harness: loads the sim's own <script id="core"> block (no second implementation) and
// flies synthetic pilots through it. Usage: node workspace/experiments/harness.mjs [seed]
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';

const here = dirname(fileURLToPath(import.meta.url));
export function loadCore(file = join(here, '../sim/v0-symbiotic-racer.html')) {
  const html = readFileSync(file, 'utf8');
  const m = html.match(/<script id="core">([\s\S]*?)<\/script>/);
  if (!m) throw new Error('core script block not found');
  const g = {};
  new Function('window', 'globalThis', m[1])(undefined, g);
  return g.SYM;
}

// Synthetic pilot: the expert's input, delayed by a reaction time, scaled by a gain, plus noise
// and a throttle bias. A crude stand-in for a human; good enough to check the plumbing.
export function makePilot(SYM, { delay = 0, gain = 1, noise = 0, thrBias = 0, seed = 1 } = {}) {
  let s = seed >>> 0 || 1;
  const rnd = () => { s ^= s << 13; s ^= s >>> 17; s ^= s << 5; return ((s >>> 0) % 1e6) / 1e6 - 0.5; };
  const buf = [];
  let nz = { thr: 0, yaw: 0, pitch: 0, roll: 0 };
  return (S, dt) => {
    const ux = S.uStar || { thr: SYM.HOVER, yaw: 0, pitch: 0, roll: 0 };
    buf.push({ t: S.t, u: ux });
    while (buf.length > 1 && buf[1].t <= S.t - delay) buf.shift();
    const u0 = buf[0].u;
    for (const a in nz) nz[a] += (rnd() * 2 * noise - nz[a]) * Math.min(1, 3 * dt); // low-pass noise
    const u = {
      thr: SYM.V.clamp(SYM.HOVER + gain * (u0.thr - SYM.HOVER) + thrBias + nz.thr * 0.3, 0, 1),
      yaw: SYM.V.clamp(gain * u0.yaw + nz.yaw, -1, 1),
      pitch: SYM.V.clamp(gain * u0.pitch + nz.pitch, -1, 1),
      roll: SYM.V.clamp(gain * u0.roll + nz.roll, -1, 1),
    };
    return u;
  };
}

export function runLaps(SYM, pilotOpts, { mode = 'calib', assist = 'adaptive', laps = 1, maxT = 400, seed = 7 } = {}) {
  SYM.setSeed(seed);
  const S = new SYM.Session({ mode });
  S.assist = assist;
  const pilot = makePilot(SYM, { ...pilotOpts, seed });
  const dt = 1 / 120;
  let u = { thr: SYM.HOVER, yaw: 0, pitch: 0, roll: 0 };
  const log = { cues: 0, confirms: 0, misses: 0, crashes: 0, gates: { pass: 0, miss: 0 }, clips: 0 };
  S.uStar = SYM.expert(S.d, S.ref, S.near);
  while (S.laps.length < laps && S.t < maxT) {
    u = pilot(S, dt);
    S.tick(dt, u);
    for (const e of S.ev) {
      if (e.type === 'cue') log.cues++;
      if (e.type === 'confirm') log.confirms++;
      if (e.type === 'miss') log.misses++;
      if (e.type === 'crash') log.crashes++;
      if (e.type === 'clip') log.clips++;
      if (e.type === 'gate' && e.gate !== 0) log.gates[e.res]++;
    }
    S.ev.length = 0;
  }
  return { S, log };
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const SYM = loadCore();
  const ref = SYM.buildRef(SYM.GATES);
  const beats = SYM.buildBeats(ref);
  console.log(`track ${ref.L.toFixed(0)} m, reference lap ${ref.lapTime.toFixed(2)} s, v ${Math.min(...ref.v).toFixed(1)}..${Math.max(...ref.v).toFixed(1)} m/s`);
  console.log(`beats (${beats.length}):`, beats.map(b => `${b.skill}:${b.word}@${b.s.toFixed(0)}m`).join(', '));
  const pilots = {
    expert: { delay: 0, gain: 1, noise: 0 },
    intermediate: { delay: 0.3, gain: 0.85, noise: 0.15 },
    novice: { delay: 0.6, gain: 0.6, noise: 0.35, thrBias: -0.04 },
  };
  for (const [name, p] of Object.entries(pilots)) {
    for (const assist of ['off', 'adaptive']) {
      const { S, log } = runLaps(SYM, p, { mode: 'calib', assist, laps: 3 });
      const laps = S.laps.map(l => `${l.time.toFixed(1)}s ${l.made}/${l.total}`).join(' | ');
      const r = Object.entries(S.rating).map(([k, v]) => `${k}:${v == null ? '-' : Math.round(v * 100)}`).join(' ');
      console.log(`\n${name.padEnd(12)} assist=${assist.padEnd(8)} laps: ${laps}`);
      console.log(`   gates pass/miss ${log.gates.pass}/${log.gates.miss} clips ${log.clips} crashes ${log.crashes} cues ${log.cues} confirms ${log.confirms} misses ${log.misses}`);
      console.log(`   ratings ${r}`);
    }
  }
}
