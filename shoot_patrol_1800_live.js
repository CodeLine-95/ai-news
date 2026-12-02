const { chromium } = require('/root/.nvm/versions/node/v22.13.1/lib/node_modules/playwright');
const fs = require('fs');

const PUBLISHED = 'https://a7888a7e046ffc95b.app.workbuddy.host/?sharecode=YM64NRHD37';
const OUT = '/workspace/ai-news/screenshots';
const STAMP = '线上-1800-1202';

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
      res.metrics_padding = { top: cs.paddingTop, right: cs.paddingRight, bottom: cs.paddingBottom, left: cs.paddingLeft };
      res.metrics_padding_all_zero = [cs.paddingTop, cs.paddingRight, cs.paddingBottom, cs.paddingLeft].every(v => parseFloat(v) === 0);
    }
    const btns = Array.from(document.querySelectorAll('button, a'));
    res.sync_buttons = btns.filter(b => /同步|sync|refresh|刷新/i.test(b.textContent || '')).map(b => (b.textContent || '').trim());
    res.entries = document.querySelectorAll('.entry').length;
    res.data_theme = document.documentElement.getAttribute('data-theme');
    res.theme_btns = Array.from(document.querySelectorAll('#themeToggle button')).map(b => b.dataset.theme);
    res.view_btns = Array.from(document.querySelectorAll('#viewToggle button')).map(b => b.dataset.mode || b.dataset.view);
    const cs = getComputedStyle(document.body);
    res.body_bg = cs.backgroundColor;
    res.body_color = cs.color;
    return res;
  });
}

async function shoot(pw, name, opts) {
  const browser = await pw.launch({ args: ['--no-sandbox'] });
  const ctx = await browser.newContext({
    viewport: { width: 1440, height: 1100 },
    device_scale_factor: 2,
    locale: 'zh-CN',
    colorScheme: opts.colorScheme || 'light',
  });
  const page = await ctx.newPage();
  const errors = [];
  page.on('pageerror', e => errors.push(String(e)));
  await page.goto(PUBLISHED, { waitUntil: 'networkidle', timeout: 90000 });
  await page.waitForFunction("() => document.querySelectorAll('.entry').length > 3", { timeout: 60000 });
  await page.waitForTimeout(2500);
  if (opts.theme) {
    await page.click(`#themeToggle button[data-theme="${opts.theme}"]`).catch(() => {});
    await page.waitForTimeout(1200);
  }
  if (opts.mode) {
    await page.click(`#viewToggle button[data-mode="${opts.mode}"]`).catch(() => {});
    await page.waitForTimeout(1200);
  }
  const path = `${OUT}/${STAMP}-${name}.png`;
  await page.screenshot({ path, full_page: false });
  const styles = await checkStyles(page);
  styles.page_errors = errors;
  console.log(name, '=>', path);
  console.log('  ', JSON.stringify(styles));
  await browser.close();
  return styles;
}

(async () => {
  const report = {};
  report.light = await shoot(chromium, '默认浅色', { theme: 'light', colorScheme: 'light' });
  report.dark = await shoot(chromium, '暗黑', { theme: 'dark', colorScheme: 'dark' });
  report.en = await shoot(chromium, '英文原文视图', { theme: 'light', mode: 'en', colorScheme: 'light' });

  // 系统自动：验证随系统主题动态切换（暗→浅实时跟随）
  const browser = await chromium.launch({ args: ['--no-sandbox'] });
  const ctx = await browser.newContext({
    viewport: { width: 1440, height: 1100 }, device_scale_factor: 2,
    locale: 'zh-CN', colorScheme: 'dark',
  });
  const page = await ctx.newPage();
  await page.goto(PUBLISHED, { waitUntil: 'networkidle', timeout: 90000 });
  await page.waitForFunction("() => document.querySelectorAll('.entry').length > 3", { timeout: 60000 });
  await page.click('#themeToggle button[data-theme="auto"]').catch(() => {});
  await page.waitForTimeout(1000);
  const darkFollow = await page.evaluate(() => document.documentElement.getAttribute('data-theme'));
  await page.screenshot({ path: `${OUT}/${STAMP}-系统自动.png`, full_page: false });
  await page.emulateMedia({ colorScheme: 'light' });
  await page.waitForTimeout(1200);
  const lightFollow = await page.evaluate(() => document.documentElement.getAttribute('data-theme'));
  report.auto = { dark_follow: darkFollow, light_follow: lightFollow, dynamic_follow: darkFollow === 'dark' && lightFollow === 'light' };
  console.log('系统自动 =>', JSON.stringify(report.auto));
  await browser.close();

  fs.writeFileSync(`${OUT}/${STAMP}_checks.json`, JSON.stringify(report, null, 2));
  console.log('\nDONE', JSON.stringify(report));
})();
