# CrossFade: A Symbiotic Drone That Teaches You to Fly, Then Lets Go

*An Open Perspective, in the same format as [slugbot](https://github.com/CorelliaLab/slugbot). **[Project page](https://corellialab.github.io/symbiotic_hci/) · [Paper (PDF)](https://corellialab.github.io/symbiotic_hci/symbiotic-drone-perspective.pdf) · [Video](media/symbiotic-racer.mp4)***

**The idea.** Someone who has never touched a video game picks up a flight stick and flies an FPV racing drone on day one. A symbiotic co-pilot does three things:

- It rates their skills on a single lap.
- It boosts only what they are already trying to do.
- It cues each move a reaction time ahead with a directional pulse, then confirms it when they get it right.

Over time it hands control back and fades out, until the pilot flies like a pro on their own. We call the co-pilot **CrossFade**, after a DJ's crossfade: control and skill slide from the AI to the pilot over time. Its training loop is **FADE**, Feedback-Assisted Development of Expertise. It is the reverse of RLHF: there, people train the AI; here, the AI trains the person. Skills are packaged as small, track-anchored *skill posts*, borrowing the Cinematic and Positional Action Packs idea from *The Last of Us Part II*. That keeps the whole system small and inspectable.

> **Status: perspective drafted.** The paper explains the maths of every component, from the vehicle model to fading, and points the next steps at hardware and a human retention study. All results come from scripted synthetic pilots, not people.

## Try it

**[▶ Try it live](https://corellialab.github.io/symbiotic_hci/)** opens the project page. From there, **Fly the prototype** opens the sim, or go straight to the [sim itself](https://corellialab.github.io/symbiotic_hci/sims/v0-symbiotic-racer.html). Press **Watch demo** to see a simulated beginner fly it first, or **Calibrate** to take the sticks.

To run it offline, download [`sims/v0-symbiotic-racer.html`](sims/v0-symbiotic-racer.html) and open it in a browser. It is a single file, with no install and no build step.

## What's here

| Path | What it is |
| --- | --- |
| `sims/v0-symbiotic-racer.html` | The simulator. One file; core logic in `<script id="core">`, UI below it |
| `experiments/` | Headless harness, sweeps, figure script, video recorder and renderer |
| `paper/` | The perspective (`symbiotic-drone.tex`, PDF), figures, `refs.bib`, reference checker |
| `media/` | The video, per-phase GIFs, poster, and `inspiration/` (original notes PDF, TLOU2 posts screenshot) |
| `site/` | Project page (deployed to GitHub Pages on push to `main`) |
| `hardware/` | Starting notes for a force-feedback stick |
| `workspace/notes/` | Literature notes, skill-tree notes, the framing essay |
| `AGENTS.md` | Brief for AI agents (and humans) |
| `HOW_TO_REVIEW.md` | Claim-to-source map for reviewers |

## Reproduce everything

```bash
node experiments/run_sweeps.mjs all      # ~10 s -> experiments/results/*.json
python3 experiments/plot.py              # -> paper/figures/*.png
node experiments/record_video.mjs        # needs Playwright + Chromium -> experiments/frames/
python3 experiments/make_video.py        # needs ffmpeg -> media/symbiotic-racer.mp4, media/gifs/
cd paper && pdflatex symbiotic-drone && bibtex symbiotic-drone && pdflatex symbiotic-drone && pdflatex symbiotic-drone
python3 paper/tools/check_refs.py        # every citation resolves and has a DOI or URL
```

## Credits

- Idea, direction and review: **Von Simmons**.
- Implementation (sim, harness, sweeps, figures, video, paper draft, site): **Claude Opus 5.5 (Anthropic)**, working as an AI collaborator.

## License

Code: MIT (`LICENSE`). Paper, docs, figures and media: CC BY 4.0 (`LICENSE-DOCS.md`). Third-party material in `media/inspiration/` stays with its creators. See the credits there.
