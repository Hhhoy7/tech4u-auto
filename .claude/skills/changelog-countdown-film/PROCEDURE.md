---
name: changelog-countdown-film
description: "Turn a product's real release notes into a 24-second countdown video: five changes counted down from 5 to 1, each with a screenshot crop, a verb-first headline and one checkable fact. Use when the user wants a release video, changelog video, \"what's new\" clip, update announcement or version launch post from a changelog URL, release notes, a GitHub release or a list of shipped changes."
---

# Changelog Countdown Film

A release video built like a countdown: the fifth-best change first and the one people will feel most last. Every card says one thing, shows where it lives in the product, and carries one fact the viewer could check. The structure does the persuading, so the copy can stay plain.

Production method, checks and render commands come from **motion-foundation**. Read its `SKILL.md` first; this file only adds what is specific to the countdown.

## What you need from the user

- **The release source** (required): a changelog URL, a GitHub release, pasted notes, or a list of changes.
- **Screenshots** (strongly preferred): one per change, from their own product. Without them, the card shows the placeholder frame and you must say so at handover.
- Optional: brand colour, product name spelling, the closing URL.

## Picking the five

1. List every change in the source with its exact wording and location (`sources.md`).
2. Drop internal-only items: refactors, dependency bumps, and fixes nobody reported.
3. Rank what's left by "would a user notice this tomorrow?" The top item becomes card 1 and plays last.
4. If fewer than five changes survive, use a three-card cut: delete `#c5`, `#c4` and their tweens, shift the remaining cards' `data-start` earlier by 7 s, and set the root `data-duration` to 17. Never pad with weak items.

## Writing the cards

| Field | Rule | Limit |
|---|---|---|
| `cNTitle` | Starts with what the user can now do or what changed, in the present tense. No "introducing", "new", "improved". | 34 characters |
| `cNFact` | One fact from the source: a number, a platform list, a limit. If the source has no fact for this change, write where to find it ("In Settings → Sharing"). | 30 characters |
| `cNShot` | Crop to the part of the screen the change touches, not the whole window. 16:9, at least 1600 px wide. | — |
| `kicker` | "N changes worth your next login" or the user's own line. | 40 characters |

Read each title aloud. If it needs the fact to make sense, rewrite the title.

## Build steps

1. Scaffold: `node <motion-foundation>/scripts/scaffold.mjs --template <this skill>/template --out ./<slug>-release`
2. Put screenshots in `shots/` as `c1.png` … `c5.png` and set the `cNShot` variables to those paths.
3. Write `beats.json` (intro, five cards, outro) and show it as a table. Wait for approval.
4. Write each value into its variable's `default` in the `data-composition-variables` block of `index.html`, so preview and render read the same text. Edit the rest of the HTML only to change layout. Preview with `npx hyperframes preview --background`.
5. Run the motion-foundation checks. Snapshot at 1.5, 4.7, 8.2, 11.7, 15.2, 19 and 22.5 s.
6. Render after approval: `npx hyperframes render --quality delivery --output renders/<slug>-1920x1080.mp4`.
7. For a vertical cut, scaffold a second project with `--size 1080x1920` and change `.card` to a single column (`grid-template-columns: 1fr`, numeral above the screenshot, `font-size` of `.num` to 260px). Copy the same variable defaults across.

## Timing

| Beat | Start | Length |
|---|---|---|
| Intro: product, release, kicker | 0 | 3 s |
| Cards 5 → 2 | 3, 6.5, 10, 13.5 | 3.5 s each |
| Card 1 | 17 | 4 s (it holds longer because it matters most) |
| Outro: product and URL | 21 | 3 s |

The film is silent by default. If the user supplies a music file, add it as `<audio id="bed" data-start="0" data-duration="24" src="audio/bed.mp3">`, fade it out over the last 1.5 s, and line up one card change with a downbeat.

## Not for

- Explaining what the product is to people who've never used it. A countdown assumes the viewer knows the product.
- Roadmaps or unreleased features. Only what has shipped goes in.
- Changes you can't show. A card without a screenshot or a fact is cut.
