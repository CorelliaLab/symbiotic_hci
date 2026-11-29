# Literature pass (first round)

A focused pass, not a survey. For each area: what the work says, and what it changed in the prototype. BibTeX keys refer to [`paper/refs.bib`](../../paper/refs.bib), which every entry below is in.

**How these were checked.** I knew most of these from training and confirmed the less familiar DOIs with a web search. This environment can't reach doi.org, so `check_refs.py --online` hasn't run yet. The `refs.yml` CI workflow runs it on the pull request. **The years on the four video entries are best guesses and need checking** (`aiandgames2022tlou2`, `bloomberg_drl_dubai`, `uzh_human_vs_autonomous`, `fastf1`).

---

## 1. What "optimal" means in drone racing

- **Time-optimal planning** (`foehn2021timeoptimal`). The UZH group computes truly time-optimal quadrotor trajectories through waypoints, using full rotor dynamics and complementarity constraints. The result flies faster than expert human pilots. It takes minutes to hours of offline optimisation.
- **Champion-level RL** (`kaufmann2023champion`). *Swift* beat world-champion human pilots in head-to-head races. Two details matter to us. First, the policy was trained in simulation with a learned residual model of the real drone. Second, *Swift* reads the track with a perception stack humans don't have. The human-versus-autonomous video (`uzh_human_vs_autonomous`) is from this line of work.
- **Optimal control vs RL** (`song2023reaching`). RL beats classical optimal control at the limit because it optimises the task objective directly and is more robust to model mismatch.
- **How human pilots actually fly** (`pfeiffer2021human`). Eye tracking of expert FPV pilots: their gaze goes to upcoming gates well before the drone gets there, and their control inputs follow their eye movements with a short lag. This is the closest thing to a model of *human* racing skill we found. (Summarised from the abstract; worth a full read before the paper.)

**What we used.** A *quasi-steady-state* reference instead of a true time-optimal one. We fit a Hermite spline through the gate centres along the gate normals, cap speed by curvature and by a tilt-limited acceleration budget, then run forward and backward passes for acceleration and braking. Race-car lap-time simulation has done this for decades. FastF1 (`fastf1`) is the easiest public source of real F1 telemetry if we want to compare speed-trace shapes. It is cheap (a few ms), deterministic, and *good enough to coach against*. The expert controller tracks it to within about 0.5 m and laps within 0.3 % of its time. A time-optimal line from `foehn2021timeoptimal` is the obvious upgrade.

**What we did not use.** F1 telemetry as *training data*. A car is a 2D, friction-limited vehicle and a quad is a 3D, thrust-limited one. The skill structure transfers (braking points, apex, exit speed). The numbers don't.

## 2. Assistance that keeps the human in charge

- **Haptic shared control** (`abbink2012haptic`). Human and automation both act on the same control interface, and the human feels the automation's intent as force. They can override it at any time. The point is that the human stays in the loop and keeps their skill, unlike a mode switch to autopilot.
- **Policy blending** (`dragan2013policy`). Shared control as arbitration: blend the user's input with the robot's prediction of the user's goal, more strongly when the robot is confident. Timid arbitration is safe but unhelpful, and aggressive arbitration is helpful but frustrating when the prediction is wrong.
- **Trust and reliance** (`lee2004trust`). Appropriate trust comes from automation whose purpose, process and performance are visible to the operator.
- **Ironies of automation** (`bainbridge1983ironies`). The more you automate, the less skilled the operator becomes, and the harder it is for them to take over when the automation fails.

**What we used.** *Intent-gated* assistance. For each stick axis, the co-pilot computes the expert's input. It applies a fraction α of the difference **only** when the pilot is already pushing that axis the right way. It barely nudges (0.15α) when the pilot pushes against it, and it never starts a manoeuvre when the pilot's hands are off. The one exception is altitude hold, which is the fundamental a novice can't do. This is our reading of your "bolster intentions, don't decide" principle. It sits between Abbink (human always feels and can override) and Dragan (arbitrate by confidence), using *the pilot's own direction* as the confidence signal. Bainbridge is the reason the help must fade (Section 3).

## 3. Guidance that fades: the guidance hypothesis

- **Guidance hypothesis** (`salmoni1984knowledge`). Feedback given on every trial helps performance *during* practice but hurts *learning*, measured as retention without feedback. Learners come to depend on it.
- **Reduced feedback frequency** (`winstein1990reduced`). Faded schedules (frequent early, then less often) give better retention than 100 % feedback.
- **Review of augmented feedback** (`sigrist2013augmented`). This review covers visual, auditory, haptic and multimodal feedback. Haptic *guidance* helps early and for complex tasks but must be reduced. *Bandwidth* feedback (only when error exceeds a band) is a robust way to fade. Concurrent feedback is the most addictive kind, and terminal feedback (after the movement) is the least.
- **Assist-as-needed** (`marchalcrespo2009review`). In robotic rehabilitation, the robot assists only as much as needed and backs off as the patient improves, to avoid "slacking".
- **Haptic guidance, age and skill level** (`marchalcrespo2010effect`). Haptic guidance during a steering task helped *older* and *initially less-skilled* learners more than younger, skilled ones. This is the closest result to "grandma on day one", and the best support we found for the whole premise.

