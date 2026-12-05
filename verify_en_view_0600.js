const { chromium } = require('/root/.nvm/versions/node/v22.13.1/lib/node_modules/playwright');
(async () => {
  const browser = await chromium.launch({ args: ['--no-sandbox'] });
  const ctx = await browser.newContext({ viewport:{width:1440,height:1100}, device_scale_factor:2, locale:'zh-CN', colorScheme:'light' });
  const page = await ctx.newPage();
  await page.goto('http://127.0.0.1:8080/?sharecode=YM64NRHD37',{waitUntil:'networkidle',timeout:90000});
  await page.waitForFunction("() => document.querySelectorAll('.entry').length > 3",{timeout:60000});
  await page.waitForTimeout(1500);
  const zhTitle = await page.locator('.entry-title').first().innerText();
  await page.click('#viewToggle button[data-mode="en"]');
  await page.waitForTimeout(800);
  const res = await page.evaluate(() => ({
    activeMode: document.querySelector('#viewToggle .seg-btn.active')?.dataset.mode,
    lsView: localStorage.getItem('viewMode'),
    enTitle: document.querySelector('.entry-title')?.innerText,
    origLink: document.querySelector('.entry a[href^="http"]')?.getAttribute('href')?.slice(0,60),
  }));
  await page.screenshot({path:'/workspace/ai-news/screenshots/deliverable_0600_1206_en_fixed.png',full_page:false});
  console.log('切前中文标题:',zhTitle.slice(0,80));
  console.log('切后英文标题:',res.enTitle?.slice(0,80));
  console.log('activeMode:',res.activeMode,'| lsView:',res.lsView,'| 原文链接:',res.origLink);
  console.log('英文视图生效:', res.activeMode==='en' && res.lsView==='en' && res.enTitle && /[A-Za-z]{4}/.test(res.enTitle));
  await browser.close();
})();
