# -*- coding: utf-8 -*-
"""2026-12-11 04:00 巡检截图：本地主题七态 + 线上实测 + 样式断言。"""
import asyncio, json, os
from playwright.async_api import async_playwright

OUT = "/workspace/ai-news"
os.makedirs(OUT, exist_ok=True)
LOCAL = "http://127.0.0.1:8080/"
ONLINE = "https://a7888a7e046ffc95b.app.workbuddy.host/?sharecode=YM64NRHD37"
TAG = "0500_1211"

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
  res.viewMode = localStorage.getItem('viewMode');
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
            await page.screenshot(path=f"{OUT}/{TAG}_patrol_{label}.png", full_page=False)
            results[label] = await page.evaluate(CHECK_JS)

        # 系统自动跟随：分别模拟深色/浅色系统，验证 auto 的动态切换（需等待收敛）
        await page.evaluate("document.documentElement.setAttribute('data-theme','auto')")
        cd = await browser.new_context(color_scheme="dark", viewport={"width":1280,"height":900})
        pd = await cd.new_page(); await pd.goto(LOCAL, wait_until="domcontentloaded"); await pd.wait_for_timeout(3200)
        results["系统自动-跟随深色"] = await pd.evaluate(
            "document.documentElement.getAttribute('data-theme')")
        await pd.screenshot(path=f"{OUT}/{TAG}_patrol_系统自动_深色.png", full_page=False)
        cl = await browser.new_context(color_scheme="light", viewport={"width":1280,"height":900})
        pl = await cl.new_page(); await pl.goto(LOCAL, wait_until="domcontentloaded"); await pl.wait_for_timeout(3200)
        results["系统自动-跟随浅色"] = await pl.evaluate(
            "document.documentElement.getAttribute('data-theme')")
        await pl.screenshot(path=f"{OUT}/{TAG}_patrol_系统自动_浅色.png", full_page=False)

        # 英文原文视图
        await page.evaluate("document.documentElement.setAttribute('data-theme','light')")
        await page.evaluate("""() => {
          const b = document.querySelector('#viewToggle .seg-btn[data-mode="en"]');
          if (b) b.click();
        }""")
        await page.wait_for_timeout(900)
        await page.screenshot(path=f"{OUT}/{TAG}_patrol_英文原文.png", full_page=False)
        results["英文原文"] = await page.evaluate(CHECK_JS)

        # 移动端
        await page.set_viewport_size({"width": 390, "height": 844})
        await page.evaluate("""() => {
          const b = document.querySelector('#viewToggle .seg-btn[data-mode="zh"]');
          if (b) b.click();
        }""")
        await page.wait_for_timeout(900)
        await page.screenshot(path=f"{OUT}/{TAG}_patrol_移动端.png", full_page=False)

        # 线上
        page2 = await browser.new_page(viewport={"width": 1280, "height": 1600})
        await page2.goto(ONLINE, wait_until="networkidle", timeout=40000)
        await page2.wait_for_timeout(2800)
        await page2.screenshot(path=f"{OUT}/{TAG}_patrol_线上.png", full_page=False)
        results["线上"] = await page2.evaluate(CHECK_JS)

        await browser.close()
    print(json.dumps(results, ensure_ascii=False, indent=2))
    with open(f"{OUT}/{TAG}_patrol_checks.json", "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

asyncio.run(main())
