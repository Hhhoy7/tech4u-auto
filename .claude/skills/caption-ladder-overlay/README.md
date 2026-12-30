# Caption Ladder Overlay

Keyword captions that stack up beside your speaker, rendered with a transparent background.

Give it the SRT or VTT transcript of a video you filmed. The agent picks the phrases worth remembering, in the speaker's own words, and times each to the moment it's said. Each phrase lands as a bold label; the previous two step up and shrink above it, so viewers always see the last three points. It renders a transparent WebM or MOV you place over the original footage.

## Install

Copy this folder to `~/.agents/skills/caption-ladder-overlay` together with `motion-foundation`, which it depends on. Claude Code reads `~/.claude/skills`, so link it there too:

```bash
mkdir -p ~/.agents/skills ~/.claude/skills
cp -r caption-ladder-overlay ~/.agents/skills/caption-ladder-overlay
ln -s ~/.agents/skills/caption-ladder-overlay ~/.claude/skills/caption-ladder-overlay
```

Requirements: Node.js 22 or newer, FFmpeg, and the HyperFrames CLI (run through `npx hyperframes`). No API key.

## Use

```
/caption-ladder-overlay Make a keyword overlay for episode-12.srt; the video is 1080x1920 and 58 seconds long.
```

## Files

- `LICENSE`
- `SKILL.ja.md`
- `SKILL.md`
- `scripts/cues.mjs`
- `template/index.html`

`SKILL.md` is what agents load. `SKILL.ja.md` is the same instructions in Japanese; rename it to `SKILL.md` to run the skill in Japanese.

## Licence

MIT. See `LICENSE`.
