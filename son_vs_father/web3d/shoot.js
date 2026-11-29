// Render an HTML/WebGL scene in headless Chromium and save the canvas as PNG.
// usage: node shoot.js scene.html out.png [t] [flash]
const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const [html, out, t = '0', flash = '1'] = process.argv.slice(2);
  const browser = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
  await page.goto('file://' + path.resolve(html) + `?t=${t}&flash=${flash}`);
  await page.waitForFunction(() => document.title === 'done', null, { timeout: 120000 });
  await page.locator('canvas').screenshot({ path: out });
  await browser.close();
})();
