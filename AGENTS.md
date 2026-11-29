# AGENTS.md: building on symbiotic_hci

You (an AI agent or a human) have been handed a perspective project in its **workspace phase**. There is a working browser prototype, a literature pass and an empty perspective scaffold. Nothing here is finished.

## The idea in one paragraph

A novice pilot flies an FPV racing drone with a **symbiotic co-pilot**. On one calibration lap the co-pilot measures the pilot's reaction time (8-way stick probes) and rates them on a hand-written **skill tree**. While they fly, the co-pilot computes the stick inputs an expert would make (the *inverse model*) and blends them in **only along the axes where the pilot is already pushing the right way**. It never starts a manoeuvre itself, apart from holding altitude. Before each track feature it fires a **cue**: a directional pulse on the stick to move, a panned tone and gamepad rumble, timed one reaction time ahead. When the pilot responds correctly it fires a **confirm**. Help and cues fade as the pilot improves, following the motor-learning *guidance hypothesis*. Skills are anchored to track positions as **skill posts**, an idea borrowed from *The Last of Us Part II*'s Cinematic and Positional Action Packs. This turns "AI copilot" from an open-ended learning problem into a small library of inspectable beats.

## Repo map

| Path | What | Notes |
| --- | --- | --- |
| `workspace/sim/v0-symbiotic-racer.html` | The prototype | Single file. Core logic in `<script id="core">` (no DOM); UI below it |
| `workspace/experiments/harness.mjs` | Headless runner with synthetic pilots | Extracts and runs the core block. Never reimplement it |
| `workspace/notes/literature.md` | What we read and what each source changed | Keys match `paper/refs.bib` |
| `workspace/notes/skill-tree.md` | Tree, posts, scoring and fading rules | Constants are in `CFG` |
| `workspace/notes/robotics-goals.md` | Framing essay: ability, accessibility, achievability | The author's words |
| `paper/` | `refs.bib`, `tools/check_refs.py`, outline `.tex` | |
| `media/inspiration/` | Original notes PDF, TLOU2 posts screenshot | Third-party credit in its README |

## The model (names match the code)

1. **Vehicle** (`stepDrone`, `QUAD`). Angle-mode quad: stick → target tilt (≤45°) with first-order lag `kTilt`, yaw rate ≤180°/s, motor lag `kMotor`, thrust ≤2.2 g, linear drag. Hover throttle is `HOVER` = 1/2.2.
2. **Reference** (`buildRef`, `REFP`). Hermite spline through 12 gates along the gate normals, plus a quasi-steady-state speed profile under a tilt-limited acceleration budget (`margin`·g·tan 45°) shared by drag, cornering and speed changes.
3. **Expert** (`expert`). PD tracking of the reference with acceleration feedforward → thrust vector → tilt and throttle sticks; yaw follows the path tangent.
4. **Skill posts** (`POSTS`, `buildBeats`). Each beat = (skill, gate, axis, sign, onset *s*). The onset is placed where the reference demand on the axis first exceeds 30 % of its peak inside a hand-given window.
5. **Session** (`Session`). Probes → rating lap → training. Beats open `lead()` seconds early, and a response is scored on direction and timing. Posts are scored at their gate. Ratings are an exponential moving average (β = 0.35).
6. **Assistance**. Per axis: `u = u_h + α·g·(u* − u_h)`, with g = 1 if the pilot agrees, 0.15 if they oppose, and hands-off = 0 (1 for throttle). α comes from `assistLevel(skill)` = 0.8 · (1 − rating) · exp(−clean reps / 6).
7. **Cue fading** (`shouldCue`). Cue while rating < 0.75, or streak < 3, or predicted deviation > 2.5 m.

## House rules

- **Sims stay single-file HTML** with no dependencies and no build step.
- **The harness runs the sim's own code.** Change the sim, then re-run the harness.
- **Keep the core DOM-free.** Anything inside `<script id="core">` must run in Node.
- **References.** Every `\cite` resolves in `paper/refs.bib`, and every entry has a DOI or URL. Run `python3 paper/tools/check_refs.py`.
- **Honesty.** These are synthetic pilots and toy physics. Say what a number does and doesn't show.
- **Placeholders** for human-only information are marked `TODO(author)`. Never invent names, affiliations or results.
- **Credit.** Keep the AI-contribution statement accurate.

## Open questions

See `workspace/README.md` → *Open questions*: the retention experiment, Level 2 discovery, per-skill lead time, haptic hardware, and defining the symbiotic optimum.

## Suggested first tasks

- Add an **acro mode** toggle and an "Acro" node at the top of the tree, then build real split-S and power-loop posts.
- Make the harness pilots **respond to cues** (a reaction-time-delayed step on the cued axis), so cue timing can be swept.
- Write `run_sweeps.mjs`: lap time and gates vs `assistMax`, `fadeN`, and lead-time offset, over several seeds.
- Add **lap logging** (JSON download) so real pilots' laps can feed Level 2 discovery.
