// 17:00 例行巡检交付截图：浅色 / 暗黑 / 系统自动(暗) / 系统自动(浅) / 英文原文 / 线上域名
const { chromium } = require('/root/.nvm/versions/node/v22.13.1/lib/node_modules/playwright');
const LOCAL = 'http://127.0.0.1:8080/?sharecode=YM64NRHD37';
const ONLINE = 'https://a7888a7e046ffc95b.app.workbuddy.host/?sharecode=YM64NRHD37';
const OUT = '/workspace/ai-news';
const STAMP = "1700_1213_patrol";
async function checkStyles(page) {
  return await page.evaluate(() => {
    const res = {};
    let beforeCount = 0; const beforeContent = [];
    for (const sheet of document.styleSheets) {
      let rules; try { rules = sheet.cssRules; } catch (e) { continue; }
      for (const rule of rules) {
        if (rule.selectorText && rule.selectorText.includes('.entry::before')) {
          beforeCount++; try { beforeContent.push(rule.style.content || '(none)'); } catch (e) {}
        }
      }
    }
    res.entry_before_rules = beforeCount;
    res.entry_before_content_samples = beforeContent;
    const entry = document.querySelector('.entry');
    res.entry_before_content = entry ? getComputedStyle(entry, '::before').content : '(no .entry)';
    const m = document.querySelector('.metrics');
    if (m) { const cs = getComputedStyle(m); res.metrics_padding = [cs.paddingTop, cs.paddingRight, cs.paddingBottom, cs.paddingLeft]; res.metrics_padding_all_zero = res.metrics_padding.every(v => parseFloat(v) === 0); }
    const btns = Array.from(document.querySelectorAll('button, a'));
    res.sync_buttons = btns.filter(b => /同步|sync|刷新|refresh/i.test(b.textContent || '')).map(b => (b.textContent || '').trim());
    res.entries = document.querySelectorAll('.entry').length;
    res.data_theme = document.documentElement.getAttribute('data-theme');
    res.body_bg = getComputedStyle(document.body).backgroundColor;
    return res;
  });
}
async function shoot(pw, name, opts, url) {
  const browser = await pw.launch({ args: ['--no-sandbox'] });
  const ctx = await browser.newContext({ viewport: { width: 1440, height: 1100 }, device_scale_factor: 2, locale: 'zh-CN', colorScheme: opts.colorScheme || 'light' });
  const page = await ctx.newPage();
  await page.goto(url || LOCAL, { waitUntil: 'networkidle', timeout: 90000 });
  await page.waitForFunction("() => document.querySelectorAll('.entry').length > 3", { timeout: 60000 });
  await page.waitForTimeout(2000);
  if (opts.theme) { await page.click(`#themeToggle button[data-theme="${opts.theme}"]`).catch(() => {}); await page.waitForTimeout(1000); }
  if (opts.mode) { await page.click(`#viewToggle button[data-mode="${opts.mode}"]`).catch(() => {}); await page.waitForTimeout(1200); }
  const path = `${OUT}/${STAMP}_${name}.png`;
  await page.screenshot({ path, full_page: false });
  const styles = await checkStyles(page);
  console.log(name, '=>', path, '|', JSON.stringify(styles));
  await browser.close(); return styles;
}
(async () => {
  const r = {};
  r.light = await shoot(chromium, 'light', { theme: 'light', colorScheme: 'light' });
  r.dark = await shoot(chromium, 'dark', { theme: 'dark', colorScheme: 'dark' });
  r.auto_dark = await shoot(chromium, 'auto_dark', { theme: 'auto', colorScheme: 'dark' });
  r.auto_light = await shoot(chromium, 'auto_light', { theme: 'auto', colorScheme: 'light' });
  r.en = await shoot(chromium, 'en', { theme: 'light', mode: 'en', colorScheme: 'light' });
  async function shootMobile(){const b=await chromium.launch({args:['--no-sandbox']});const ctx=await b.newContext({viewport:{width:390,height:844},device_scale_factor:2,locale:'zh-CN',colorScheme:'light',isMobile:true,hasTouch:true});const pg=await ctx.newPage();await pg.goto(LOCAL_URL,{waitUntil:'networkidle',timeout:90000});await pg.waitForFunction("() => document.querySelectorAll('.entry').length > 3",{timeout:60000});await pg.waitForTimeout(2000);const path=`${OUT}/${STAMP}_mobile.png`;await pg.screenshot({path,full_page:false});const st=await checkStyles(pg);console.log('mobile =>',path,'|',JSON.stringify(st));await b.close();return st;}
  const LOCAL_URL = LOCAL;
  r.mobile = await shootMobile();
  r.online = await shoot(chromium, 'online', {}, ONLINE);
  require('fs').writeFileSync(`${OUT}/assert_1700.json`, JSON.stringify(r, null, 2));
  console.log('\nDONE');
})();
