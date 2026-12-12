# -*- coding: utf-8 -*-
"""19:00 巡检截图与浏览器断言：本地默认浅色/暗黑/系统自动/英文原文/移动端 + 线上视图。"""
import asyncio
from playwright.async_api import async_playwright

BASE = "http://127.0.0.1:8080/"
ONLINE = "https://a7888a7e046ffc95b.app.workbuddy.host/?sharecode=YM64NRHD37"
PREFIX = "1900_1212_patrol_"


async def assertions(page, tag):
    eb = await page.evaluate("""() => {
      let n = 0, contents = [];
      const walk = (rules) => {
        for (const r of rules) {
          if (r.selectorText && /\\.entry::?before/.test(r.selectorText)) {
            n++;
            contents.push(r.style && r.style.content);
          }
          if (r.cssRules) walk(r.cssRules);
        }
      };
      for (const ss of document.styleSheets) {
        try { walk(ss.cssRules); } catch(e) {}
      }
      return {rules: n, contents};
    }""")
    metrics = await page.evaluate("""() => {
      const el = document.querySelector('.metrics');
      if (!el) return null;
      const s = getComputedStyle(el);
      return {top:s.paddingTop,right:s.paddingRight,bottom:s.paddingBottom,left:s.paddingLeft};
    }""")
    sync_btns = await page.locator("button:has-text('同步'), button:has-text('刷新数据')").count()
    theme = await page.evaluate("() => document.documentElement.getAttribute('data-theme')")
    total = await page.locator(".entry").count()
    print(f"[{tag}] entry::before规则={eb['rules']}(content={eb['contents']}) metrics={metrics} 同步按钮={sync_btns} 主题={theme} 条目={total}")
    return eb, metrics, theme, total


async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True, executable_path="/usr/bin/chromium",
                                          args=["--no-sandbox"])

        # ---- 本地：默认浅色 / 暗黑 / 系统自动 / 英文原文 ----
        ctx = await browser.new_context(viewport={"width": 1440, "height": 1000})
        page = await ctx.new_page()
        await page.goto(BASE, wait_until="networkidle")

        # 默认浅色
        await page.evaluate("localStorage.setItem('themeMode','light')")
        await page.reload(wait_until="networkidle")
        await page.wait_for_timeout(1200)
        await assertions(page, "本地-默认浅色")
        await page.screenshot(path=PREFIX + "默认浅色.png")

        # 暗黑
        await page.click("#themeToggle .seg-btn[data-theme='dark']")
        await page.wait_for_timeout(600)
        await assertions(page, "本地-暗黑")
        await page.screenshot(path=PREFIX + "暗黑.png")

        # 系统自动-跟随深色
        await page.emulate_media(color_scheme="dark")
        await page.click("#themeToggle .seg-btn[data-theme='auto']")
        await page.wait_for_timeout(3000)
        await assertions(page, "本地-系统自动(深色系统)")
        await page.screenshot(path=PREFIX + "系统自动-跟随深色.png")

        # 系统自动-跟随浅色
        await page.emulate_media(color_scheme="light")
        await page.wait_for_timeout(3000)
        await assertions(page, "本地-系统自动(浅色系统)")
        await page.screenshot(path=PREFIX + "系统自动-跟随浅色.png")

        # 英文原文
        await page.click("#viewToggle .seg-btn[data-mode='en']")
        await page.wait_for_timeout(800)
        en_visible = await page.locator(".entry-title.en").count()
        print("[本地-英文原文] 英文标题元素数:", en_visible)
        await page.screenshot(path=PREFIX + "英文原文.png")
        await ctx.close()

        # ---- 移动端 ----
        ctx2 = await browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2)
        page2 = await ctx2.new_page()
        await page2.goto(BASE, wait_until="networkidle")
        await page2.wait_for_timeout(1200)
        await assertions(page2, "本地-移动端")
        await page2.screenshot(path=PREFIX + "移动端.png")
        await ctx2.close()

        # ---- 线上 ----
        ctx3 = await browser.new_context(viewport={"width": 1440, "height": 1000})
        page3 = await ctx3.new_page()
        await page3.goto(ONLINE, wait_until="networkidle", timeout=60000)
        await page3.wait_for_timeout(2000)
        await assertions(page3, "线上")
        await page3.screenshot(path=PREFIX + "线上.png")
        await ctx3.close()

        await browser.close()
        print("截图完成，前缀:", PREFIX)


if __name__ == "__main__":
    asyncio.run(main())
