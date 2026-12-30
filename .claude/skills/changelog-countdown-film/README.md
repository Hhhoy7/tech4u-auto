# Changelog Countdown Film

Turn real release notes into a 24-second countdown of five changes.

Point it at your changelog, a GitHub release or a list of what shipped. It picks the five changes users will notice, ranks them, and builds a countdown from 5 to 1: each card has a screenshot crop from your product, a plain headline and one fact taken from your notes. Change number 1 plays last and holds longest. You get a 1920x1080 MP4, with a vertical cut on request, plus the editable project.

## Install

Copy this folder to `~/.agents/skills/changelog-countdown-film` together with `motion-foundation`, which it depends on. Claude Code reads `~/.claude/skills`, so link it there too:

```bash
mkdir -p ~/.agents/skills ~/.claude/skills
cp -r changelog-countdown-film ~/.agents/skills/changelog-countdown-film
ln -s ~/.agents/skills/changelog-countdown-film ~/.claude/skills/changelog-countdown-film
```

Requirements: Node.js 22 or newer, FFmpeg, and the HyperFrames CLI (run through `npx hyperframes`). No API key.

## Use

```
/changelog-countdown-film Make a release video from https://example.com/changelog using the screenshots in ./shots.
```

## Files

- `LICENSE`
- `SKILL.ja.md`
- `SKILL.md`
- `template/index.html`
- `template/shots/placeholder.svg`

`SKILL.md` is what agents load. `SKILL.ja.md` is the same instructions in Japanese; rename it to `SKILL.md` to run the skill in Japanese.

## Licence

MIT. See `LICENSE`.
