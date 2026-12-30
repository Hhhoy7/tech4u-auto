# Caption Ladder Overlay

話し手の横に積み上がるキーワード字幕を、背景透過で書き出し。

撮影済みの動画の文字起こし（SRT または VTT）を渡すと、エージェントが覚えておく価値のあるフレーズを話し手自身の言葉から選び、口にした瞬間に合わせます。各フレーズは太字のラベルとして現れ、直前の2つは一段上がって小さくなるので、見る人には常に直近3つの要点が見えます。元の映像に重ねる背景透過の WebM か MOV を書き出します。

## インストール

このフォルダを `~/.agents/skills/caption-ladder-overlay` にコピーします。依存スキルの `motion-foundation` も一緒にコピーしてください。Claude Code は `~/.claude/skills` を読むので、そこにもリンクを張ります。

```bash
mkdir -p ~/.agents/skills ~/.claude/skills
cp -r caption-ladder-overlay ~/.agents/skills/caption-ladder-overlay
ln -s ~/.agents/skills/caption-ladder-overlay ~/.claude/skills/caption-ladder-overlay
```

必要なもの：Node.js 22 以上、FFmpeg、HyperFrames CLI（`npx hyperframes` で実行）。API キーは不要です。

## 使い方

```
/caption-ladder-overlay episode-12.srt からキーワードのオーバーレイを作って。動画は 1080x1920、長さは58秒。
```

## ファイル

- `LICENSE`
- `SKILL.ja.md`
- `SKILL.md`
- `scripts/cues.mjs`
- `template/index.html`

エージェントが読み込むのは `SKILL.md` です。`SKILL.ja.md` は同じ手順の日本語版で、日本語で運用する場合は `SKILL.md` にリネームしてください。

## ライセンス

MIT。`LICENSE` を参照してください。
