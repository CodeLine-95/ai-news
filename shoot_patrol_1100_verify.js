const { chromium } = require('/root/.nvm/versions/node/v22.13.1/lib/node_modules/playwright');

const LOCAL = 'http://127.0.0.1:8080/?sharecode=YM64NRHD37';
const ONLINE = 'https://a7888a7e046ffc95b.app.workbuddy.host/?sharecode=YM64NRHD37';
const OUT = '/workspace/ai-news/screenshots';
const STAMP = 'deliverable_1100_1210';

async function probe(page) {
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
    res.entry_before_content = entry ? getComputedStyle(entry, '::before').content : '(none)';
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
    res.data_mode = document.documentElement.getAttribute('data-mode');
    res.bg = getComputedStyle(document.body).backgroundColor;
    res.polished = [
      'Magic 从前沿模型转向 AI 对齐研究',
      'Carl Pei：Nothing 不甘只做 AI 可穿戴领域的挑战者',
      '融资进展滞后，Nscale 缩减 Monarch AI 园区建设规模',
      '深入生产环境 AI 智能体：状态、控制循环与运行时架构',
    ].filter(t => document.body.innerText.includes(t)).length;
    return res;
  });
}

async function shoot(label, url, opts, outName) {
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
  await page.waitForTimeout(2000);
  if (opts.theme) {
    await page.click(`#themeToggle button[data-theme="${opts.theme}"]`).catch(() => {});
    await page.waitForTimeout(1000);
  }
  if (opts.mode) {
    await page.click(`#viewToggle button[data-mode="${opts.mode}"]`).catch(() => {});
    await page.waitForTimeout(1200);
  }
  if (opts.emulate) {
    await page.emulateMedia({ colorScheme: opts.emulate });
    await page.waitForTimeout(3000);
  }
  const path = `${OUT}/${STAMP}_${outName}.png`;
  await page.screenshot({ path, full_page: false });
  const r = await probe(page);
  console.log(label, '=>', path, '|', JSON.stringify(r));
  await browser.close();
  return r;
}

(async () => {
  const r = {};
  r.light = await shoot('light', LOCAL, { theme: 'light', colorScheme: 'light' }, '默认浅色');
  r.dark = await shoot('dark', LOCAL, { theme: 'dark', colorScheme: 'dark' }, '暗黑');
  r.autoDark = await shoot('auto-dark', LOCAL, { theme: 'auto', colorScheme: 'light', emulate: 'dark' }, '系统自动-跟随暗黑');
  r.autoLight = await shoot('auto-light', LOCAL, { theme: 'auto', colorScheme: 'dark', emulate: 'light' }, '系统自动-跟随浅色');
  r.en = await shoot('en', LOCAL, { theme: 'light', mode: 'en', colorScheme: 'light' }, '英文原文');
  try { r.online = await shoot('online', ONLINE, { theme: 'light', colorScheme: 'light' }, '线上'); }
  catch (e) { r.online = { error: String(e).slice(0, 300) }; }
  const summary = {
    entry_before_rules: Object.values(r).every(x => x.entry_before_rules === 0),
    entry_before_content_none: Object.values(r).every(x => String(x.entry_before_content).includes('none')),
    metrics_padding_all_zero: Object.values(r).every(x => x.metrics_padding_all_zero === true),
    sync_buttons: [...new Set(Object.values(r).flatMap(x => x.sync_buttons || []))],
    auto_follow_dark: r.autoDark.data_theme,
    auto_follow_light: r.autoLight.data_theme,
    polished_local: r.light.polished,
    polished_online: r.online.polished,
  };
  console.log('\nSUMMARY', JSON.stringify(summary));
})();
