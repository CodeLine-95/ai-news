const { chromium } = require('/root/.nvm/versions/node/v22.13.1/lib/node_modules/playwright');
const fs = require('fs');

const BASE = 'https://a7888a7e046ffc95b.app.workbuddy.host';
const URL = `${BASE}/?sharecode=YM64NRHD37`;
const OUT = '/workspace/ai-news/screenshots';
const STAMP = '线上-1700-1202';

(async () => {
  if (!fs.existsSync(OUT)) fs.mkdirSync(OUT, { recursive: true });
  const browser = await chromium.launch({ args: ['--no-sandbox'] });
  const ctx = await browser.newContext({
    viewport: { width: 1440, height: 1100 },
    locale: 'zh-CN',
    colorScheme: 'dark',
  });
  const page = await ctx.newPage();
  const errors = [];
  page.on('pageerror', e => errors.push(String(e)));
  await page.goto(URL, { waitUntil: 'networkidle', timeout: 90000 });
  await page.waitForFunction("() => document.querySelectorAll('.entry').length > 5", { timeout: 60000 });
  await page.waitForTimeout(1200);

  const assert = async () => page.evaluate(() => {
    const before = [];
    for (const sheet of document.styleSheets) {
      let rules; try { rules = sheet.cssRules; } catch (e) { continue; }
      for (const r of rules) if (r.selectorText && r.selectorText.includes('.entry::before')) before.push(r.selectorText);
    }
    const e = document.querySelector('.entry');
    const m = document.querySelector('.metrics');
    const cs = m ? getComputedStyle(m) : null;
    const pads = cs ? [cs.paddingTop, cs.paddingRight, cs.paddingBottom, cs.paddingLeft] : [];
    const btns = Array.from(document.querySelectorAll('button, a'));
    return {
      entry_before_rules: before.length,
      entry_before_content: e ? getComputedStyle(e, '::before').content : '(none)',
      metrics_padding: pads,
      metrics_padding_all_zero: pads.every(v => parseFloat(v) === 0),
      sync_buttons: btns.filter(b => /同步|sync|refresh|刷新/i.test(b.textContent || '')).map(b => b.textContent.trim()),
      theme_btns: Array.from(document.querySelectorAll('#themeToggle .seg-btn')).map(b => b.dataset.theme),
      view_btns: Array.from(document.querySelectorAll('#viewToggle .seg-btn')).map(b => b.dataset.mode),
      data_theme: document.documentElement.getAttribute('data-theme'),
      entries: document.querySelectorAll('.entry').length,
      body_bg: getComputedStyle(document.body).backgroundColor,
      body_color: getComputedStyle(document.body).color,
      total_text: (document.querySelector('.metrics') || {}).textContent || '',
    };
  });

  const results = {};
  const snap = async (name) => {
    await page.screenshot({ path: `${OUT}/${STAMP}-${name}.png`, fullPage: false });
    results[name] = await assert();
    console.log(name, JSON.stringify(results[name], null, 2));
  };

  await page.click('#themeToggle button[data-theme="light"]');
  await page.waitForTimeout(400);
  await snap('默认浅色');

  await page.click('#themeToggle button[data-theme="dark"]');
  await page.waitForTimeout(400);
  await snap('暗黑');

  await page.click('#themeToggle button[data-theme="auto"]');
  await page.waitForTimeout(400);
  const autoDark = await assert();
  await page.emulateMedia({ colorScheme: 'light' });
  await page.waitForTimeout(500);
  const autoLight = await assert();
  results['系统自动'] = { dark_follow: autoDark.data_theme, light_follow: autoLight.data_theme };
  console.log('系统自动', JSON.stringify(results['系统自动']));
  await page.screenshot({ path: `${OUT}/${STAMP}-系统自动.png`, fullPage: false });

  await page.click('#viewToggle button[data-mode="en"]');
  await page.waitForTimeout(500);
  await snap('英文原文视图');

  results.page_errors = errors;
  await browser.close();
  fs.writeFileSync(`${OUT}/${STAMP}_checks.json`, JSON.stringify(results, null, 2));
  console.log('DONE', `${OUT}/${STAMP}_checks.json`);
})();
