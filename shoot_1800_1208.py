# -*- coding: utf-8 -*-
"""2026-12-08 18:00 巡检截图：本地主题七态 + 线上实测 + 样式断言。"""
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
  res.body_bg = getComputedStyle(document.body).backgroundColor;
  return res;
}"""


async def main():
    results = {}
    async with async_playwright() as p:
        browser = await p.chromium.launch(args=["--no-sandbox"])
        page = await browser.new_page(viewport={"width": 1280, "height": 1600})

        await page.goto(LOCAL, wait_until="networkidle", timeout=30000)
        await page.wait_for_timeout(2500)
        for mode, label in [("light", "默认浅色"), ("dark", "暗黑"), ("auto", "系统自动")]:
            await page.evaluate(f"document.documentElement.setAttribute('data-theme','{mode}')")
            await page.wait_for_timeout(700)
            await page.screenshot(path=f"{OUT}/1800_1208_patrol_{label}.png", full_page=False)
            results[label] = await page.evaluate(CHECK_JS)

        # 系统自动跟随验证：auto 模式下跟随系统深色/浅色，背景色应与手动模式一致
        await page.evaluate("document.documentElement.setAttribute('data-theme','auto')")
        await page.emulate_media(color_scheme="dark")
        await page.wait_for_timeout(500)
        auto_dark_bg = await page.evaluate("getComputedStyle(document.body).backgroundColor")
        await page.emulate_media(color_scheme="light")
        await page.wait_for_timeout(500)
        auto_light_bg = await page.evaluate("getComputedStyle(document.body).backgroundColor")
        results["系统自动跟随"] = {
            "auto_dark_bg": auto_dark_bg,
            "auto_light_bg": auto_light_bg,
            "manual_dark_bg": results["暗黑"].get("body_bg"),
            "manual_light_bg": results["默认浅色"].get("body_bg"),
            "follows_dark": auto_dark_bg == results["暗黑"].get("body_bg"),
            "follows_light": auto_light_bg == results["默认浅色"].get("body_bg"),
        }

        # 英文原文视图
        await page.evaluate("document.documentElement.setAttribute('data-theme','light')")
        await page.evaluate("""() => {
          const b = document.querySelector('#viewToggle .seg-btn[data-mode="en"]');
          if (b) b.click();
        }""")
        await page.wait_for_timeout(900)
        await page.screenshot(path=f"{OUT}/1800_1208_patrol_英文原文.png", full_page=False)

        # 移动端
        await page.set_viewport_size({"width": 390, "height": 844})
        await page.evaluate("""() => {
          const b = document.querySelector('#viewToggle .seg-btn[data-mode="zh"]');
          if (b) b.click();
        }""")
        await page.wait_for_timeout(900)
        await page.screenshot(path=f"{OUT}/1800_1208_patrol_移动端.png", full_page=False)

        # 线上
        page2 = await browser.new_page(viewport={"width": 1280, "height": 1600})
        await page2.goto(ONLINE, wait_until="networkidle", timeout=40000)
        await page2.wait_for_timeout(2500)
        await page2.screenshot(path=f"{OUT}/1800_1208_patrol_线上.png", full_page=False)
        results["线上"] = await page2.evaluate(CHECK_JS)

        await browser.close()
    print(json.dumps(results, ensure_ascii=False, indent=2))
    with open(f"{OUT}/1800_1208_patrol_checks.json", "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)


asyncio.run(main())
