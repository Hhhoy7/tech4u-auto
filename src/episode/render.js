// node render.js <scenes.json> <framesDir> [أرقام المشاهد...]
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
(async () => {
  const [json, out, ...only] = process.argv.slice(2);
  const scenes = JSON.parse(fs.readFileSync(json));
  const browser = await chromium.launch();
  const todo = scenes.filter(s => !only.length || only.includes(String(s.n)));
  // عدة صفحات بالتوازي لتسريع الرسم
  async function worker() {
    const page = await browser.newPage({ viewport: { width: 1920, height: 1080 } });
    const errors = [];
    page.on('pageerror', e => errors.push(e.message));
    await page.goto('file://' + path.join(__dirname, 'scene.html'));
    await page.evaluate(() => document.fonts.load('700 40px T').then(() => document.fonts.load('500 40px T')));
    for (let s = todo.shift(); s; s = todo.shift()) {
      const dir = path.join(out, String(s.n).padStart(3, '0'));
      fs.rmSync(dir, { recursive: true, force: true }); fs.mkdirSync(dir, { recursive: true });
      await page.evaluate(s => window.build(s), s);
      await page.evaluate(() => document.fonts.ready);
      // فوق اللقطات نقف بعد انتهاء الحركة؛ الرسوم نرسمها كاملة لأن الكاميرا تتحرك طوال المشهد
      const end = s.overlay ? Math.min(await page.evaluate(() => window.animEnd()) + 0.05, s.dur) : s.dur;
      const n = Math.max(1, Math.ceil(end * s.fps));
      for (let i = 0; i < n + (s.overlay ? 1 : 0); i++) {
        await page.evaluate(t => window.render(t), i / s.fps);
        await page.screenshot(s.overlay
          ? { path: path.join(dir, String(i).padStart(4, '0') + '.png'), omitBackground: true }
          : { path: path.join(dir, String(i).padStart(4, '0') + '.jpg'), type: 'jpeg', quality: 92 });
      }
      if (errors.length) throw new Error(`مشهد ${s.n}: ${errors.join('; ')}`);
      console.log('scene', s.n, n, 'frames');
    }
    await page.close();
  }
  await Promise.all(Array.from({ length: Math.min(4, require('os').cpus().length) }, worker));
  await browser.close();
})().catch(e => { console.error(e); process.exit(1); });
