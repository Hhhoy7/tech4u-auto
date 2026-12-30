# Motion Foundation

Felo のモーション系スキルすべてに共通する、制作と確認の手順。

Motion Foundation は、動画スキル同士で共有している制作手順です。プロジェクト（ブリーフ、ビートシート、出典リスト、HyperFrames のコンポジション）を用意し、lint・フレーム・コントラストの確認を実行し、MP4、透過 WebM、一括書き出し用のコマンドをまとめています。スタイル系スキルをインストールすると自動で入りますが、単体でも短いコード製動画の立ち上げと確認に使えます。

## インストール

このフォルダを `~/.agents/skills/motion-foundation` にコピーします。Claude Code は `~/.claude/skills` を読むので、そこにもリンクを張ります。

```bash
mkdir -p ~/.agents/skills ~/.claude/skills
cp -r motion-foundation ~/.agents/skills/motion-foundation
ln -s ~/.agents/skills/motion-foundation ~/.claude/skills/motion-foundation
```

必要なもの：Node.js 22 以上、FFmpeg、HyperFrames CLI（`npx hyperframes` で実行）。API キーは不要です。

## 使い方

```
/motion-foundation このテンプレートから 1080x1920 のプロジェクトを作って確認まで実行して。
```

## ファイル

- `LICENSE`
- `SKILL.ja.md`
- `SKILL.md`
- `scripts/scaffold.mjs`

エージェントが読み込むのは `SKILL.md` です。`SKILL.ja.md` は同じ手順の日本語版で、日本語で運用する場合は `SKILL.md` にリネームしてください。

## ライセンス

MIT。`LICENSE` を参照してください。
