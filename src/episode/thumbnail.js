// node thumbnail.js <spec.json> <out.jpg>   (1280×720)
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
(async () => {
  const [json, out] = process.argv.slice(2);
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 2 / 3 });
  await page.goto('file://' + path.join(__dirname, 'scene.html'));
  await page.evaluate(() => document.fonts.load('700 40px T'));
  await page.evaluate(v => window.thumb(v), JSON.parse(fs.readFileSync(json)));
  await page.evaluate(() => document.fonts.ready);
  await page.screenshot({ path: out, type: 'jpeg', quality: 92 });
  await browser.close();
})().catch(e => { console.error(e); process.exit(1); });
