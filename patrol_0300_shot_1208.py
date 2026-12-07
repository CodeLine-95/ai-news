# -*- coding: utf-8 -*-
"""03 点例行巡检：浏览器七态断言 + 浅色/暗黑/系统自动/英文原文/线上/移动端截图。"""
import asyncio
import json
import os

from playwright.async_api import async_playwright

LOCAL = "http://127.0.0.1:8080/?sharecode=YM64NRHD37"
ONLINE = "https://a7888a7e046ffc95b.app.workbuddy.host/?sharecode=YM64NRHD37"
OUT = "/workspace/ai-news/screenshots"
PREFIX = "0300_1208_patrol"
RESULTS = {}


async def check(page, label):
    before = await page.evaluate("""() => {
      let n = 0;
      document.querySelectorAll('.entry').forEach(el => {
        const c = getComputedStyle(el, '::before');
        if (c && c.content && c.content !== 'none' && c.content !== 'normal') n++;
      });
      return n;
    }""")
    pads = await page.evaluate("""() => {
      const el = document.querySelector('.metrics');
      if (!el) return null;
      const c = getComputedStyle(el);
      return [c.paddingTop, c.paddingRight, c.paddingBottom, c.paddingLeft];
    }""")
    sync = await page.evaluate("""() => Array.from(document.querySelectorAll('button'))
      .filter(b => /同步/.test(b.textContent || '')).length""")
    theme = await page.evaluate("document.documentElement.getAttribute('data-theme')")
    active = await page.evaluate(
        "document.querySelector('#themeToggle .seg-btn.active')?.dataset.theme || 'none'"
    )
    ok = before == 0 and pads == ["0px"] * 4 and sync == 0
    print("%-10s theme=%-5s active=%-5s entry::before=%d metrics_padding=%s sync_buttons=%d %s"
          % (label, theme, active, before, pads, sync, "PASS" if ok else "FAIL"))
    RESULTS[label] = {
        "theme": theme,
        "active": active,
        "entry_before": before,
        "metrics_padding": pads,
        "sync_buttons": sync,
        "pass": ok,
    }
    assert ok, label
    return theme, active


async def shoot(browser, theme, suffix, color_scheme):
    ctx = await browser.new_context(
        viewport={"width": 1440, "height": 960},
        device_scale_factor=1,
        color_scheme=color_scheme,
    )
    page = await ctx.new_page()
    await page.add_init_script("localStorage.setItem('themeMode', %r);" % theme)
    await page.goto(LOCAL, wait_until="domcontentloaded", timeout=30000)
    await page.wait_for_timeout(2500)
    await check(page, theme)
    await page.screenshot(path=os.path.join(OUT, "%s_%s.png" % (PREFIX, suffix)))
    await ctx.close()


async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(
            executable_path="/usr/bin/chromium",
            args=["--no-sandbox", "--disable-dev-shm-usage"],
        )
        await shoot(browser, "dark", "dark", "dark")
        await shoot(browser, "light", "light", "light")

        # 系统自动：随系统明暗动态切换
        ctx = await browser.new_context(
            viewport={"width": 1440, "height": 960}, color_scheme="light"
        )
        page = await ctx.new_page()
        await page.add_init_script("localStorage.setItem('themeMode', 'auto');")
        await page.goto(LOCAL, wait_until="domcontentloaded", timeout=30000)
        await page.wait_for_timeout(2000)
        t1 = await check(page, "auto-light")
        await page.emulate_media(color_scheme="dark")
        await page.wait_for_timeout(800)
        t2 = await check(page, "auto-dark")
        assert t1[0] == "light" and t2[0] == "dark", "系统自动未跟随系统切换"
        await page.screenshot(path=os.path.join(OUT, "%s_auto_dark.png" % PREFIX))
        await ctx.close()

        # 英文原文视图
        ctx = await browser.new_context(viewport={"width": 1440, "height": 960})
        page = await ctx.new_page()
        await page.add_init_script(
            "localStorage.setItem('themeMode','light');localStorage.setItem('viewMode','en');"
        )
        await page.goto(LOCAL, wait_until="domcontentloaded", timeout=30000)
        await page.wait_for_timeout(2500)
        await check(page, "en")
        await page.screenshot(path=os.path.join(OUT, "%s_en.png" % PREFIX))
        await ctx.close()

        # 线上站点
        ctx = await browser.new_context(viewport={"width": 1440, "height": 960})
        page = await ctx.new_page()
        await page.goto(ONLINE, wait_until="domcontentloaded", timeout=30000)
        await page.wait_for_timeout(3000)
        await check(page, "online")
        await page.screenshot(path=os.path.join(OUT, "%s_online.png" % PREFIX))
        await ctx.close()

        # 移动端（线上）
        ctx = await browser.new_context(
            viewport={"width": 390, "height": 844}, device_scale_factor=2,
            is_mobile=True, has_touch=True,
        )
        page = await ctx.new_page()
        await page.goto(ONLINE, wait_until="domcontentloaded", timeout=30000)
        await page.wait_for_timeout(2500)
        await check(page, "mobile")
        await page.screenshot(path=os.path.join(OUT, "%s_mobile.png" % PREFIX))
        await ctx.close()

        await browser.close()
    with open(os.path.join(OUT, "%s_assert.json" % PREFIX), "w", encoding="utf-8") as f:
        json.dump(RESULTS, f, ensure_ascii=False, indent=2)
    print("全部浏览器断言通过，截图已生成")


if __name__ == "__main__":
    asyncio.run(main())
