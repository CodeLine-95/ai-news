// 1300 例行巡检：线上六态截图 + 浏览器端断言
const { chromium } = require('/root/.nvm/versions/node/v22.13.1/lib/node_modules/playwright');

const URL = 'https://a7888a7e046ffc95b.app.workbuddy.host/?sharecode=YM64NRHD37';
const OUT = '/workspace/ai-news';
const PREFIX = '1300_1207_patrol';

async function assertPage(page) {
  return await page.evaluate(() => {
    const res = {};
    let beforeCount = 0;
    for (const sheet of document.styleSheets) {
      let rules;
      try { rules = sheet.cssRules; } catch (e) { continue; }
      for (const r of rules) {
        if (r.selectorText && r.selectorText.includes('.entry::before')) beforeCount++;
      }
    }
    res.entry_before_rules = beforeCount;
    const entry = document.querySelector('.entry');
    res.entry_before_content = entry ? getComputedStyle(entry, '::before').content : '(no entry)';
    const m = document.querySelector('.metrics');
    if (m) {
      const cs = getComputedStyle(m);
      res.metrics_padding = [cs.paddingTop, cs.paddingRight, cs.paddingBottom, cs.paddingLeft];
      res.metrics_padding_all_zero = res.metrics_padding.every(v => parseFloat(v) === 0);
    }
    const btns = Array.from(document.querySelectorAll('button, a'));
    res.sync_buttons = btns.filter(b => /同步|sync|refresh|刷新/i.test(b.textContent || '')).map(b => b.textContent.trim());
    res.entries = document.querySelectorAll('.entry').length;
    res.data_theme = document.documentElement.getAttribute('data-theme');
    res.theme_active = (document.querySelector('#themeToggle .seg-btn.active') || {}).dataset?.theme || '';
    res.view_active = (document.querySelector('#viewToggle .seg-btn.active') || {}).dataset?.mode || '';
    res.en_titles = Array.from(document.querySelectorAll('.entry-title')).filter(e => /^[\x20-\x7E]/.test(e.textContent.trim())).length;
    return res;
  });
}

async function shoot(pw, name, { theme, scheme, view } = {}) {
  const browser = await pw.launch({ args: ['--no-sandbox'] });
  const ctx = await browser.newContext({
    viewport: { width: 1440, height: 1100 },
    device_scale_factor: 2,
    locale: 'zh-CN',
    colorScheme: scheme || 'light',
  });
  const page = await ctx.newPage();
  await page.goto(URL, { waitUntil: 'networkidle', timeout: 90000 });
  await page.waitForFunction("() => document.querySelectorAll('.entry').length > 3", { timeout: 60000 });
  await page.waitForTimeout(2000);
  if (theme) { await page.click(`#themeToggle .seg-btn[data-theme="${theme}"]`).catch(() => {}); }
  if (view) { await page.click(`#viewToggle .seg-btn[data-mode="${view}"]`).catch(() => {}); }
  await page.waitForTimeout(1200);
  const path = `${OUT}/${PREFIX}_${name}.png`;
  await page.screenshot({ path, full_page: false });
  const a = await assertPage(page);
  console.log(name, JSON.stringify(a));
  await browser.close();
  return { file: path, ...a };
}

(async () => {
  const out = {};
  out.online = await shoot(chromium, 'online');
  out.light = await shoot(chromium, 'light', { theme: 'light', scheme: 'light' });
  out.dark = await shoot(chromium, 'dark', { theme: 'dark', scheme: 'dark' });
  out.autoLight = await shoot(chromium, 'auto_light', { theme: 'auto', scheme: 'light' });
  out.autoDark = await shoot(chromium, 'auto_dark', { theme: 'auto', scheme: 'dark' });
  out.en = await shoot(chromium, 'en', { view: 'en' });
  console.log('\n=== 汇总 ===');
  console.log(JSON.stringify({
    all_entry_before_zero: Object.values(out).every(x => x.entry_before_rules === 0),
    all_metrics_padding_zero: Object.values(out).every(x => x.metrics_padding_all_zero),
    all_no_sync_buttons: Object.values(out).every(x => x.sync_buttons.length === 0),
    all_entries_ok: Object.values(out).every(x => x.entries === 3076),
    online_theme: out.online.data_theme,
    light_theme: out.light.data_theme,
    dark_theme: out.dark.data_theme,
    auto_light_theme: out.autoLight.data_theme,
    auto_dark_theme: out.autoDark.data_theme,
    en_view: out.en.view_active,
  }, null, 2));
})();
