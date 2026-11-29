# -*- coding: utf-8 -*-
"""20:00 例行巡检交付截图 + 六态实测（浅色/暗黑/系统自动暗/系统自动亮/英文/线上）。"""
import asyncio
import json
import os
from playwright.async_api import async_playwright

LOCAL = "http://127.0.0.1:8080/?sharecode=YM64NRHD37"
ONLINE = "https://a7888a7e046ffc95b.app.workbuddy.host/?sharecode=YM64NRHD37"
OUT = "/workspace/ai-news/screenshots"
PREFIX = "deliverable_2000_patrol"
os.makedirs(OUT, exist_ok=True)


async def set_theme(page, theme):
    await page.evaluate("t => document.documentElement.setAttribute('data-theme', t)", theme)
    await page.wait_for_timeout(700)


async def main():
    result = {"time": "2026-11-29 20:00", "url": ONLINE}
    async with async_playwright() as p:
        browser = await p.chromium.launch(args=["--no-sandbox"])

        # --- 系统自动 + 系统暗色 ---
        ctx_d = await browser.new_context(viewport={"width": 1440, "height": 1000}, color_scheme="dark")
        pg = await ctx_d.new_page()
        await pg.goto(LOCAL, wait_until="networkidle", timeout=40000)
        await pg.wait_for_timeout(1500)
        # 用真实按钮点击切到「系统」，验证跟随系统
        await pg.evaluate("""() => {
            const b = document.querySelector('#themeToggle .seg-btn[data-theme="auto"]');
            if (b) b.click();
        }""")
        await pg.wait_for_timeout(700)
        await pg.screenshot(path=f"{OUT}/{PREFIX}_auto_dark.png")
        result["auto_follows_dark"] = await pg.evaluate(
            "() => document.documentElement.getAttribute('data-theme')") == "dark"
        await ctx_d.close()

        # --- 系统自动 + 系统亮色 ---
        ctx_l = await browser.new_context(viewport={"width": 1440, "height": 1000}, color_scheme="light")
        pg = await ctx_l.new_page()
        await pg.goto(LOCAL, wait_until="networkidle", timeout=40000)
        await pg.wait_for_timeout(1500)
        await pg.evaluate("""() => {
            const b = document.querySelector('#themeToggle .seg-btn[data-theme="auto"]');
            if (b) b.click();
        }""")
        await pg.wait_for_timeout(700)
        await pg.screenshot(path=f"{OUT}/{PREFIX}_auto_light.png")
        result["auto_follows_light"] = await pg.evaluate(
            "() => document.documentElement.getAttribute('data-theme')") == "light"

        # --- 手动浅色/暗黑 ---
        await set_theme(pg, "light")
        await pg.screenshot(path=f"{OUT}/{PREFIX}_light.png")
        result["light_bg"] = await pg.evaluate("getComputedStyle(document.body).backgroundColor")
        await set_theme(pg, "dark")
        await pg.screenshot(path=f"{OUT}/{PREFIX}_dark.png")
        result["dark_bg"] = await pg.evaluate("getComputedStyle(document.body).backgroundColor")

        # --- 样式与交互断言 ---
        checks = await pg.evaluate("""() => {
            const entry = document.querySelector('.entry');
            const before = entry ? getComputedStyle(entry, '::before').content : 'no-entry';
            const ms = document.querySelector('.metrics');
            const cs = ms ? getComputedStyle(ms) : null;
            const pads = cs ? [cs.paddingTop,cs.paddingRight,cs.paddingBottom,cs.paddingLeft] : [];
            const syncBtns = [...document.querySelectorAll('button,a,[role=button]')]
              .filter(b => /同步|sync|refresh|刷新/i.test((b.textContent||'')+(b.getAttribute('aria-label')||''))).length;
            const themeModes = [...new Set([...document.querySelectorAll('[data-theme].seg-btn')]
              .map(b => b.getAttribute('data-theme')))];
            return {
              entryBeforeContent: before,
              metricsPadding: pads,
              syncBtns: syncBtns,
              themeModes: themeModes,
              entries: document.querySelectorAll('.entry').length
            };
        }""")
        result.update({
            "entry_before_content": checks["entryBeforeContent"],
            "entry_before_all_zero": checks["entryBeforeContent"] in ("none", "normal", "no-entry"),
            "metrics_padding_all_zero": all(x in ("0px", "0") for x in checks["metricsPadding"]),
            "no_sync_button": checks["syncBtns"] == 0,
            "theme_modes": checks["themeModes"],
            "local_entries": checks["entries"],
        })

        # --- 英文原文视图 ---
        await set_theme(pg, "light")
        await pg.evaluate("""() => {
            const b = document.querySelector('#viewToggle .seg-btn[data-mode="en"]');
            if (b) b.click();
        }""")
        await pg.wait_for_timeout(900)
        await pg.screenshot(path=f"{OUT}/{PREFIX}_en.png")
        await ctx_l.close()

        # --- 线上域名(浅色) ---
        ctx_o = await browser.new_context(viewport={"width": 1440, "height": 1000}, color_scheme="light")
        po = await ctx_o.new_page()
        await po.goto(ONLINE, wait_until="networkidle", timeout=45000)
        await po.wait_for_timeout(2000)
        await po.evaluate("document.documentElement.setAttribute('data-theme','light')")
        await po.wait_for_timeout(700)
        await po.screenshot(path=f"{OUT}/{PREFIX}_online.png")
        result["online_entries"] = await po.evaluate("document.querySelectorAll('.entry').length")
        result["online_metric"] = await po.evaluate("() => (document.querySelector('.metric-num')||{}).textContent")
        await ctx_o.close()
        await browser.close()

    result["shots"] = {
        "light": f"{OUT}/{PREFIX}_light.png",
        "dark": f"{OUT}/{PREFIX}_dark.png",
        "auto_dark": f"{OUT}/{PREFIX}_auto_dark.png",
        "auto_light": f"{OUT}/{PREFIX}_auto_light.png",
        "en": f"{OUT}/{PREFIX}_en.png",
        "online": f"{OUT}/{PREFIX}_online.png",
    }
    with open(f"{OUT}/{PREFIX}_assert.json", "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    print(json.dumps(result, ensure_ascii=False, indent=2))


asyncio.run(main())
