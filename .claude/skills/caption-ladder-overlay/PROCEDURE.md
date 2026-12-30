---
name: caption-ladder-overlay
description: "Build a transparent keyword-caption overlay for talking-head footage: each key phrase lands as a bold label, and earlier ones step up and shrink, so viewers see the last three points at a glance. Works from an SRT or VTT transcript and renders a WebM or MOV with alpha to drop over the original video. Use when a creator, podcaster or course maker wants kinetic captions, keyword pop-ups, emphasis text or B-roll titles over a video they already filmed."
---

# Caption Ladder Overlay

Subtitles show everything that's said. A ladder shows only the phrases worth remembering, stacked so the newest is biggest and the two before it are still readable above it. Viewers who look away for a second can catch up from the ladder. The output is a transparent video, so it goes on top of the user's own footage in any editor, and the footage itself is never touched.

Production method, checks and render commands come from **motion-foundation**. Read its `SKILL.md` first; this file only adds what is specific to the overlay.

## What you need from the user

- **A transcript with timings** (required): SRT or VTT. If they only have the video, ask them to export captions from their editor or platform. Don't transcribe someone else's footage without their say-so.
- **The footage size**: 1920×1080, 1080×1920 or 1080×1080. It must match, or the overlay will be scaled.
- **The footage length** in seconds.
- Optional: accent colour (default yellow `#FFD43B` with near-black text), which side the ladder sits on.

## Choosing the phrases

1. List every subtitle line: `node <this skill>/scripts/cues.mjs list transcript.srt > lines.json`
2. Pick the phrases a viewer would write down. Typically one every 2 to 4 seconds while the speaker is making points, and none during anecdotes or asides.
3. Cut each to the words that carry it, at most 28 characters: "Water before coffee", not "So the second thing I do is drink water before coffee".
4. Use the speaker's own words. Shorten, but don't paraphrase into claims they didn't make.
5. Time each phrase to the moment the speaker *says* it (the subtitle start, nudged later by up to half a second if the phrase sits mid-line).
6. Save the list as `cues.json`: `[{ "t": 4.2, "text": "No phone in bed" }, …]`, and show it to the user as a table before building.

## Build steps

1. Scaffold: `node <motion-foundation>/scripts/scaffold.mjs --template <this skill>/template --out ./<video>-ladder --size <footage size>`
2. Write the cues in: `node <this skill>/scripts/cues.mjs apply cues.json ./<video>-ladder/index.html --duration <footage length>`
3. Set the accent and ink colours as the variables' `default`s in `index.html`. For a right-hand ladder, change `#ladder` to `right: 6%; left: auto;` and the rung `transformOrigin` in the script to `"100% 100%"`, with `.rung { left: auto; right: 0; }`.
4. For vertical footage, set `#ladder { bottom: 30%; width: 84%; }` and `.rung { font-size: 72px; }` so the ladder clears the platform's own buttons and captions.
5. Run the motion-foundation checks. `first_frame_empty` is expected for an overlay; any other finding gets fixed. Snapshot at a few cue times plus 0.3 s.
6. Render after approval, with alpha: `npx hyperframes render --format webm --output renders/<video>-ladder.webm` (use `--format mov` for Final Cut Pro or Premiere workflows).

## How the ladder behaves

| Situation | What happens |
|---|---|
| A new phrase arrives | It lands at the bottom at full size; the others step up one rung |
| Fourth phrase in a row | The top rung drops off |
| No new phrase for 4.5 s | The whole ladder clears; the next phrase starts a fresh one |
| The film ends | Everything fades 0.3 s before the end |

Change `HOLD`, `SLOT` and `STEPS` in the script to adjust these. Keep at most three rungs: a fourth is too small to read on a phone.

## Putting it on the footage

In an editor, place the WebM or MOV on the track above the footage at 0:00. To burn it in with FFmpeg:

```bash
ffmpeg -i footage.mp4 -c:v libvpx-vp9 -i renders/<video>-ladder.webm \
  -filter_complex "[0:v][1:v]overlay=0:0:format=auto" -c:a copy out.mp4
```

The `-c:v libvpx-vp9` before the WebM input is what makes FFmpeg read its alpha channel. Without it the overlay comes out on black.

## Not for

- Full word-by-word subtitles. Use the platform's captions for accessibility; the ladder adds emphasis on top of them.
- Footage the user doesn't own or have permission to edit.
- Changing what the speaker said. If a phrase needs rewording to make sense, it's the wrong phrase.
