#!/usr/bin/env node
// Copies a style skill's template into a new project folder and writes the
// starter brief.json, beats.json and sources.md that motion-foundation expects.
//
//   node scaffold.mjs --template <style-skill>/template --out ./my-video [--size 1080x1920] [--force]
import fs from "node:fs";
import path from "node:path";

const args = process.argv.slice(2);
const opt = (name, fallback) => {
  const i = args.indexOf(`--${name}`);
  return i >= 0 && args[i + 1] && !args[i + 1].startsWith("--") ? args[i + 1] : fallback;
};
const flag = (name) => args.includes(`--${name}`);

const template = opt("template");
const out = opt("out");
const size = opt("size");
if (!template || !out) {
  console.error("usage: scaffold.mjs --template <dir> --out <dir> [--size WxH] [--force]");
  process.exit(2);
}
if (!fs.existsSync(path.join(template, "index.html"))) {
  console.error(`no index.html in ${template}`);
  process.exit(1);
}
if (fs.existsSync(out) && fs.readdirSync(out).length && !flag("force")) {
  console.error(`${out} is not empty; pass --force to write into it`);
  process.exit(1);
}

fs.mkdirSync(path.join(out, "renders"), { recursive: true });
for (const entry of fs.readdirSync(template, { withFileTypes: true })) {
  const from = path.join(template, entry.name);
  const to = path.join(out, entry.name);
  fs.cpSync(from, to, { recursive: true });
}

const htmlPath = path.join(out, "index.html");
let html = fs.readFileSync(htmlPath, "utf8");
if (size) {
  const m = size.match(/^(\d{3,4})x(\d{3,4})$/);
  if (!m) {
    console.error("--size must look like 1080x1920");
    process.exit(2);
  }
  html = html.replace(/data-width="\d+"/, `data-width="${m[1]}"`).replace(/data-height="\d+"/, `data-height="${m[2]}"`);
  html = html.replace(/<meta name="viewport" content="width=\d+, height=\d+"/, `<meta name="viewport" content="width=${m[1]}, height=${m[2]}"`);
  fs.writeFileSync(htmlPath, html);
}

const width = Number(html.match(/data-width="(\d+)"/)?.[1]);
const height = Number(html.match(/data-height="(\d+)"/)?.[1]);
const duration = Number(html.match(/data-duration="([\d.]+)"/)?.[1]);

const writeIfAbsent = (name, body) => {
  const f = path.join(out, name);
  if (!fs.existsSync(f)) fs.writeFileSync(f, body);
};

writeIfAbsent(
  "brief.json",
  JSON.stringify(
    {
      style: path.basename(path.resolve(template, "..")),
      subject: "",
      source: "",
      audience: "",
      canvas: { width, height },
      duration,
      brand: { name: "", color: "", wordmark: "" },
      language: "en",
    },
    null,
    2,
  ) + "\n",
);
writeIfAbsent("beats.json", JSON.stringify([], null, 2) + "\n");
writeIfAbsent("sources.md", "# Sources\n\n| On screen | Source |\n|---|---|\n");

console.log(JSON.stringify({ project: path.resolve(out), width, height, duration }));
