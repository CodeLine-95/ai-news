const { chromium } = require('/root/.nvm/versions/node/v22.13.1/lib/node_modules/playwright');
(async () => {
  const b = await chromium.launch({ args: ['--no-sandbox'] });
  const ctx = await b.newContext({ viewport: { width: 1440, height: 1100 }, device_scale_factor: 2, locale: 'zh-CN', colorScheme: 'light' });
  const p = await ctx.newPage();
  await p.goto('https://a7888a7e046ffc95b.app.workbuddy.host/?sharecode=YM64NRHD37', { waitUntil: 'networkidle', timeout: 120000 });
  await p.waitForFunction("() => document.querySelectorAll('.entry').length > 3", { timeout: 60000 });
  await p.waitForTimeout(2000);
  await p.screenshot({ path: '/workspace/ai-news/0700_1210_patrol_线上终验.png', full_page: false });
  console.log('线上终验截图完成, entries=', await p.locator('.entry').count());
  await b.close();
})();
