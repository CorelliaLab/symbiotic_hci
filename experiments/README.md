# Experiments

Everything here runs the simulator's own core (`sims/v0-symbiotic-racer.html`, `<script id="core">`). Nothing is reimplemented.

| Script | What | Output |
| --- | --- | --- |
| `harness.mjs` | `loadCore()`, `runSession()`, pilot presets. Run it directly for a sanity table | `results/harness-sanity.txt` |
| `run_sweeps.mjs [track\|rating\|assist\|lead\|training\|all]` | The paper's sweeps, 3 seeds each (~10 s) | `results/*.json` |
| `plot.py` | The paper's figures | `paper/figures/fig_*.png` |
| `record_video.mjs` | Records the Watch demo frame by frame from the real sim (Playwright, `?record` mode) | `frames/` (git-ignored) |
| `make_video.py` | Explainer cards + recorded footage → video, GIFs, poster, teaser figure (ffmpeg) | `media/`, `paper/figures/fig_teaser.png` |