**What we used.** Three fading mechanisms, all in `Session`:

1. **Help fades with clean reps.** `assist(k) = 0.8 · (1 − rating_k) · exp(−clean_reps_k / 6)`. A miss takes away one clean rep.
2. **Cues fade with streaks** (reduced frequency). Each beat stops cueing after 3 clean hits in a row and starts again after a miss.
3. **Bandwidth override.** Even a faded cue fires if the predicted position, holding current velocity over the cue lead time, would be more than 2.5 m off the line.

The confirm is a short, *terminal* knowledge-of-results signal, given right after the pilot's response rather than continuously during it.

## 4. Breaking a skill into teachable parts

- **Part-task training** (`wightman1985parttask`). For tracking and manual control, *segmentation* (practise the end segment of a manoeuvre, then chain backwards) and *simplification* transfer well. *Fractionation* (practising simultaneous components separately) transfers poorly.
- **Simple ≠ complex** (`wulf2002principles`). Principles from simple lab skills, such as the guidance hypothesis, don't always carry over to complex skills. For complex skills, more guidance early can be fine.
- **Chunking** (`sakai2003chunking`). People learn long visuomotor sequences by grouping them into chunks of a few elements, and the chunks show up as timing pauses between groups.
- **Skill discovery from demonstrations** (`niekum2012learning`). An example of your Level 2 idea: segment unlabelled demonstrations into reusable skills with a Bayesian nonparametric HMM, without hand-labelling.
- **Choice reaction time** (`hick1952rate`). Reaction time grows with the log of the number of possible choices.

**What we used.**
- The **Drill** mode is segmentation. Click a node to replay just that skill's track segment, starting about 3 s before its first beat, until it's clean. Following Wightman & Lintern, we drill *whole segments* (pitch *and* roll together for the braking turn), not isolated axes.
- Multi-input moves (braking turn, slalom, split-S) are **sequences of beats**, each cued separately with its own confirm. Each beat is one chunk, so the pilot only ever has one stick and one direction to attend to.
- The **reaction-time probe** uses 8 alternatives (4 axes × 2 directions), the same choice set as in-flight cues. Per Hick, a 2-choice probe would underestimate the lead time needed.
- **Level 2 (k-means) discovery** is deferred. Niekum et al. is the better-grounded route than plain k-means, because it models time. See the open questions in `workspace/README.md`.

## 5. The name: CrossFade and FADE

The original notes called the loop "RLAF", an inversion of RLHF (`christiano2017deep`): an AI giving feedback to *train a human*. "RLAIF", reinforcement learning from AI feedback, is already taken. It means AI feedback training *another AI* (`bai2022constitutional`). We first used *HLAIF* (Human Learning from AI Feedback), but it doesn't roll off the tongue and leans on readers knowing RLHF. The names now are **CrossFade** for the co-pilot, after a DJ's crossfade, where control slides from the AI to the pilot over time, and **FADE**, *Feedback-Assisted Development of Expertise*, for its training loop. Mechanically, what the prototype does is closer to classic **operant shaping**, with a cue (discriminative stimulus), a response, and an immediate confirm (reinforcer), faded over time. The motor-learning literature above covers it better than the RL literature does.

## 6. CAPs and PAPs (inspiration)

- **TLOU2 ally AI** (`collinsworth2021allies`, `aiandgames2022tlou2`). Designers place *posts* in the level. Each post is a position, sometimes with an attached animation or behaviour. At runtime the ally scores nearby posts (visibility, distance to the player, recently used, and so on) and picks one. The intelligence lives mostly in *where the posts are and what they carry*, not in a big planner.

**What we used.** Every *beat* is a post: a track position with a key axis, a direction and an owning skill. They are drawn as green posts in the 3rd-person view, in homage to the screenshot. The designer hand-writes only *which axis, near which gate*. The onset is placed **automatically** by scanning the reference trajectory for the point where that axis's demand departs from cruise (where it first exceeds 30 % of its peak). This is a small step toward Level 2: placement is already data-driven, and only the vocabulary is hand-written.

## 7. Haptics on the web

- **Gamepad API** (`w3c_gamepad`). Chrome supports `vibrationActuator.playEffect('dual-rumble', …)` on most Xbox and PlayStation controllers. The two motors (strong and weak) give a crude left/right channel. We use the strong motor for left-stick cues and the weak motor for right-stick cues. This can't give a directional push *within* a stick. The visual arrow and panned tone carry the direction.
