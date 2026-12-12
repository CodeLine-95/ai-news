# -*- coding: utf-8 -*-
"""2026-12-13 03:00 例行巡检：六视图截图 + 样式/主题/同步断言（本地 + 线上）。"""
import asyncio
from playwright.async_api import async_playwright

LOCAL = "http://127.0.0.1:8080/"
ONLINE = "https://a7888a7e046ffc95b.app.workbuddy.host/?sharecode=YM64NRHD37"
OUT = "/workspace/ai-news"
PREFIX = "0300_1213_patrol"

ASSERT_JS = """() => {
  const res = {};
  let beforeCount = 0, beforeContent = [];
  for (const sheet of document.styleSheets) {
    let rules; try { rules = sheet.cssRules; } catch (e) { continue; }
    for (const r of rules) {
      if (r.selectorText && r.selectorText.includes('.entry::before')) {
        beforeCount++;
        beforeContent.push(r.style && r.style.content);
      }
    }
  }
  res.entry_before_rules = beforeCount;
  res.entry_before_content = beforeContent;
  const metrics = document.querySelector('.metrics');
  if (metrics) {
    const cs = getComputedStyle(metrics);
    res.metrics_padding = [cs.paddingTop, cs.paddingRight, cs.paddingBottom, cs.paddingLeft];
  } else { res.metrics_padding = 'NO .metrics'; }
  const buttons = [...document.querySelectorAll('button, a.btn, .btn')];
  res.sync_buttons = buttons
    .map(b => (b.textContent || '').trim())
    .filter(t => /同步|sync|刷新|refresh/i.test(t));
  res.entry_count = document.querySelectorAll('.entry').length;
  res.theme = document.documentElement.getAttribute('data-theme');
  return res;
}"""


async def wait_ready(page):
    await page.wait_for_function("() => document.querySelectorAll('.entry').length > 3", timeout=60000)
    await page.wait_for_timeout(1500)


async def set_theme(page, t):
    await page.evaluate(f"localStorage.setItem('themeMode','{t}')")
    await page.click(f'#themeToggle .seg-btn[data-theme="{t}"]')
    await page.wait_for_timeout(1600)


async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(args=["--no-sandbox"])

        # ---------- 本地六视图 ----------
        page = await browser.new_page(viewport={"width": 1280, "height": 900})
        await page.goto(LOCAL, wait_until="networkidle", timeout=60000)
        await wait_ready(page)

        results = {}
        for key, theme in [("light", "light"), ("dark", "dark")]:
            await set_theme(page, theme)
            results[key] = await page.evaluate(ASSERT_JS)
            await page.screenshot(path=f"{OUT}/{PREFIX}_{key}.png", full_page=False)

        # auto 跟随系统：深色
        await page.emulate_media(color_scheme="dark")
        await set_theme(page, "auto")
        results["auto_dark"] = await page.evaluate(ASSERT_JS)
        await page.screenshot(path=f"{OUT}/{PREFIX}_auto_dark.png", full_page=False)

        # auto 跟随系统：浅色
        await page.emulate_media(color_scheme="light")
        await set_theme(page, "auto")
        results["auto_light"] = await page.evaluate(ASSERT_JS)
        await page.screenshot(path=f"{OUT}/{PREFIX}_auto_light.png", full_page=False)

        # 英文原文视图
        await page.emulate_media(color_scheme="light")
        await set_theme(page, "light")
        await page.click('#viewToggle .seg-btn[data-mode="en"]')
        await page.wait_for_timeout(1200)
        await page.screenshot(path=f"{OUT}/{PREFIX}_en.png", full_page=False)
        await page.click('#viewToggle .seg-btn[data-mode="zh"]')

        await page.close()

        # ---------- 线上断言 + 截图 ----------
        online = await browser.new_page(viewport={"width": 1280, "height": 900})
        await online.goto(ONLINE, wait_until="networkidle", timeout=90000)
        await wait_ready(online)
        await set_theme(online, "light")
        results["online"] = await online.evaluate(ASSERT_JS)
        await online.screenshot(path=f"{OUT}/{PREFIX}_online.png", full_page=False)

        # 移动端浅色
        await online.set_viewport_size({"width": 390, "height": 844})
        await set_theme(online, "light")
        await online.screenshot(path=f"{OUT}/{PREFIX}_mobile.png", full_page=False)
        await online.close()

        await browser.close()

        print("=== 断言结果 ===")
        for k, v in results.items():
            print(k, "::", v)

        ok = True
        for k, v in results.items():
            if v.get("entry_before_rules", 0) != 0:
                ok = False; print("FAIL entry::before in", k)
            if v.get("metrics_padding") != ["0px", "0px", "0px", "0px"]:
                ok = False; print("FAIL metrics padding in", k, v.get("metrics_padding"))
            if v.get("sync_buttons"):
                ok = False; print("FAIL sync button in", k, v.get("sync_buttons"))
        # auto 跟随系统校验
        if results["auto_dark"].get("theme") != "dark":
            ok = False; print("FAIL auto->dark", results["auto_dark"].get("theme"))
        if results["auto_light"].get("theme") != "light":
            ok = False; print("FAIL auto->light", results["auto_light"].get("theme"))
        print("ALL_ASSERTIONS_PASS:", ok)


asyncio.run(main())
