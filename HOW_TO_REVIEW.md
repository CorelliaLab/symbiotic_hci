# How to review this repo

*Stub. It gets written properly once the perspective has claims to check. The model is slugbot's `HOW_TO_REVIEW.md`.*

For now, a useful review of the workspace asks:

1. **Does the sim do what `workspace/notes/skill-tree.md` says?** Every rule there should match a function in the `<script id="core">` block.
2. **Do the numbers in `workspace/README.md` regenerate?** Run `node workspace/experiments/harness.mjs`.
3. **Does each reference support the sentence it's attached to?** See `workspace/notes/literature.md`.
4. **Is the assistance really intent-gated?** With `Assist: Adaptive` and hands off the sticks, the drone should hold altitude but go nowhere.

Known soft spots: synthetic pilots only, angle mode only, a non-time-optimal reference, and keyboard reaction times inflated by key smoothing.
