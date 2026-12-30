#!/usr/bin/env node
// Two steps between a transcript and the ladder overlay.
//
//   node cues.mjs list  <transcript.srt|.vtt>            print every subtitle line with its start time, as JSON
//   node cues.mjs apply <cues.json> <project>/index.html  write the chosen cues into the composition
//                       [--duration <seconds>]            footage length (default: last cue + 2.5 s)
//
// cues.json is an array of { "t": seconds, "text": "keyword phrase" }, picked by hand from `list`.
import fs from "node:fs";

const [mode, a, b] = process.argv.slice(2);
const opt = (name) => {
  const i = process.argv.indexOf(`--${name}`);
  return i >= 0 ? process.argv[i + 1] : undefined;
};

const toSeconds = (stamp) => {
  const m = stamp.trim().match(/^(?:(\d+):)?(\d{1,2}):(\d{2})[.,](\d{1,3})$/);
  if (!m) return null;
  const [, h = "0", mm, ss, ms] = m;
  return Number(h) * 3600 + Number(mm) * 60 + Number(ss) + Number(ms.padEnd(3, "0")) / 1000;
};

function list(file) {
  const raw = fs.readFileSync(file, "utf8").replace(/\r/g, "");
  const out = [];
  for (const block of raw.split(/\n{2,}/)) {
    const lines = block.split("\n").filter(Boolean);
    const timing = lines.findIndex((l) => l.includes("-->"));
    if (timing < 0) continue;
    const [start, end] = lines[timing].split("-->").map((s) => toSeconds(s.trim().split(/\s+/)[0] || ""));
    const text = lines
      .slice(timing + 1)
      .join(" ")
      .replace(/<[^>]+>/g, "")
      .trim();
    if (start === null || !text) continue;
    out.push({ t: Math.round(start * 100) / 100, end: end === null ? undefined : Math.round(end * 100) / 100, text });
  }
  console.log(JSON.stringify(out, null, 2));
}

function apply(cuesFile, htmlFile) {
  const cues = JSON.parse(fs.readFileSync(cuesFile, "utf8"));
  if (!Array.isArray(cues) || !cues.length) throw new Error("cues.json must be a non-empty array");
  let prev = -1;
  for (const [i, c] of cues.entries()) {
    if (typeof c.t !== "number" || typeof c.text !== "string" || !c.text.trim()) throw new Error(`cue ${i} needs a numeric "t" and a non-empty "text"`);
    if (c.t <= prev) throw new Error(`cue ${i} (t=${c.t}) must come after cue ${i - 1} (t=${prev})`);
    if (c.text.length > 28) console.error(`warning: cue ${i} "${c.text}" is ${c.text.length} characters; the ladder reads best at 28 or fewer`);
    prev = c.t;
  }
  const duration = Number(opt("duration") ?? Math.ceil((prev + 2.5) * 10) / 10);
  if (duration < prev + 2) console.error(`warning: the last cue gets ${(duration - prev).toFixed(2)} s on screen; 2 s is the minimum for a closing line`);

  let html = fs.readFileSync(htmlFile, "utf8");
  const block = /(<script type="application\/json" id="cues">)[\s\S]*?(<\/script>)/;
  if (!block.test(html)) throw new Error(`${htmlFile} has no <script type="application/json" id="cues"> block`);
  const body = "\n      " + JSON.stringify(cues.map(({ t, text }) => ({ t, text })), null, 2).replace(/\n/g, "\n      ") + "\n    ";
  html = html.replace(block, `$1${body}$2`);
  html = html.replace(/(data-composition-id="ladder"[^>]*data-duration=")[\d.]+(")/, `$1${duration}$2`);
  fs.writeFileSync(htmlFile, html);
  console.log(JSON.stringify({ cues: cues.length, duration }));
}

try {
  if (mode === "list" && a) list(a);
  else if (mode === "apply" && a && b) apply(a, b);
  else {
    console.error("usage: cues.mjs list <transcript.srt|.vtt> | cues.mjs apply <cues.json> <index.html> [--duration s]");
    process.exit(2);
  }
} catch (err) {
  console.error(err.message);
  process.exit(1);
}
