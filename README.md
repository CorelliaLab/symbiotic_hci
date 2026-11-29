# Symbiotic HCI: a co-pilot that teaches you to race

*An Open Perspective in progress, in the same format as [slugbot](https://github.com/CorelliaLab/slugbot).*

**The idea.** Someone who has never touched a video game picks up a flight stick and flies an FPV racing drone on day one. A symbiotic co-pilot does three things:

- It rates their skills on a single lap.
- It boosts only what they are already trying to do.
- It cues each move a reaction time ahead with a directional pulse, then confirms it when they get it right.

Over time it hands control back and fades out, until the pilot flies like a pro on their own. Skills are packaged as small, track-anchored *skill posts*, borrowing the Cinematic and Positional Action Packs idea from *The Last of Us Part II*. That keeps the whole system small and inspectable.

> **Status: workspace phase.** The working prototype lives in [`workspace/`](workspace/). Everything else in this repo is the perspective's scaffolding. It gets filled in once the sim is solid.

## Try it

**[▶ Try it live](https://corellialab.github.io/symbiotic_hci/)** opens the project page. From there, **Fly the prototype** opens the sim, or go straight to the [sim itself](https://corellialab.github.io/symbiotic_hci/sims/v0-symbiotic-racer.html). Press **Watch demo** to see a simulated beginner fly it first, or **Calibrate** to take the sticks.

To run it offline, download [`workspace/sim/v0-symbiotic-racer.html`](workspace/sim/v0-symbiotic-racer.html) and open it in a browser. It is a single file, with no install and no build step.

## What's here

| Path | What it is | Status |
| --- | --- | --- |
| `workspace/` | Prototype sim, headless harness, literature notes, skill-tree notes | **Active** |
| `sims/` | Milestone sims (v1, v2, …), promoted from `workspace/` | Scaffold |
| `experiments/` | Sweeps and figure scripts | Scaffold |
| `paper/` | Perspective paper, `refs.bib`, reference checker | Bibliography started; paper outline only |
| `hardware/` | Haptic stick design starting point | Scaffold |
| `media/inspiration/` | The original notes (PDF) and the TLOU2 posts screenshot | Done |
| `site/` | Project page | Placeholder |
| `AGENTS.md` | Brief for AI agents (and humans) | Draft |
| `HOW_TO_REVIEW.md` | Review guide | Stub |

## Credits

- Idea, direction and review: **Von Simmons**.
- Implementation (sim, harness, literature notes, scaffolding): **Claude Opus 5.5 (Anthropic)**, working as an AI collaborator.

## License

Code: MIT (`LICENSE`). Paper, docs, figures and media: CC BY 4.0 (`LICENSE-DOCS.md`). Third-party material in `media/inspiration/` stays with its creators. See the credits there.
