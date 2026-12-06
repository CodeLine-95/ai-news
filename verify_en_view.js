const { chromium } = require('/root/.nvm/versions/node/v22.13.1/lib/node_modules/playwright');
const URL = 'https://a7888a7e046ffc95b.app.workbuddy.host/?sharecode=YM64NRHD37';
(async () => {
  const browser = await chromium.launch({ args:['--no-sandbox'] });
  const ctx = await browser.newContext({ viewport:{width:1440,height:1100}, device_scale_factor:2, locale:'zh-CN', colorScheme:'light' });
  const page = await ctx.newPage();
  await page.goto(URL,{waitUntil:'networkidle',timeout:90000});
  await page.waitForFunction("() => document.querySelectorAll('.entry').length > 3",{timeout:60000});
  const zh = await page.evaluate(() => document.querySelector('.entry-title')?.innerText || document.querySelector('.entry')?.innerText.slice(0,120));
  await page.click('#viewToggle button[data-mode="en"]');
  await page.waitForTimeout(800);
  const en = await page.evaluate(() => document.querySelector('.entry-title')?.innerText || document.querySelector('.entry')?.innerText.slice(0,120));
  await page.screenshot({path:'/workspace/ai-news/screenshots/deliverable_0900_1206_en_fixed.png',full_page:false});
  console.log('ZH:',zh);console.log('EN:',en);console.log('SWITCH_OK:', zh !== en);
  await browser.close();
})();
