const { chromium } = require('/root/.nvm/versions/node/v22.13.1/lib/node_modules/playwright');

const LOCAL = 'http://127.0.0.1:8080/?sharecode=YM64NRHD37';
const ONLINE = 'https://a7888a7e046ffc95b.app.workbuddy.host/?sharecode=YM64NRHD37';
const OUT = '/workspace/ai-news/screenshots';
const STAMP = "deliverable_1600_1206";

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
    res.data_view = document.documentElement.getAttribute('data-view');
    res.theme_btns = Array.from(document.querySelectorAll('#themeToggle .seg-btn')).map(b => b.dataset.theme);
    return res;
  });
}

async function shoot(pw, url, name, opts) {
  const browser = await pw.launch({ args: ['--no-sandbox'] });
  const ctx = await browser.newContext({
    viewport: { width: 1440, height: 1100 },
    device_scale_factor: 2,
    locale: 'zh-CN',
    colorScheme: opts.colorScheme || 'light',
  });
  const page = await ctx.newPage();
  await page.goto(url, { waitUntil: 'networkidle', timeout: 90000 });
  await page.waitForFunction("() => document.querySelectorAll('.entry').length > 3", { timeout: 60000 });
  await page.waitForTimeout(2000);
  if (opts.theme) {
    await page.click(`#themeToggle button[data-theme="${opts.theme}"]`).catch(() => {});
    await page.waitForTimeout(800);
  }
  let viewSwitchOk = null;
  if (opts.view) {
    const selector = `#viewToggle button[data-mode="${opts.view}"]`;
    const before = await page.evaluate(() => document.querySelector('.entry-title')?.innerText || '');
    const clicked = await page.click(selector).then(() => true).catch(() => false);
    await page.waitForTimeout(800);
    const after = await page.evaluate(() => document.querySelector('.entry-title')?.innerText || '');
    viewSwitchOk = { clicked, before: before.slice(0, 60), after: after.slice(0, 60), changed: !!before && before !== after };
  }
  const path = `${OUT}/${STAMP}_${name}.png`;
  await page.screenshot({ path, full_page: false });
  const styles = await checkStyles(page);
  if (viewSwitchOk) styles.view_switch = viewSwitchOk;
  console.log(name, '=>', path, '|', JSON.stringify(styles));
  await browser.close();
  return styles;
}

(async () => {
  const r = {};
  r.light = await shoot(chromium, LOCAL, 'light', { theme: 'light', colorScheme: 'light' });
  r.dark = await shoot(chromium, LOCAL, 'dark', { theme: 'dark', colorScheme: 'dark' });
  r.autoDark = await shoot(chromium, LOCAL, 'auto_dark', { theme: 'auto', colorScheme: 'dark' });
  r.autoLight = await shoot(chromium, LOCAL, 'auto_light', { theme: 'auto', colorScheme: 'light' });
  r.en = await shoot(chromium, LOCAL, 'en', { theme: 'light', view: 'en', colorScheme: 'light' });
  r.online = await shoot(chromium, ONLINE, 'online', { theme: 'dark', colorScheme: 'dark' });
  require('fs').writeFileSync('/workspace/ai-news/data/patrol_1600_assertions.json', JSON.stringify(r, null, 2));
  console.log('\nDONE', JSON.stringify(r));
})();
