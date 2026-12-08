# -*- coding: utf-8 -*-
"""2026-12-08 17:00 巡检截图：本地主题七态 + 线上实测 + 样式断言。"""
import asyncio, json, os
from playwright.async_api import async_playwright

OUT = "/workspace/ai-news"
os.makedirs(OUT, exist_ok=True)
LOCAL = "http://127.0.0.1:8080/"
ONLINE = "https://a7888a7e046ffc95b.app.workbuddy.host/?sharecode=YM64NRHD37"

CHECK_JS = """() => {
  const res = {};
  let before = 0;
  for (const s of document.styleSheets) {
    let rules; try { rules = s.cssRules; } catch(e) { continue; }
    for (const r of rules) if (r.selectorText && r.selectorText.includes('.entry::before')) before++;
  }
  res.entry_before_rules = before;
  const e = document.querySelector('.entry');
  res.entry_before_content = e ? getComputedStyle(e, '::before').content : '(none)';
  const m = document.querySelector('.metrics');
  if (m) { const cs = getComputedStyle(m);
    res.metrics_padding = [cs.paddingTop,cs.paddingRight,cs.paddingBottom,cs.paddingLeft];
    res.metrics_all_zero = res.metrics_padding.every(v => parseFloat(v) === 0); }
  res.entries = document.querySelectorAll('.entry').length;
  res.sync_buttons = Array.from(document.querySelectorAll('button')).filter(b =>
    /同步|sync|refresh|刷新/i.test(b.textContent)).length;
  res.theme = document.documentElement.getAttribute('data-theme');
  return res;
}"""

async def main():
    results = {}
    async with async_playwright() as p:
        browser = await p.chromium.launch(args=["--no-sandbox"])
        page = await browser.new_page(viewport={"width": 1280, "height": 1600})

        await page.goto(LOCAL, wait_until="networkidle", timeout=30000)
        await page.wait_for_timeout(2500)
        for mode, label in [("light","默认浅色"),("dark","暗黑"),("auto","系统自动")]:
            await page.evaluate(f"document.documentElement.setAttribute('data-theme','{mode}')")
            await page.wait_for_timeout(700)
            await page.screenshot(path=f"{OUT}/1700_1208_patrol_{label}.png", full_page=False)
            results[label] = await page.evaluate(CHECK_JS)

        # 英文原文视图
        await page.evaluate("document.documentElement.setAttribute('data-theme','light')")
        await page.evaluate("""() => {
          const b = document.querySelector('#viewToggle .seg-btn[data-mode="en"]');
          if (b) b.click();
        }""")
        await page.wait_for_timeout(900)
        await page.screenshot(path=f"{OUT}/1700_1208_patrol_英文原文.png", full_page=False)

        # 移动端
        await page.set_viewport_size({"width": 390, "height": 844})
        await page.evaluate("""() => {
          const b = document.querySelector('#viewToggle .seg-btn[data-mode="zh"]');
          if (b) b.click();
        }""")
        await page.wait_for_timeout(900)
        await page.screenshot(path=f"{OUT}/1700_1208_patrol_移动端.png", full_page=False)

        # 线上
        page2 = await browser.new_page(viewport={"width": 1280, "height": 1600})
        await page2.goto(ONLINE, wait_until="networkidle", timeout=40000)
        await page2.wait_for_timeout(2500)
        await page2.screenshot(path=f"{OUT}/1700_1208_patrol_线上.png", full_page=False)
        results["线上"] = await page2.evaluate(CHECK_JS)

        await browser.close()
    print(json.dumps(results, ensure_ascii=False, indent=2))
    with open(f"{OUT}/1700_1208_patrol_checks.json", "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

asyncio.run(main())
