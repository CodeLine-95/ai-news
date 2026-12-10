const fs = require('fs');
const { chromium } = require('/root/.nvm/versions/node/v22.13.1/lib/node_modules/playwright');

const LOCAL = 'http://127.0.0.1:8080/?sharecode=YM64NRHD37';
const ONLINE = 'https://a7888a7e046ffc95b.app.workbuddy.host/?sharecode=YM64NRHD37';
const OUT = '/workspace/ai-news';
const STAMP = '0900_1210_patrol';

const POLISHED = [
  '博通 AI 芯片收入同比增长 245%，半导体业务引领增长',
  'AI 芯片销量激增 245%，博通业绩与营收再超预期',
  '英伟达发布一系列关于自身业务问题的新警告',
  '在 Datasette 中运行 Qwen 等本地大模型分析数据、构建定制应用（Advent 第 9 天）',
  'datasette-llama-server-mac 1.1.1a0 发布',
  'datasette-llama-server 0.1a0 发布',
];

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
    res.theme_btns = Array.from(document.querySelectorAll('#themeToggle .seg-btn')).map(b => b.dataset.theme);
    res.view_btns = Array.from(document.querySelectorAll('#viewToggle .seg-btn')).map(b => b.dataset.mode);
    res.view_mode = localStorage.getItem('viewMode');
    res.body_bg = getComputedStyle(document.body).backgroundColor;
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
  await page.goto(opts.url || LOCAL, { waitUntil: 'networkidle', timeout: 120000 });
  await page.waitForFunction("() => document.querySelectorAll('.entry').length > 3", { timeout: 60000 });
  await page.waitForTimeout(2500);
  if (opts.theme) {
    await page.click(`#themeToggle button[data-theme="${opts.theme}"]`).catch(() => {});
    await page.waitForTimeout(1200);
  }
  if (opts.view) {
    await page.click(`#viewToggle .seg-btn[data-mode="${opts.view}"]`).catch(() => {});
    await page.waitForTimeout(800);
  }
  if (opts.emulate) {
    await page.emulateMedia({ colorScheme: opts.emulate });
    await page.waitForTimeout(3500);
  }
  const path = `${OUT}/${STAMP}_${name}.png`;
  await page.screenshot({ path, full_page: false });
  const styles = await checkStyles(page);
  console.log(name, '=>', path, '|', JSON.stringify(styles));
  await browser.close();
  return styles;
}

(async () => {
  const r = {};
  r.light = await shoot(chromium, '默认浅色', { theme: 'light', colorScheme: 'light' });
  r.dark = await shoot(chromium, '暗黑', { theme: 'dark', colorScheme: 'dark' });
  r.auto_dark = await shoot(chromium, '系统自动-跟随暗黑', { theme: 'auto', colorScheme: 'dark', emulate: 'dark' });
  r.auto_light = await shoot(chromium, '系统自动-跟随浅色', { theme: 'auto', colorScheme: 'light', emulate: 'light' });
  r.en = await shoot(chromium, '英文原文', { theme: 'light', view: 'en', colorScheme: 'light' });
  r.online = await shoot(chromium, '线上', { url: ONLINE, theme: 'light', colorScheme: 'light' });
  r.online_api = await (async () => {
    const browser = await chromium.launch({ args: ['--no-sandbox'] });
    const page = await browser.newPage();
    await page.goto('https://a7888a7e046ffc95b.app.workbuddy.host/api/news?sharecode=YM64NRHD37', { waitUntil: 'networkidle', timeout: 120000 });
    const txt = await page.evaluate(() => document.body.innerText);
    const d = JSON.parse(txt);
    const out = {
      total: d.items.length,
      translated: d.items.filter(x => x.translated).length,
      polished_titles_present: d.items.filter(x => POLISHED.includes(x.title_zh)).length,
    };
    await browser.close();
    console.log('online API =>', JSON.stringify(out));
    return out;
  })();
  fs.writeFileSync(`${OUT}/${STAMP}_checks.json`, JSON.stringify(r, null, 2));
  console.log('\nDONE', JSON.stringify(r));
})();
