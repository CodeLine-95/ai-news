const { chromium } = require('/root/.nvm/versions/node/v22.13.1/lib/node_modules/playwright');

const LOCAL = 'http://127.0.0.1:8080/?sharecode=YM64NRHD37';
const ONLINE = 'https://a7888a7e046ffc95b.app.workbuddy.host/?sharecode=YM64NRHD37';
const OUT = '/workspace/ai-news/screenshots';
const STAMP = '巡检截图-0400_1206';

async function inspect(page) {
  return await page.evaluate(() => {
    const m = document.querySelector('.metrics');
    let beforeCount = 0;
    for (const sheet of document.styleSheets) {
      let rules; try { rules = sheet.cssRules; } catch (e) { continue; }
      for (const rule of rules) if (rule.selectorText && rule.selectorText.includes('.entry::before')) beforeCount++;
    }
    const firstTitle = document.querySelector('.entry .entry-title') || document.querySelector('.entry h3') || document.querySelector('.entry');
    return {
      entry_before_rules: beforeCount,
      entry_before_content: document.querySelector('.entry') ? getComputedStyle(document.querySelector('.entry'), '::before').content : '(none)',
      metrics_padding_all_zero: m ? [getComputedStyle(m).paddingTop, getComputedStyle(m).paddingRight, getComputedStyle(m).paddingBottom, getComputedStyle(m).paddingLeft].every(v => parseFloat(v) === 0) : null,
      sync_buttons: Array.from(document.querySelectorAll('button,a')).filter(b => /同步|sync|refresh|刷新/i.test(b.textContent||'')).map(b => b.textContent.trim()),
      entries: document.querySelectorAll('.entry').length,
      data_theme: document.documentElement.getAttribute('data-theme'),
      active_view: document.querySelector('#viewToggle .seg-btn.active') ? document.querySelector('#viewToggle .seg-btn.active').dataset.mode : null,
      first_title: firstTitle ? firstTitle.textContent.trim().slice(0, 80) : null,
    };
  });
}

async function shoot(pw, name, url, opts) {
  const browser = await pw.launch({ args: ['--no-sandbox'] });
  const ctx = await browser.newContext({ viewport: { width: 2000, height: 1200 }, locale: 'zh-CN', colorScheme: opts.colorScheme || 'light' });
  const page = await ctx.newPage();
  await page.goto(url, { waitUntil: 'networkidle', timeout: 120000 });
  await page.waitForFunction("() => document.querySelectorAll('.entry').length > 3", { timeout: 90000 });
  await page.waitForTimeout(1500);
  if (opts.mode) { await page.click(`#viewToggle .seg-btn[data-mode="${opts.mode}"]`).catch(()=>{}); await page.waitForTimeout(800); }
  const path = `${OUT}/${STAMP}_${name}.png`;
  await page.screenshot({ path, full_page: false });
  const r = await inspect(page);
  console.log(name, '=>', path, '|', JSON.stringify(r));
  await browser.close();
  return r;
}

(async () => {
  const r = {};
  r.en = await shoot(chromium, '英文原文视图', LOCAL, { mode: 'en' });
  r.online = await shoot(chromium, '线上', ONLINE, { colorScheme: 'light' });
  console.log('\nDONE', JSON.stringify(r));
})();
