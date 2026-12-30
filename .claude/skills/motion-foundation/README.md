# Motion Foundation

The shared build-and-check method behind every Felo motion skill.

Motion Foundation is the method the video skills share. It sets up a project (brief, beat sheet, sources list and a HyperFrames composition), runs the lint, frame and contrast checks, and holds the render commands for MP4, transparent WebM and batch variants. The style skills install it automatically; you can also use it on its own to start and check any short coded video.

## Install

Copy this folder to `~/.agents/skills/motion-foundation`. Claude Code reads `~/.claude/skills`, so link it there too:

```bash
mkdir -p ~/.agents/skills ~/.claude/skills
cp -r motion-foundation ~/.agents/skills/motion-foundation
ln -s ~/.agents/skills/motion-foundation ~/.claude/skills/motion-foundation
```

Requirements: Node.js 22 or newer, FFmpeg, and the HyperFrames CLI (run through `npx hyperframes`). No API key.

## Use

```
/motion-foundation Scaffold a 1080x1920 project from this template and run the checks.
```

## Files

- `LICENSE`
- `SKILL.ja.md`
- `SKILL.md`
- `scripts/scaffold.mjs`

`SKILL.md` is what agents load. `SKILL.ja.md` is the same instructions in Japanese; rename it to `SKILL.md` to run the skill in Japanese.

## Licence

MIT. See `LICENSE`.
