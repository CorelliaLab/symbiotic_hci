# Workspace: symbiotic drone prototype

This folder held the prototype while it was being built. The simulator has since moved to [`sims/`](../sims/) and the harness to [`experiments/`](../experiments/), and the perspective is in [`paper/`](../paper/). What stays here are the working notes in [`notes/`](notes/). The text below is the workspace-phase write-up, kept for its design reasoning; its numbers are from an earlier version of the sim, and the paper has the current ones.

**The idea:** Could your grandma pick up a flight stick and race FPV on day one? We pair a novice pilot with a co-pilot that:

- rates their skills on one lap,
- helps *only in the direction they are already pushing*,
- cues the next move a reaction time ahead with a directional pulse,
- confirms it when they get it right,
- fades all of that out as they improve.

## Run it

Play it live at https://corellialab.github.io/symbiotic_hci/sims/v0-symbiotic-racer.html, or download [`sims/v0-symbiotic-racer.html`](../sims/v0-symbiotic-racer.html) and open it in Chrome or Firefox. It is a single file with no build step and no dependencies. Keyboard works. A gamepad is better, and Chrome will rumble it.

0. **Watch demo** (optional). A simulated beginner goes through the steps below while you watch the cues, confirms and skill tree. Press any key or move a stick to take over.
1. **Calibrate.** Six reaction-time probes: a cyan arrow pulses on one stick, with a tone in that ear (and rumble), and you push that way. Then one **rating lap** with no cues and no help, apart from a floor that stops you hitting the ground.
2. **Train.** Laps with adaptive help and cue/confirm pairs. Watch the skill tree light up as you reach each skill post.
3. **Drill.** Click any skill node to loop just that segment of track until you fly it cleanly.

`Assist: Full` shows what the co-pilot would do by itself, as a demo. `Off` gives you no help at all.

Headless check, which runs the sim's own core code with synthetic pilots:

```bash
node experiments/harness.mjs
```

## How the five pieces you listed map to the prototype

| Your item | What v0 does | Where |
|---|---|---|
| 1. Build a skill tree | Hand-written (Level 1) tree with 13 nodes. Four fundamentals are rated over the whole lap. Seven feature skills are rated at **skill posts**: track-anchored beats in the CAP/PAP style, whose positions are found automatically from the reference trajectory. One node (racing line) is rated from lap time and gates made. | `SKILLS`, `POSTS`, `buildBeats()`; [notes/skill-tree.md](notes/skill-tree.md) |
| 2. Rate the pilot against the optimal circuit | A reference line plus a quasi-steady-state speed profile through the 12 gates. Fundamentals are scored per frame against it (altitude, heading, sideways error, speed). Each beat is scored on direction and timing, and each gate on how close to centre you passed. | `buildRef()`, `Session.accumulate/tickBeats/gateEvent` |
| 3. Inverse commands and cue timing | The **expert** inverts the reference into the stick inputs needed *from where you actually are*. Cue lead = reaction time + ½·SD + 100 ms, measured with 8-way probes and updated from in-flight responses. | `expert()`, `Session.lead()`, `tickProbe()` |
| 4. Cue and reinforcement pair, plus a curriculum | Cue: directional pulse on the stick overlay, a tone panned to that stick's ear, and gamepad rumble. Confirm: a two-note chime, a green tick and the node flashing. Sequences are split into one beat per chunk. **Drill** mode is the segment curriculum. Cues fade by streak and come back when the predicted error is large. | `cueOut/confirmOut`, `shouldCue()`, Drill mode |
| 5. Sim, HUD, three panes | Canvas-2D low-poly renderer (no WebGL, no libraries), fixed 120 Hz physics, and an *Eco* mode for 30 fps. FPV top-left, live skill tree with tooltips top-right, chase or overview camera along the bottom. | UI script |

The design reasoning, with references, is in [notes/literature.md](notes/literature.md).

## First numbers (synthetic pilots, not people)

`harness.mjs`, seed 7, three laps each. "Novice" = 0.6 s delay, 0.6 gain, heavy noise, and a slight throttle sag. Reference lap 30.8 s.

| Pilot | Assist | Lap times | Gates made |
|---|---|---|---|
| Expert controller | off | 30.7 / 30.7 / 30.7 s | 12 / 12 / 12 |
| Intermediate | off | 42.4 / 43.0 / 43.9 s | 9 / 11 / 11 |
| Intermediate | adaptive | 42.4 / 34.5 / 33.7 s | 9 / 12 / 9 |
| Novice | off | 96.0 / 91.2 / 100.6 s | 4 / 4 / 3 |
| Novice | adaptive | 97.8 / 48.0 / 52.4 s | 3 / 8 / 9 |

The first lap is always the unaided rating lap, which is why both rows of each pair start the same. This shows the plumbing works: ratings separate the three pilots, and intent-gated help roughly halves the novice's lap time without the co-pilot starting any manoeuvre itself. It says **nothing** about learning. (The pilots in this table don't learn or respond to cues; later sweeps add a scripted learning, cue-following pilot, but that is still not a person.) That needs people. See the open questions below.

## Honest limits of v0

- **Angle mode, not acro.** Real racers fly *acro* (rate) mode. We use self-levelling angle mode because it is what a novice can hold on day one. True split-S and power loops need acro, so the "Split-S" node is a descending-turn analog. An acro toggle, as a late node in the tree, is a natural v1.
- **The physics is a point mass** with first-order attitude and motor lag, linear drag and a 2.2 g thrust ceiling. There's no prop wash, no wind, and no battery sag. The PDF's notes on wind and shear belong in a later tree level.
- **The reference is not time-optimal.** It is a spline plus a speed profile. Good enough to coach against, but 5–15 % slower than a true minimum-time line would be.
- **Keyboard is binary.** Reaction times measured on keys include the ramp of the key smoothing. A gamepad gives cleaner numbers.
- **Synthetic pilots only.** No human data yet.

## Open questions

1. **Does the cue-confirm pair actually train?** The key experiment is a retention test: a few naive people train with cues and help, then fly with both off, compared against people who practise without them. Per the guidance hypothesis, the faded group should retain more.
2. **Level 2 discovery.** Log many laps from many pilots, segment them with something temporal (a sticky HMM or BP-AR-HMM, as in Niekum et al.) rather than plain k-means, and see whether the discovered segments match the hand-written posts.
3. **Lead time per skill, not per pilot.** A sequence beat (brake → roll) may need more lead than a single one. Hick's law suggests lead should also grow with the number of cues in flight.
4. **Haptic hardware.** A real gimbal with a small motor, such as the haptic knob and servo links in your notes, could push *in a direction*. A rumble motor can't. `hardware/` is the place for that design.
5. **Level 3, the symbiotic optimum.** When should the co-pilot *stop* fading because the combined pilot-plus-co-pilot is faster than either alone? This is the "whole greater than the sum" claim, and it needs a measurable definition.

## Layout

```
sims/v0-symbiotic-racer.html      # the simulator (moved from workspace/sim/)
experiments/harness.mjs           # headless harness (moved from workspace/experiments/)
workspace/
└── notes/
    ├── literature.md             # what we read and what it changed
    ├── skill-tree.md             # the Level 1 tree, posts and scoring
    └── robotics-goals.md         # framing essay: ability, accessibility, achievability
```
