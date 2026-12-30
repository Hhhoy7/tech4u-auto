---
name: motion-foundation
description: "Shared production method for HTML-to-video skills: brief, beat sheet, one HyperFrames composition, frame checks and a render matrix. Load it when another motion skill (changelog-countdown-film, chalkboard-lesson-video, caption-ladder-overlay, metric-reveal-sting) says to, or when the user asks to start, check or render a short coded video and no more specific skill fits."
---

# Motion Foundation

Every Felo motion skill makes video the same way: write the plan as data, draw each moment as HTML, let a paused GSAP timeline own all movement, then have HyperFrames seek that timeline frame by frame into a file. The style skills only decide *what* goes on screen. This skill decides *how* it gets built and checked, so the method lives in one place.

## Requirements

- Node.js 22 or newer and FFmpeg on the PATH.
- The HyperFrames CLI, run through `npx hyperframes …`. Run `npx hyperframes doctor` once if anything fails to start.
- No API key. Everything renders on the user's machine.

## The five files of a project

`scripts/scaffold.mjs` creates them. Every style skill builds the same project shape:

```
<project>/
  brief.json      what the video is for, the canvas, the facts it may use
  beats.json      the timed plan: one row per beat, start and length in seconds
  index.html      the HyperFrames composition (copied from the style skill's template)
  sources.md      where each on-screen fact came from (URL, file, or "user said")
  renders/        output files, named <slug>-<width>x<height>.<ext>
```

Start one with:

```bash
node <motion-foundation>/scripts/scaffold.mjs --template <style-skill>/template --out ./my-video
```

## Stage 1: Brief (ask at most three questions)

Fill `brief.json` from what the user already gave you. Ask only for what is missing *and* blocks the build:

1. The subject and its source (a URL, a file, a transcript, or the user's own words).
2. The canvas: `1920x1080`, `1080x1920` or `1080x1080`. Default to the style skill's default; don't ask if the user named a platform.
3. Brand colour and wordmark. Use them if given; otherwise use the template's palette and say so.

Don't ask about music, fonts or duration. Each style skill sets those.

## Stage 2: Beat sheet

Write `beats.json` before touching HTML. Each beat is `{ "id", "start", "duration", "says", "shows" }`:

- `says` is the on-screen text, final wording, already cut to the style skill's word limit.
- `shows` names the visual: a screenshot crop, a drawn diagram, a number.
- Beats tile the timeline with no gaps. The last beat ends exactly at the composition's `data-duration`.

Show the beat sheet to the user as a short table and wait for one "go". This is the cheapest place to change anything.

## Stage 3: Composition

Copy the style template, then edit only its data block and variables. Rules that keep renders deterministic, and that `npx hyperframes lint` enforces:

- One `gsap.timeline({ paused: true })`, registered at `window.__timelines["<data-composition-id>"]` after it is fully built.
- Set start states inside `fromTo`, never with a CSS `transform` on the same element.
- Never tween `visibility`, `display` or `autoAlpha` on an element that carries `data-start`; animate a child.
- No `Math.random()` without a seed, no `Date.now()`, no network calls, no `repeat: -1`.
- Fonts: system stacks only, or a local file with an in-file `@font-face`. No webfont URLs at render time.
- `<audio>` needs an `id`; no `crossorigin` on media.
- Text must fit: test the longest string from `beats.json` at the template's smallest size before rendering.

## Stage 4: Checks

```bash
npx hyperframes lint
npx hyperframes check --snapshots
npx hyperframes snapshot --at <midpoint of every beat>
```

Open every snapshot and look at it. A clean `check` with zero samples means lint failed first, not that the frames are fine. Fix and re-run until `check` reports no findings, then run `npx hyperframes preview --background` and send the user the preview URL.

## Stage 5: Render matrix

Render only after the user approves the preview.

| Need | Command |
|---|---|
| Quick look | `npx hyperframes render --quality draft --output renders/draft.mp4` |
| Final MP4 | `npx hyperframes render --quality delivery --output renders/<slug>-1920x1080.mp4` |
| Transparent overlay | `npx hyperframes render --format webm --output renders/<slug>.webm` (or `--format mov`) |
| Many variants from one template | `npx hyperframes render --batch rows.json --output "renders/{name}.mp4" --strict-variables` |

Each canvas size is its own composition (`data-width` and `data-height` are fixed per file). For several aspect ratios, run `scaffold.mjs` once per size with `--size`, and keep the text in `brief.json` so all copies say the same thing.

## Fact rule (all style skills)

Nothing on screen is invented. Every product claim, number, quote or feature name traces to a line in `sources.md`. If the source doesn't support a claim, cut the beat rather than soften the wording. Screenshots must be the user's own product or files they supplied. Don't place third-party logos, people or footage the user hasn't provided.

## Handover

When the render is done, report in this order: the output paths, the duration and size of each file, what the preview looked like at each beat, and anything you cut because the source didn't support it.
