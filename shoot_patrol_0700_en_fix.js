const { chromium } = require('/root/.nvm/versions/node/v22.13.1/lib/node_modules/playwright');
const LOCAL = 'http://127.0.0.1:8080/?sharecode=YM64NRHD37';
const OUT = '/workspace/ai-news/screenshots';
const STAMP = 'deliverable_0700_1206';

(async () => {
  const browser = await chromium.launch({ args: ['--no-sandbox'] });
  const ctx = await browser.newContext({
    viewport: { width: 1440, height: 1100 },
    device_scale_factor: 2,
    locale: 'zh-CN',
    colorScheme: 'light',
  });
  const page = await ctx.newPage();
  await page.goto(LOCAL, { waitUntil: 'networkidle', timeout: 90000 });
  await page.waitForFunction("() => document.querySelectorAll('.entry').length > 3", { timeout: 60000 });
  await page.waitForTimeout(1500);
  const before = await page.evaluate(() => ({
    mode: document.documentElement.getAttribute('data-mode'),
    title: (document.querySelector('.entry .entry-title') || document.querySelector('.entry h3') || document.querySelector('.entry')).textContent.trim().slice(0, 80),
  }));
  await page.click('#viewToggle button[data-mode="en"]');
  await page.waitForTimeout(1200);
  const after = await page.evaluate(() => ({
    mode: document.documentElement.getAttribute('data-mode'),
    title: (document.querySelector('.entry .entry-title') || document.querySelector('.entry h3') || document.querySelector('.entry')).textContent.trim().slice(0, 80),
    entries: document.querySelectorAll('.entry').length,
  }));
  const path = `${OUT}/${STAMP}_en_fixed.png`;
  await page.screenshot({ path, full_page: false });
  console.log('before', JSON.stringify(before));
  console.log('after ', JSON.stringify(after));
  console.log('saved ', path);
  await browser.close();
})();
