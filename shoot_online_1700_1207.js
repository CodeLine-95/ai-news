const { chromium } = require('/root/.nvm/versions/node/v22.13.1/lib/node_modules/playwright');
const URL = 'https://a7888a7e046ffc95b.app.workbuddy.host/?sharecode=YM64NRHD37';
(async () => {
  const browser = await chromium.launch({ args: ['--no-sandbox'] });
  const ctx = await browser.newContext({ viewport:{width:1440,height:1100}, device_scale_factor:2, locale:'zh-CN', colorScheme:'light' });
  const page = await ctx.newPage();
  await page.goto(URL, { waitUntil:'networkidle', timeout:90000 });
  await page.waitForFunction("() => document.querySelectorAll('.entry').length > 3", { timeout:60000 });
  await page.waitForTimeout(2000);
  const path = '/workspace/ai-news/screenshots/deliverable_1700_1207_online.png';
  await page.screenshot({ path, full_page:false });
  const r = await page.evaluate(() => {
    let before=0; for(const s of document.styleSheets){let rr;try{rr=s.cssRules}catch(e){continue}for(const rule of rr){if(rule.selectorText&&rule.selectorText.includes('.entry::before'))before++}}
    const m=document.querySelector('.metrics'); const cs=m?getComputedStyle(m):null;
    const btns=Array.from(document.querySelectorAll('button,a'));
    return {entry_before_rules:before, metrics_padding:cs?[cs.paddingTop,cs.paddingRight,cs.paddingBottom,cs.paddingLeft]:null, sync_buttons:btns.filter(b=>/同步|sync|refresh|刷新/i.test(b.textContent||'')).map(b=>b.textContent.trim()), entries:document.querySelectorAll('.entry').length, data_theme:document.documentElement.getAttribute('data-theme')};
  });
  console.log('online =>', path, '|', JSON.stringify(r));
  await browser.close();
})();
