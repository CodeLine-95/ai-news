# -*- coding: utf-8 -*-
"""2026-12-08 10:00 巡检：七态浏览器断言 + 截图。"""
import asyncio
from playwright.async_api import async_playwright

URL = "http://127.0.0.1:8080/"
ONLINE = "https://a7888a7e046ffc95b.app.workbuddy.host/?sharecode=YM64NRHD37"
OUT = "/workspace/ai-news"
PREFIX = "1000_1208_patrol"

results = {}


async def check(page, label):
    r = await page.evaluate("""() => {
      const q = s => document.querySelectorAll(s).length;
      const metrics = document.querySelector('.metrics');
      const cs = metrics ? getComputedStyle(metrics) : null;
      const pad = cs ? [cs.paddingTop,cs.paddingRight,cs.paddingBottom,cs.paddingLeft] : [];
      return {
        theme: document.documentElement.getAttribute('data-theme'),
        entries: q('.entry'),
        entryBefore: q('.entry::before'),
        metricsPad: pad,
        syncBtns: q('[class*=sync], [id*=sync], button') && [...document.querySelectorAll('button,[class*=sync]')]
          .filter(b => /同步|sync/i.test((b.textContent||'')+' '+(b.className||''))).length,
        enView: q('[data-mode=en]')
      };
    }""")
    results[label] = r
    print(label, r)
    return r


async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])

        # 1) 默认浅色
        ctx = await browser.new_context(viewport={"width": 1440, "height": 900}, color_scheme="light")
        page = await ctx.new_page()
        await page.goto(URL, wait_until="networkidle")
        await page.wait_for_timeout(1800)
        await check(page, "默认浅色")
        await page.screenshot(path=f"{OUT}/{PREFIX}_默认浅色.png", full_page=False)

        # 2) 暗黑
        await page.click('#themeToggle .seg-btn[data-theme="dark"]')
        await page.wait_for_timeout(900)
        await check(page, "暗黑")
        await page.screenshot(path=f"{OUT}/{PREFIX}_暗黑.png", full_page=False)

        # 3) 系统自动（跟随浅色）
        await page.click('#themeToggle .seg-btn[data-theme="auto"]')
        await page.wait_for_timeout(900)
        await check(page, "系统自动-浅")
        await page.screenshot(path=f"{OUT}/{PREFIX}_系统自动-跟随浅色.png", full_page=False)

        # 4) 英文原文视图
        await page.click('#themeToggle .seg-btn[data-theme="light"]')
        await page.click('#viewToggle .seg-btn[data-mode="en"]')
        await page.wait_for_timeout(900)
        await check(page, "英文原文")
        await page.screenshot(path=f"{OUT}/{PREFIX}_英文原文.png", full_page=False)
        await ctx.close()

        # 5) 系统自动跟随暗黑
        ctx2 = await browser.new_context(viewport={"width": 1440, "height": 900}, color_scheme="dark")
        page2 = await ctx2.new_page()
        await page2.goto(URL, wait_until="networkidle")
        await page2.wait_for_timeout(1500)
        await page2.click('#themeToggle .seg-btn[data-theme="auto"]')
        await page2.wait_for_timeout(900)
        await check(page2, "系统自动-深")
        await page2.screenshot(path=f"{OUT}/{PREFIX}_系统自动-跟随暗黑.png", full_page=False)
        await ctx2.close()

        # 6) 移动端
        ctx3 = await browser.new_context(viewport={"width": 390, "height": 844}, color_scheme="light")
        page3 = await ctx3.new_page()
        await page3.goto(URL, wait_until="networkidle")
        await page3.wait_for_timeout(1500)
        await check(page3, "移动端")
        await page3.screenshot(path=f"{OUT}/{PREFIX}_移动端.png", full_page=False)
        await ctx3.close()

        # 7) 线上
        ctx4 = await browser.new_context(viewport={"width": 1440, "height": 900}, color_scheme="light")
        page4 = await ctx4.new_page()
        await page4.goto(ONLINE, wait_until="networkidle")
        await page4.wait_for_timeout(2000)
        await check(page4, "线上")
        await page4.screenshot(path=f"{OUT}/{PREFIX}_线上.png", full_page=False)
        await ctx4.close()

        await browser.close()

    # 断言
    ok = True
    for label, r in results.items():
        if r["entryBefore"] != 0:
            print(f"[FAIL] {label} entry::before 非 0"); ok = False
        if any(p != "0px" for p in r["metricsPad"]):
            print(f"[FAIL] {label} metrics padding 非全 0: {r['metricsPad']}"); ok = False
        if r["syncBtns"] != 0:
            print(f"[FAIL] {label} 存在同步按钮"); ok = False
    print("ASSERTIONS:", "ALL PASS" if ok else "FAILED")


asyncio.run(main())
