# How to review this repo

The perspective makes a small number of claims. Each one should regenerate from a script, and each citation should support the sentence it is attached to.

## Regenerate first

```bash
node experiments/run_sweeps.mjs all && python3 experiments/plot.py
python3 paper/tools/check_refs.py
```

## Claim-to-source map

| Claim in the paper | Section | Source |
| --- | --- | --- |
| Reference lap 30.78 s over 355 m; 11 beats in 7 posts | 5, 7 | `results/track.json`; `buildRef`, `buildBeats` |
| One unaided lap orders five pilots; line rating 1.00 → 0.04 | 8, 12 | `results/rating.json`; `fig_rating`, `fig_tree` |
| Adaptive help: beginner 53.9 → 40.2 s, authority 0.16; novice 97.3 → 51.9 s, 3.3 → 5.9 gates, authority 0.24; expert authority 0.004 | 10, 12 | `results/assist.json`; `fig_assist` |
| Full help: everyone ≈ 31 s, 12/12, authority 0.58 (beginner) and 0.72 (novice) | 12 | `results/assist.json` |
| Hands-off 20 s: adaptive travels 0 m; full travels 93 m through 8 gates | 12 | `assist.json` → `handsOff` |
| Response timing moves ~one-for-one with cue lead; default lead → 0.24 s early | 9, 12 | `results/lead.json`; `fig_lead` |
| HLAIF: cues 11, 11, 7, 4, 2, then 0–2; authority 0.16 → 0.005; no-fade keeps 11 cues/lap | 11, 12 | `results/training.json`; `fig_training` |
| No-fade ends with the highest rating because it is rated under help | 12 | `results/training.json` (`meanRating`, lap 10) |

The video's lap table (printed by `record_video.mjs`) is one seed of the same demo pilot and differs slightly from the 3-seed means.

## Things worth checking by hand

1. **Do the equations match the code?** Every equation in the paper names the function it comes from (`stepDrone`, `buildRef`, `expert`, `buildBeats`, `tickBeats`, `gateEvent`, `finishLap`, `assistLevel`, `shouldCue`, `Session.tick`).
2. **Is the assistance really intent-gated?** In the sim, with *Assist: Adaptive* and hands off the sticks, the drone should hold altitude and go nowhere.
3. **Does each reference support its sentence?** See `workspace/notes/literature.md`. The years of the three YouTube videos in `refs.bib` are our best guesses.
4. **Are the caveats strong enough?** The synthetic pilot's learning is a fixed rule; nothing here is evidence about people.

Known soft spots: synthetic pilots only, angle mode only, a non-time-optimal reference, hand-picked thresholds, a reaction-time update biased by the lead, and keyboard reaction times inflated by key smoothing.
