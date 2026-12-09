// 2026-12-10 05:00 巡检截图与断言（本地 8080）
const { chromium } = require('/root/.nvm/versions/node/v22.13.1/lib/node_modules/playwright');
const BASE = 'http://127.0.0.1:8080/?sharecode=YM64NRHD37';
const OUT = '/workspace/ai-news/screenshots';
const STAMP = '0500_1210';

async function inspect(page) {
  return page.evaluate(() => {
    const res = {};
    // .entry::before 规则计数
    let before = 0;
    for (const sheet of document.styleSheets) {
      let rules; try { rules = sheet.cssRules; } catch (e) { continue; }
      for (const r of rules) if (r.selectorText && r.selectorText.includes('.entry::before')) before++;
    }
    res.entry_before_rules = before;
    const m = document.querySelector('.metrics');
    if (m) {
      const cs = getComputedStyle(m);
      res.metrics_padding = [cs.paddingTop, cs.paddingRight, cs.paddingBottom, cs.paddingLeft];
      res.metrics_padding_all_zero = res.metrics_padding.every(v => parseFloat(v) === 0);
    }
    const btns = Array.from(document.querySelectorAll('button, a'));
    res.sync_buttons = btns.filter(b => /同步|sync|refresh|刷新/i.test((b.textContent||''))).map(b => (b.textContent||'').trim());
    res.entries = document.querySelectorAll('.entry').length;
    res.data_theme = document.documentElement.getAttribute('data-theme');
    res.data_view = document.documentElement.getAttribute('data-view');
    res.bg = getComputedStyle(document.body).backgroundColor;
    return res;
  });
}

async function shoot(pw, name, opts) {
  const browser = await pw.launch({ args: ['--no-sandbox'] });
  const ctx = await browser.newContext({
    viewport: { width: 1440, height: 1100 }, device_scale_factor: 1,
    locale: 'zh-CN', colorScheme: opts.colorScheme || 'light',
  });
  const page = await ctx.newPage();
  await page.goto(BASE, { waitUntil: 'networkidle', timeout: 90000 });
  await page.waitForFunction("() => document.querySelectorAll('.entry').length > 3", { timeout: 60000 });
  await page.waitForTimeout(1500);
  if (opts.theme) { await page.click(`#themeToggle button[data-theme="${opts.theme}"]`).catch(()=>{}); await page.waitForTimeout(700); }
  if (opts.view) { await page.click(`#viewToggle button[data-view="${opts.view}"]`).catch(()=>{}); await page.waitForTimeout(700); }
  const path = `${OUT}/${STAMP}_${name}.png`;
  await page.screenshot({ path, full_page: false });
  const r = await inspect(page);
  console.log(name, '=>', JSON.stringify(r));
  await browser.close();
  return r;
}

(async () => {
  const r = {};
  r.light = await shoot(chromium, 'light', { theme: 'light', colorScheme: 'light' });
  r.dark = await shoot(chromium, 'dark', { theme: 'dark', colorScheme: 'dark' });
  r.autoDark = await shoot(chromium, 'auto_dark', { theme: 'auto', colorScheme: 'dark' });
  r.autoLight = await shoot(chromium, 'auto_light', { theme: 'auto', colorScheme: 'light' });
  r.en = await shoot(chromium, 'en', { theme: 'light', view: 'en', colorScheme: 'light' });
  const summary = {
    all_entry_before_zero: Object.values(r).every(x => x.entry_before_rules === 0),
    all_metrics_padding_zero: Object.values(r).every(x => x.metrics_padding_all_zero === true),
    all_no_sync_buttons: Object.values(r).every(x => x.sync_buttons.length === 0),
    dark_is_dark: r.dark.data_theme === 'dark',
    auto_follows_dark: r.autoDark.data_theme === 'dark',
  };
  console.log('\nSUMMARY', JSON.stringify(summary));
})();
