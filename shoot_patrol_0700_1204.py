# -*- coding: utf-8 -*-
"""07:00 例行巡检截图 + 线上样式/主题校验。"""
import asyncio
import json
from playwright.async_api import async_playwright

URL = "https://a7888a7e046ffc95b.app.workbuddy.host/?sharecode=YM64NRHD37"
OUT = "/workspace/ai-news"

SHOTS = [
    ("巡检-0700-1204-默认浅色.png", "light", "zh", None),
    ("巡检-0700-1204-暗黑.png", "dark", "zh", None),
    ("巡检-0700-1204-系统自动.png", "auto", "zh", "light"),
    ("巡检-0700-1204-英文原文视图.png", "light", "en", None),
]

CHECK_JS = """() => {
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
  const m = document.querySelector('.metrics');
  if (m) {
    const cs = getComputedStyle(m);
    res.metrics_padding = [cs.paddingTop, cs.paddingRight, cs.paddingBottom, cs.paddingLeft];
    res.metrics_padding_all_zero = res.metrics_padding.every(v => parseFloat(v) === 0);
  }
  res.sync_buttons = Array.from(document.querySelectorAll('button, a')).filter(
    b => /同步|sync/i.test((b.textContent || '') + ' ' + (b.title || ''))
  ).length;
  res.theme = document.documentElement.getAttribute('data-theme');
  const seg = document.querySelectorAll('.seg-btn');
  res.theme_options = Array.from(seg).map(x => x.textContent.trim()).filter(t => /暗|浅|自动|黑|亮/.test(t));
  return res;
}"""

async def main():
    checks = {}
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        for fname, theme, view, prefers in SHOTS:
            ctx = await browser.new_context(viewport={"width": 1280, "height": 900})
            page = await ctx.new_page()
            if prefers:
                await page.emulate_media(color_scheme=prefers)
            await page.add_init_script(
                f"localStorage.setItem('themeMode','{theme}');"
                f"localStorage.setItem('viewMode','{view}');"
            )
            try:
                await page.goto(URL, wait_until="domcontentloaded", timeout=30000)
                await page.wait_for_function(
                    "() => { const e=document.getElementById('statTotal');"
                    " return e && e.textContent.trim()!=='0' && e.textContent.trim()!==''; }",
                    timeout=20000)
            except Exception as e:
                print("warn:", fname, repr(e))
            await page.wait_for_timeout(2500)
            try:
                total = await page.eval_on_selector("#statTotal", "el=>el.textContent.trim()")
            except Exception:
                total = "?"
            checks[theme] = await page.evaluate(CHECK_JS)
            await page.screenshot(path=f"{OUT}/{fname}", full_page=False)
            print(f"{fname}: total={total} view={view} theme={theme}")
            await ctx.close()
        await browser.close()
    print("CHECKS", json.dumps(checks, ensure_ascii=False))

asyncio.run(main())
