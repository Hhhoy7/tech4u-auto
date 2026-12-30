# Changelog Countdown Film

実際のリリースノートを、5つの変更点を数え下げる24秒の動画に。

変更履歴、GitHub のリリース、出荷した内容のリストを渡すと、使う人が気づく変更を5つ選んで順位をつけ、5から1へのカウントダウンを作ります。各カードには、製品のスクリーンショットの切り抜き、飾らない見出し、ノートから取った事実を1つ載せます。1位の変更は最後に流れ、いちばん長く映ります。1920x1080 の MP4（希望があれば縦型も）と、編集できるプロジェクトが手に入ります。

## インストール

このフォルダを `~/.agents/skills/changelog-countdown-film` にコピーします。依存スキルの `motion-foundation` も一緒にコピーしてください。Claude Code は `~/.claude/skills` を読むので、そこにもリンクを張ります。

```bash
mkdir -p ~/.agents/skills ~/.claude/skills
cp -r changelog-countdown-film ~/.agents/skills/changelog-countdown-film
ln -s ~/.agents/skills/changelog-countdown-film ~/.claude/skills/changelog-countdown-film
```

必要なもの：Node.js 22 以上、FFmpeg、HyperFrames CLI（`npx hyperframes` で実行）。API キーは不要です。

## 使い方

```
/changelog-countdown-film https://example.com/changelog から、./shots のスクリーンショットを使ってリリース動画を作って。
```

## ファイル

- `LICENSE`
- `SKILL.ja.md`
- `SKILL.md`
- `template/index.html`
- `template/shots/placeholder.svg`

エージェントが読み込むのは `SKILL.md` です。`SKILL.ja.md` は同じ手順の日本語版で、日本語で運用する場合は `SKILL.md` にリネームしてください。

## ライセンス

MIT。`LICENSE` を参照してください。
