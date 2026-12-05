const { chromium } = require('/root/.nvm/versions/node/v22.13.1/lib/node_modules/playwright');
const fs = require('fs');

const LOCAL = 'http://127.0.0.1:8080/?sharecode=YM64NRHD37';
const ONLINE = 'https://a7888a7e046ffc95b.app.workbuddy.host/?sharecode=YM64NRHD37';
const OUT = '/workspace/ai-news/screenshots';
const STAMP = 'deliverable_1000_1205';

async function check(page) {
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
      res.metrics_padding_all_zero = res.metrics_padding.every(v => parseFloat(v) === 0);
    }
    const btns = Array.from(document.querySelectorAll('button, a'));
    res.sync_buttons = btns.filter(b => /同步|sync|refresh|刷新/i.test(b.textContent || '')).map(b => (b.textContent || '').trim());
    res.entries = document.querySelectorAll('.entry').length;
    res.data_theme = document.documentElement.getAttribute('data-theme');
    res.data_view = localStorage.getItem('viewMode') || (document.querySelector('#viewToggle .seg-btn.active') || {}).dataset?.mode || null;
    res.theme_buttons = Array.from(document.querySelectorAll('#themeToggle button')).map(b => b.dataset.theme);
    res.view_buttons = Array.from(document.querySelectorAll('#viewToggle button')).map(b => b.dataset.mode);
    res.body_bg = getComputedStyle(document.body).backgroundColor;
    const firstTitle = document.querySelector('.entry-title') || document.querySelector('.entry h2') || document.querySelector('.entry h3');
    res.first_title = firstTitle ? (firstTitle.textContent || '').trim().slice(0, 120) : '';
    return res;
  });
}

async function shoot(name, url, opts) {
  const browser = await chromium.launch({ args: ['--no-sandbox'] });
  const ctx = await browser.newContext({
    viewport: { width: 1440, height: 1100 },
    device_scale_factor: 2,
    locale: 'zh-CN',
    colorScheme: opts.colorScheme || 'light',
  });
  const page = await ctx.newPage();
  await page.goto(url, { waitUntil: 'networkidle', timeout: 90000 });
  await page.waitForFunction("() => document.querySelectorAll('.entry').length > 3", { timeout: 60000 });
  await page.waitForTimeout(1500);
  if (opts.theme) {
    await page.click(`#themeToggle button[data-theme="${opts.theme}"]`).catch(() => {});
    await page.waitForTimeout(800);
  }
  if (opts.view) {
    await page.click(`#viewToggle button[data-mode="${opts.view}"]`).catch(() => {});
    await page.waitForTimeout(800);
  }
  const path = `${OUT}/${STAMP}_${name}.png`;
  await page.screenshot({ path, full_page: false });
  const styles = await check(page);
  console.log(name, '=>', path, '|', JSON.stringify(styles));
  await browser.close();
  return styles;
}

(async () => {
  const r = {};
  r.light = await shoot('light', LOCAL, { theme: 'light', colorScheme: 'light' });
  r.dark = await shoot('dark', LOCAL, { theme: 'dark', colorScheme: 'dark' });
  r.auto_light = await shoot('auto_light', LOCAL, { theme: 'auto', colorScheme: 'light' });
  r.auto_dark = await shoot('auto_dark', LOCAL, { theme: 'auto', colorScheme: 'dark' });
  r.en = await shoot('en', LOCAL, { theme: 'light', view: 'en', colorScheme: 'light' });
  r.online = await shoot('online', ONLINE, { theme: 'light', colorScheme: 'light' });
  fs.writeFileSync(`${OUT}/${STAMP}_assert.json`, JSON.stringify(r, null, 2));
  console.log('\nDONE', JSON.stringify({
    entry_before_rules: r.light.entry_before_rules,
    metrics_padding_all_zero: r.light.metrics_padding_all_zero,
    sync_buttons: r.light.sync_buttons,
    theme_modes: r.light.theme_buttons,
    auto_follows_system: r.auto_light.body_bg !== r.auto_dark.body_bg,
    en_view_switch: r.en.data_view === 'en',
    online_entries: r.online.entries,
  }));
})();
