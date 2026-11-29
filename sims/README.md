# Sims

`v0-symbiotic-racer.html` is the simulator: one file, no dependencies, no build step. Core logic (vehicle, reference, expert, skill tree and posts, session, assistance, fading, synthetic pilot) is in `<script id="core">` and has no DOM access, so `experiments/harness.mjs` can run it in Node. The UI is below it.

Live: https://corellialab.github.io/symbiotic_hci/sims/v0-symbiotic-racer.html. Add `?record` to the URL for the frame-by-frame record mode used by `experiments/record_video.mjs`.

Later milestones go here as `v1-….html`, `v2-….html`.
