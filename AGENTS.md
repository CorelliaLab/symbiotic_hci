# AGENTS.md: building on symbiotic_hci

You (an AI agent or a human) have been handed a perspective project. There is a working browser simulator, a headless harness that runs its own code, sweeps and figures, a paper that writes out the maths of every component, a video and a project page. Every result comes from scripted synthetic pilots; nothing has been tested with people.

## The idea in one paragraph

A novice pilot flies an FPV racing drone with a **symbiotic co-pilot**. On one calibration lap the co-pilot measures the pilot's reaction time (8-way stick probes) and rates them on a hand-written **skill tree**. While they fly, the co-pilot computes the stick inputs an expert would make (the *inverse model*) and blends them in **only along the axes where the pilot is already pushing the right way**. It never starts a manoeuvre itself, apart from holding altitude. Before each track feature it fires a **cue**: a directional pulse on the stick to move, a panned tone and gamepad rumble, timed one reaction time ahead. When the pilot responds correctly it fires a **confirm**. Help and cues fade as the pilot improves, following the motor-learning *guidance hypothesis*. The co-pilot is called **CrossFade** (like a DJ crossfade, control slides from the AI to the pilot), and its training loop is **FADE**, Feedback-Assisted Development of Expertise: the inverse of RLHF, because the AI trains the person. Use those names. The earlier names HLAIF and RLAF are retired; don't use RLAIF either (it means AI feedback training another AI). Skills are anchored to track positions as **skill posts**, an idea borrowed from *The Last of Us Part II*'s Cinematic and Positional Action Packs. This turns "AI copilot" from an open-ended learning problem into a small library of inspectable beats.

## Repo map

| Path | What | Notes |
| --- | --- | --- |
| `sims/v0-symbiotic-racer.html` | The simulator | Single file. Core logic in `<script id="core">` (no DOM); UI below it. `?record` turns on frame-by-frame record mode (`window.__rec`) |
| `experiments/harness.mjs` | Loads the core block in Node; `runSession()`, pilot presets | Never reimplement the sim here |
| `experiments/run_sweeps.mjs` | track, rating, assist, lead, training sweeps (3 seeds) | → `experiments/results/*.json` |
| `experiments/plot.py` | Paper figures | → `paper/figures/*.png` |
| `experiments/record_video.mjs`, `make_video.py` | Records the Watch demo from the real sim, renders the video | → `media/symbiotic-racer.mp4`, `media/gifs/`, teaser |
| `workspace/notes/literature.md` | What we read and what each source changed | Keys match `paper/refs.bib` |
| `workspace/notes/skill-tree.md` | Tree, posts, scoring and fading rules | Constants are in `CFG` |
| `workspace/notes/robotics-goals.md` | Framing essay: ability, accessibility, achievability | The author's words |
| `paper/` | `symbiotic-drone.tex` (+ built `symbiotic-drone-perspective.pdf`), `refs.bib`, `tools/check_refs.py` | Section per component, each with its equations |
| `site/index.html` | Project page | Deployed with the sims, PDF, figures and media by `.github/workflows/pages.yml` |
| `media/inspiration/` | Original notes PDF, TLOU2 posts screenshot | Third-party credit in its README |

## The model (names match the code)

1. **Vehicle** (`stepDrone`, `QUAD`). Angle-mode quad: stick → target tilt (≤45°) with first-order lag `kTilt`, yaw rate ≤180°/s, motor lag `kMotor`, thrust ≤2.2 g, linear drag. Hover throttle is `HOVER` = 1/2.2.
2. **Reference** (`buildRef`, `REFP`). Hermite spline through 12 gates along the gate normals, plus a quasi-steady-state speed profile under a tilt-limited acceleration budget (`margin`·g·tan 45°) shared by drag, cornering and speed changes.
3. **Expert** (`expert`). PD tracking of the reference with acceleration feedforward → thrust vector → tilt and throttle sticks; yaw follows the path tangent.
4. **Skill posts** (`POSTS`, `buildBeats`). Each beat = (skill, gate, axis, sign, onset *s*). The onset is placed where the reference demand on the axis first exceeds 30 % of its peak inside a hand-given window.
5. **Session** (`Session`). Probes → rating lap → training (and drills). Beats open `lead()` seconds early, and a response is scored on direction and timing. Posts are scored at their gate. Ratings are an exponential moving average (β = 0.35).
6. **Assistance**. Per axis: `u = u_h + α·g·(u* − u_h)`, with g = 1 if the pilot agrees, 0.15 if they oppose, and hands-off = 0 (1 for throttle). α comes from `assistLevel(skill)` = 0.8 · (1 − rating) · exp(−clean reps / 6).
7. **Cue fading** (`shouldCue`). Cue while rating < 0.75, or streak < 3, or predicted deviation > 2.5 m.
8. **Synthetic pilot** (`makePilot`). A delayed, scaled, noisy copy of the expert. It follows the expert on a cued axis after a cue reaction time, and with `learn` > 0 it improves by a fixed rule after each training lap. Scripted, not a model of human learning: it improves at the same rate whatever the co-pilot does.

## House rules

- **Sims stay single-file HTML** with no dependencies and no build step.
- **The harness runs the sim's own code.** Change the sim, then re-run the harness.
- **Keep the core DOM-free.** Anything inside `<script id="core">` must run in Node.
- **References.** Every `\cite` resolves in `paper/refs.bib`, and every entry has a DOI or URL. Run `python3 paper/tools/check_refs.py`.
- **Honesty.** These are synthetic pilots and toy physics. Say what a number does and doesn't show.
- **Placeholders** for human-only information are marked `TODO(author)`. Never invent names, affiliations or results.
- **Credit.** Keep the AI-contribution statement accurate.

## Open questions

See the paper's *Where it breaks* and *Open questions* sections: the human retention study, the symbiotic optimum, per-skill lead time, cue shape, when help should return, Level 2 skill discovery, and haptic hardware.

## Suggested first tasks

- **Fix the reaction-time update bias.** In-lap RT is updated from cue-to-success latency, which includes waiting when a cue comes early (see `fig_lead`). Update from the first movement after the cue instead, then re-run `lead`.
- **Unaided check laps.** Ratings measured under help overstate skill (the no-fade condition ends with the highest rating). Insert an occasional uncued, unassisted lap and rate from that.
- Add an **acro mode** toggle and an "Acro" node at the top of the tree, then build real split-S and power-loop posts.
- Add **lap logging** (JSON download) so real pilots' laps can feed Level 2 discovery.
- Sweep `assistMax`, `fadeN`, mastery and streak thresholds in `run_sweeps.mjs`.
