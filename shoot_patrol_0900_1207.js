const { chromium } = require('/root/.nvm/versions/node/v22.13.1/lib/node_modules/playwright');

const LOCAL = 'http://127.0.0.1:8080/?sharecode=YM64NRHD37';
const ONLINE = 'https://a7888a7e046ffc95b.app.workbuddy.host/?sharecode=YM64NRHD37';
const OUT = '/workspace/ai-news';
const STAMP = '0900_1207_patrol';

async function checkStyles(page) {
  return await page.evaluate(() => {
    const res = {};
    let beforeCount = 0;
    for (const sheet of document.styleSheets) {
      let rules;
      try { rules = sheet.cssRules; } catch (e) { continue; }
      for (const rule of rules) {
        if (rule.selectorText && rule.selectorText.includes('.entry::before')) beforeCount++;
      }
    }
    res.entry_before_rules = beforeCount;
    const entry = document.querySelector('.entry');
    res.entry_before_content = entry ? getComputedStyle(entry, '::before').content : '(no .entry)';
    const m = document.querySelector('.metrics');
    if (m) {
      const cs = getComputedStyle(m);
      res.metrics_padding = [cs.paddingTop, cs.paddingRight, cs.paddingBottom, cs.paddingLeft];
      res.metrics_padding_all_zero = [cs.paddingTop, cs.paddingRight, cs.paddingBottom, cs.paddingLeft].every(v => parseFloat(v) === 0);
    }
    const btns = Array.from(document.querySelectorAll('button, a'));
    res.sync_buttons = btns.filter(b => /同步|sync|refresh|刷新/i.test(b.textContent || '')).map(b => (b.textContent || '').trim());
    res.entries = document.querySelectorAll('.entry').length;
    res.data_theme = document.documentElement.getAttribute('data-theme');
    return res;
  });
}

async function shoot(pw, label, url, opts) {
  const browser = await pw.launch({ args: ['--no-sandbox'] });
  const ctx = await browser.newContext({
    viewport: { width: 1440, height: 1100 },
    device_scale_factor: 2,
    locale: 'zh-CN',
    colorScheme: opts.colorScheme || 'light',
  });
  const page = await ctx.newPage();
  await page.goto(url, { waitUntil: 'networkidle', timeout: 120000 });
  await page.waitForFunction("() => document.querySelectorAll('.entry').length > 3", { timeout: 90000 });
  await page.waitForTimeout(2500);
  if (opts.theme) {
    await page.click(`#themeToggle button[data-theme="${opts.theme}"]`).catch(() => {});
    await page.waitForTimeout(900);
  }
  if (opts.mode) {
    await page.click(`#viewToggle button[data-mode="${opts.mode}"]`).catch(() => {});
    await page.waitForTimeout(1200);
  }
  const path = `${OUT}/${STAMP}_${label}.png`;
  await page.screenshot({ path, full_page: false });
  const styles = await checkStyles(page);
  console.log(label, '=>', path, '|', JSON.stringify(styles));
  await browser.close();
  return styles;
}

(async () => {
  const r = {};
  // 本地六态
  r.local_light = await shoot(chromium, 'local_light', LOCAL, { theme: 'light', colorScheme: 'light' });
  r.local_dark = await shoot(chromium, 'local_dark', LOCAL, { theme: 'dark', colorScheme: 'dark' });
  r.local_auto_dark = await shoot(chromium, 'local_auto_dark', LOCAL, { theme: 'auto', colorScheme: 'dark' });
  r.local_auto_light = await shoot(chromium, 'local_auto_light', LOCAL, { theme: 'auto', colorScheme: 'light' });
  r.local_en = await shoot(chromium, 'local_en', LOCAL, { theme: 'light', mode: 'en', colorScheme: 'light' });
  // 线上
  r.online = await shoot(chromium, 'online', ONLINE, { theme: 'light', colorScheme: 'light' });
  console.log('\nDONE', JSON.stringify(r));
})();
