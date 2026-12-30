---
name: motion-foundation
description: "HTMLから動画を作るスキル群の共通制作手順：ブリーフ、ビートシート、HyperFramesのコンポジション1本、フレーム確認、書き出し一覧。ほかのモーション系スキル（changelog-countdown-film、chalkboard-lesson-video、caption-ladder-overlay、metric-reveal-sting）から読み込みを指示されたとき、または短いコード製の動画を作る・確認する・書き出す依頼で、より専用のスキルが当てはまらないときに使います。"
---

# Motion Foundation

> この文書は `SKILL.md`（英語版）の日本語版です。エージェントが自動で読み込むのは `SKILL.md` だけなので、日本語で運用したい場合はこのファイルを `SKILL.md` にリネームして差し替えてください。

Felo のモーション系スキルは、どれも同じやり方で動画を作ります。計画をデータとして書き、各場面を HTML で描き、動きはすべて一時停止状態の GSAP タイムラインに任せ、そのタイムラインを HyperFrames が1フレームずつシークしてファイルに書き出します。スタイル系スキルが決めるのは「画面に何を出すか」だけです。「どう組み立てて、どう確認するか」はこのスキルが決めるので、手順は一か所にまとまっています。

## 必要なもの

- Node.js 22 以上と、PATH が通った FFmpeg。
- HyperFrames CLI（`npx hyperframes …` で実行）。起動しないときは一度 `npx hyperframes doctor` を実行してください。
- API キーは不要です。書き出しはすべてユーザーのマシン上で行います。

## プロジェクトを構成する5つのファイル

`scripts/scaffold.mjs` がまとめて作成します。どのスタイル系スキルでも同じ構成です。

```
<project>/
  brief.json      動画の目的、キャンバス、使ってよい事実
  beats.json      時間つきの計画。1ビート1行、開始と長さは秒
  index.html      HyperFrames のコンポジション（スタイル系スキルのテンプレートをコピー）
  sources.md      画面上の各事実の出どころ（URL、ファイル、または「ユーザーの発言」）
  renders/        出力ファイル。<slug>-<幅>x<高さ>.<拡張子> と命名
```

作成コマンド：

```bash
node <motion-foundation>/scripts/scaffold.mjs --template <style-skill>/template --out ./my-video
```

## ステージ1：ブリーフ（質問は3つまで）

ユーザーがすでに伝えてくれた内容から `brief.json` を埋めます。足りず、しかも制作が止まる項目だけを質問します。

1. 題材とその出どころ（URL、ファイル、文字起こし、またはユーザー自身の言葉）。
2. キャンバス：`1920x1080`、`1080x1920`、`1080x1080` のいずれか。既定はスタイル系スキルの既定値です。ユーザーが配信先を挙げていれば質問しません。
3. ブランドカラーとワードマーク。指定があれば使い、なければテンプレートの配色を使ってその旨を伝えます。

音楽、フォント、尺は質問しません。それぞれのスタイル系スキルが決めます。

## ステージ2：ビートシート

HTML に手を付ける前に `beats.json` を書きます。各ビートは `{ "id", "start", "duration", "says", "shows" }` です。

- `says` は画面に出す文字。最終の文言で、スタイル系スキルの文字数上限に収めておきます。
- `shows` は映像の中身。スクリーンショットの切り抜き、手描きの図、数字など。
- ビートは隙間なくタイムラインを埋めます。最後のビートはコンポジションの `data-duration` ちょうどで終わります。

ビートシートを短い表にしてユーザーに見せ、「進めて」の一言を待ちます。何かを変えるなら、ここがいちばん安く済みます。

## ステージ3：コンポジション

スタイルのテンプレートをコピーし、データブロックと変数だけを編集します。書き出しを決定的に保つための規則で、`npx hyperframes lint` がチェックします。

- `gsap.timeline({ paused: true })` は1本だけ。組み立てが終わってから `window.__timelines["<data-composition-id>"]` に登録します。
- 初期状態は `fromTo` の中で指定し、同じ要素に CSS の `transform` を書かないこと。
- `data-start` を持つ要素の `visibility`、`display`、`autoAlpha` はトゥイーンしない。子要素を動かします。
- シードなしの `Math.random()`、`Date.now()`、ネットワーク呼び出し、`repeat: -1` は使わない。
- フォントはシステムフォントの指定だけ、またはファイル内の `@font-face` で読み込むローカルファイル。書き出し時に Web フォントの URL を読みに行かないこと。
- `<audio>` には `id` を付け、メディアに `crossorigin` を付けない。
- 文字は必ず収める：書き出し前に、`beats.json` でいちばん長い文字列をテンプレートの最小サイズで試します。

## ステージ4：確認

```bash
npx hyperframes lint
npx hyperframes check --snapshots
npx hyperframes snapshot --at <各ビートの中間時刻>
```

スナップショットは1枚ずつ開いて目で見ます。`check` がサンプル数0で通ったときは、フレームが正しいのではなく、先に lint が失敗しています。`check` の指摘が0件になるまで直して再実行し、`npx hyperframes preview --background` を実行してプレビュー URL をユーザーに送ります。

## ステージ5：書き出し一覧

書き出しはユーザーがプレビューを承認してからです。

| 用途 | コマンド |
|---|---|
| 確認用 | `npx hyperframes render --quality draft --output renders/draft.mp4` |
| 最終 MP4 | `npx hyperframes render --quality delivery --output renders/<slug>-1920x1080.mp4` |
| 透過オーバーレイ | `npx hyperframes render --format webm --output renders/<slug>.webm`（または `--format mov`） |
| 1つのテンプレートから複数パターン | `npx hyperframes render --batch rows.json --output "renders/{name}.mp4" --strict-variables` |

キャンバスサイズごとに別のコンポジションになります（`data-width` と `data-height` はファイルごとに固定）。複数の縦横比が必要なら、サイズごとに `--size` を付けて `scaffold.mjs` を実行し、文言は `brief.json` にまとめて全サイズで同じ内容にします。

## 事実のルール（全スタイル共通）

画面に出すものは作り話にしません。製品の主張、数字、引用、機能名はすべて `sources.md` の1行にたどれるようにします。出どころが裏づけない主張は、表現を弱めるのではなくビートごと削ります。スクリーンショットはユーザー自身の製品か、ユーザーが渡したファイルに限ります。ユーザーが用意していない他社のロゴ、人物、映像は載せません。

## 引き渡し

書き出しが終わったら、次の順で報告します。出力パス、各ファイルの尺とサイズ、各ビートでプレビューがどう見えたか、出どころが裏づけなかったために削った内容。
