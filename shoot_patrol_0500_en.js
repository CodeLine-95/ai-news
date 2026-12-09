const { chromium } = require('/root/.nvm/versions/node/v22.13.1/lib/node_modules/playwright');
const BASE = 'http://127.0.0.1:8080/?sharecode=YM64NRHD37';
(async () => {
  const browser = await chromium.launch({ args: ['--no-sandbox'] });
  const ctx = await browser.newContext({ viewport: { width: 1440, height: 1100 }, device_scale_factor: 1, locale: 'zh-CN', colorScheme: 'light' });
  const page = await ctx.newPage();
  await page.goto(BASE, { waitUntil: 'networkidle', timeout: 90000 });
  await page.waitForFunction("() => document.querySelectorAll('.entry').length > 3", { timeout: 60000 });
  await page.waitForTimeout(1200);
  await page.click('#viewToggle button[data-mode="en"]');
  await page.waitForTimeout(1000);
  const r = await page.evaluate(() => ({
    active_view: (document.querySelector('#viewToggle .seg-btn.active')||{}).textContent,
    first_entry: (document.querySelector('.entry-title')||{}).textContent,
  }));
  console.log('EN VIEW:', JSON.stringify(r));
  await page.screenshot({ path: '/workspace/ai-news/screenshots/0500_1210_en.png', full_page: false });
  await browser.close();
})();
