const { chromium } = require('/root/.nvm/versions/node/v22.13.1/lib/node_modules/playwright');
const URL = 'https://a7888a7e046ffc95b.app.workbuddy.host/?sharecode=YM64NRHD37';
const OUT = '/workspace/ai-news/screenshots';
(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1280, height: 1600 } });
  await page.goto(URL, { waitUntil: 'networkidle' });
  await page.waitForSelector('.entry', { timeout: 15000 });
  await page.waitForTimeout(1500);
  // 强制 dark 并等待过渡完成
  await page.evaluate(() => document.documentElement.setAttribute('data-theme', 'dark'));
  await page.waitForTimeout(1500);
  const info = await page.evaluate(() => ({
    theme: document.documentElement.getAttribute('data-theme'),
    bg: getComputedStyle(document.body).backgroundColor,
    color: getComputedStyle(document.body).color,
  }));
  console.log('DARK_INFO', JSON.stringify(info));
  await page.screenshot({ path: `${OUT}/线上-0500-1202-暗黑.png`, fullPage: false });
  await browser.close();
  console.log('recheck done');
})();
