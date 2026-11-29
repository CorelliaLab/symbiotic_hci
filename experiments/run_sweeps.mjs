// Parameter sweeps for the paper. Every number comes from the sim's own core (see harness.mjs).
//   node experiments/run_sweeps.mjs [track|rating|assist|lead|training|all]   -> experiments/results/*.json
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { loadCore, runSession, PILOTS, mean } from './harness.mjs';

const here = path.dirname(fileURLToPath(import.meta.url));
const OUT = path.join(here, 'results');
fs.mkdirSync(OUT, { recursive: true });
const SYM = loadCore();
const SEEDS = [7, 11, 23];
const r3 = (x) => Math.round(x * 1000) / 1000;
const save = (name, obj) => { fs.writeFileSync(path.join(OUT, name + '.json'), JSON.stringify(obj)); console.log('wrote', name + '.json'); };
const which = process.argv[2] || 'all';
const run = (k) => which === 'all' || which === k;

// ---- track: the reference line, speed profile, axis-demand signals and beat placement ----
if (run('track')) {
  const ref = SYM.buildRef(SYM.GATES), beats = SYM.buildBeats(ref), step = 4, idx = [];
  for (let i = 0; i < ref.N; i += step) idx.push(i);
  save('track', {
    L: ref.L, lapTime: ref.lapTime, N: ref.N,
    s: idx.map((i) => r3(ref.s[i])), x: idx.map((i) => r3(ref.P[i][0])), y: idx.map((i) => r3(ref.P[i][1])), z: idx.map((i) => r3(ref.P[i][2])),
    v: idx.map((i) => r3(ref.v[i])), kappa: idx.map((i) => r3(SYM.V.len(ref.K[i]))),
    sig: Object.fromEntries(Object.entries(ref.sig).map(([k, a]) => [k, idx.map((i) => r3(a[i]))])),
    gates: SYM.GATES.map((g, i) => ({ ...g, s: r3(ref.gateS[i]) })),
    beats: beats.map((b) => ({ ...b, s: r3(b.s), sPeak: r3(b.sPeak), peak: r3(b.peak) })),
    skills: SYM.SKILLS.map(({ id, name, tier, parents, x, y }) => ({ id, name, tier, parents, x, y })),
  });
}

// ---- rating: does one unaided lap separate pilots of different skill? ----
if (run('rating')) {
  const rows = [];
  for (const [name, p] of Object.entries(PILOTS)) for (const seed of SEEDS) {
    const { laps, S } = runSession(SYM, { pilot: { ...p, respondsToCues: false }, mode: 'probe', laps: 1, seed });
    const l = laps[0];
    rows.push({ pilot: name, seed, time: l.time, made: l.made, rt: S.pilot.rt, ratings: l.ratings });
  }
  save('rating', { pilots: Object.keys(PILOTS), skills: SYM.SKILLS.map((s) => s.id), rows });
}

// ---- assist: lap time / gates / authority share under off, adaptive (intent-gated) and full assist ----
if (run('assist')) {
  const rows = [];
  for (const [name, p] of Object.entries(PILOTS)) for (const assist of ['off', 'adaptive', 'full']) for (const seed of SEEDS) {
    const { laps } = runSession(SYM, { pilot: { ...p, respondsToCues: false }, mode: 'calib', assist, laps: 4, seed });
    const tr = laps.slice(1);
    rows.push({ pilot: name, assist, seed, time: mean(tr.map((l) => l.time)), made: mean(tr.map((l) => l.made)), auth: mean(tr.map((l) => l.auth)), alpha: mean(tr.map((l) => l.alpha)) });
  }
  // hands-off check: pilot holds sticks at neutral (hover throttle) for 20 s in training mode
  const handsOff = {};
  for (const assist of ['off', 'adaptive', 'full']) {
    SYM.setSeed(7);
    const S = new SYM.Session({ mode: 'train' }); S.assist = assist;
    const p0 = [...S.d.p], u = { thr: SYM.HOVER, yaw: 0, pitch: 0, roll: 0 };
    let minY = 99;
    for (let k = 0; k < 120 * 20; k++) { S.tick(1 / 120, u); minY = Math.min(minY, S.d.p[1]); }
    handsOff[assist] = { horiz: r3(Math.hypot(S.d.p[0] - p0[0], S.d.p[2] - p0[2])), alt: r3(S.d.p[1]), minAlt: r3(minY), gatesAhead: S.nextGate };
  }
  save('assist', { pilots: Object.keys(PILOTS), rows, handsOff });
}

// ---- lead: cue lead time vs response timing, for a cue-responsive beginner ----
if (run('lead')) {
  const rows = [];
  const offsets = [-0.5, -0.3, -0.1, 0, 0.1, 0.3, 0.5, 0.7, 0.9];
  for (const off of offsets) for (const seed of SEEDS) {
    let leadSeen = 0;
    const { laps, log, S } = runSession(SYM, {
      pilot: { ...PILOTS.beginner, cueRT: 0.35 }, mode: 'probe', assist: 'off', laps: 4, seed,
      cfg: { leadOffset: off, mastery: 2, streakFade: 1e9 }, onTick: (S) => { leadSeen = S.lead(); },
    });
    const tr = laps.slice(1);
    const hits = log.filter((e) => e.type === 'confirm' && !e.probe);
    rows.push({ off, seed, lead: leadSeen, rt: S.pilot.rt, rtProbe: S.pilot.probeRT.length ? mean(S.pilot.probeRT) : null, hitRate: mean(tr.map((l) => l.hits / Math.max(1, l.hits + l.misses))),
      late: mean(hits.map((e) => e.late)), absLate: mean(hits.map((e) => Math.abs(e.late))), made: mean(tr.map((l) => l.made)), time: mean(tr.map((l) => l.time)) });
  }
  save('lead', { offsets, rows });
}

// ---- training: a learning beginner over 10 laps, with HLAIF vs no help vs help that never fades ----
if (run('training')) {
  const conds = {
    hlaif: { assist: 'adaptive', cues: true, cfg: {} },
    none: { assist: 'off', cues: false, cfg: {} },
    nofade: { assist: 'adaptive', cues: true, cfg: { fadeN: 1e9, mastery: 2, streakFade: 1e9 } },
  };
  const rows = [];
  for (const [cond, c] of Object.entries(conds)) for (const seed of SEEDS) {
    const { laps } = runSession(SYM, { pilot: { ...PILOTS.beginner, learn: 1 }, mode: 'probe', laps: 10, seed, assist: c.assist, cues: c.cues, cfg: c.cfg });
    laps.forEach((l, i) => rows.push({ cond, seed, lap: i + 1, time: l.time, made: l.made, alpha: l.alpha, auth: l.auth, cues: l.cues, hits: l.hits, misses: l.misses,
      line: l.ratings.line, basics: l.ratings.basics, meanRating: mean(Object.values(l.ratings).filter((x) => x != null)),
      helpMax: Math.max(...Object.values(l.help)), ratings: l.ratings }));
  }
  save('training', { conds: Object.keys(conds), rows });
}
