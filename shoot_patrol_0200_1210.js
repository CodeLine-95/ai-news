const { chromium } = require('/root/.nvm/versions/node/v22.13.1/lib/node_modules/playwright');

const BASE = 'https://a7888a7e046ffc95b.app.workbuddy.host/?sharecode=YM64NRHD37';
const OUT = '/workspace/ai-news/screenshots';

async function checkStyles(page) {
  return await page.evaluate(() => {
    const res = {};
    let beforeCount = 0;
    for (const sheet of document.styleSheets) {
      let rules;
      try { rules = sheet.cssRules; } catch (e) { continue; }
      for (const rule of rules) {
        if (rule.selectorText && /\.entry\s*::?before/.test(rule.selectorText)) beforeCount++;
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
    res.has_view_toggle = !!document.querySelector('#viewToggle');
    res.has_theme_toggle = !!document.querySelector('#themeToggle');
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
  await page.goto(BASE, { waitUntil: 'networkidle', timeout: 90000 });
  await page.waitForFunction("() => document.querySelectorAll('.entry').length > 3", { timeout: 60000 });
  await page.waitForTimeout(2000);
  if (opts.theme) {
    await page.click(`#themeToggle button[data-theme="${opts.theme}"]`).catch(() => {});
    await page.waitForTimeout(1200);
  }
  if (opts.en) {
    await page.click('#viewToggle button[data-mode="en"]').catch(() => {});
    await page.waitForTimeout(1200);
  }
  const path = `${OUT}/${name}`;
  await page.screenshot({ path, full_page: false });
  console.log('saved:', path);
  const styles = await checkStyles(page);
  console.log('  styles:', JSON.stringify(styles));
  await browser.close();
  return styles;
}

(async () => {
  const report = {};
  report.light = await shoot(chromium, '0200_1210_online_浅色.png', { theme: 'light', colorScheme: 'light' });
  report.dark = await shoot(chromium, '0200_1210_online_暗黑.png', { theme: 'dark', colorScheme: 'light' });
  report.auto_dark = await shoot(chromium, '0200_1210_online_系统自动-暗黑.png', { theme: 'auto', colorScheme: 'dark' });
  report.auto_light = await shoot(chromium, '0200_1210_online_系统自动-浅色.png', { theme: 'auto', colorScheme: 'light' });
  report.en = await shoot(chromium, '0200_1210_online_英文原文.png', { theme: 'light', colorScheme: 'light', en: true });
  console.log('\n=== 汇总 ===');
  console.log(JSON.stringify(report, null, 2));
})();
