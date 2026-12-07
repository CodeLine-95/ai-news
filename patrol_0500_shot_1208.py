"""0500 例行巡检：主题/样式断言 + 全模式截图（本地 + 线上）。"""
import asyncio
import json
import os

from playwright.async_api import async_playwright

BASE = os.path.dirname(os.path.abspath(__file__))
LOCAL = "http://127.0.0.1:8080/"
ONLINE = "https://a7888a7e046ffc95b.app.workbuddy.host/?sharecode=YM64NRHD37"
PREFIX = "0500_1208_patrol"

# (tag, url, viewport, theme, view, prefers-color-scheme)
CASES = [
    ("default-light", LOCAL, {"width": 1440, "height": 950}, "light", "zh", "light"),
    ("dark", LOCAL, {"width": 1440, "height": 950}, "dark", "zh", "dark"),
    ("auto-light", LOCAL, {"width": 1440, "height": 950}, "auto", "zh", "light"),
    ("auto-dark", LOCAL, {"width": 1440, "height": 950}, "auto", "zh", "dark"),
    ("en", LOCAL, {"width": 1440, "height": 950}, "light", "en", "light"),
    ("mobile", LOCAL, {"width": 390, "height": 844}, "auto", "zh", "dark"),
    ("online", ONLINE, {"width": 1440, "height": 950}, "auto", "zh", "light"),
]


async def assert_page(page):
    return await page.evaluate(
        """() => {
      const rules = [];
      for (const sheet of document.styleSheets) {
        let cssRules;
        try { cssRules = sheet.cssRules; } catch (e) { continue; }
        for (const r of cssRules) {
          if (r.selectorText && r.selectorText.includes('.entry::before')) rules.push(r.selectorText);
        }
      }
      const m = document.querySelector('.metrics');
      const cs = m ? getComputedStyle(m) : null;
      const padding = cs ? [cs.paddingTop, cs.paddingRight, cs.paddingBottom, cs.paddingLeft] : [];
      const total = (document.getElementById('statTotal')?.textContent || '').trim();
      const activeBtn = document.querySelector('.theme-btn.active')?.dataset.theme
        || document.querySelector('[data-theme-btn].active')?.dataset.theme || '';
      return {
        theme: document.documentElement.getAttribute('data-theme'),
        active: activeBtn,
        entry_before: rules.length,
        metrics_padding: padding,
        sync_buttons: document.querySelectorAll('[id*=sync], [class*=sync] button').length,
        total: total,
        pass: rules.length === 0 && padding.every(v => v === '0px') && !!total && total !== '0'
      };
    }"""
    )


async def main():
    result = {}
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        for tag, url, viewport, theme, view, prefers in CASES:
            ctx = await browser.new_context(viewport=viewport)
            await ctx.add_init_script(
                "localStorage.setItem('themeMode','%s');localStorage.setItem('viewMode','%s');"
                % (theme, view)
            )
            page = await ctx.new_page()
            await page.emulate_media(color_scheme=prefers)
            try:
                await page.goto(url, wait_until="domcontentloaded", timeout=45000)
                await page.wait_for_function(
                    "() => { const e=document.getElementById('statTotal');"
                    " return e && e.textContent.trim() && e.textContent.trim()!=='0'; }",
                    timeout=30000,
                )
            except Exception as e:
                print("warn", tag, repr(e))
            await page.wait_for_timeout(2200)
            checks = await assert_page(page)
            result[tag] = checks
            shot = os.path.join(BASE, "%s_%s.png" % (PREFIX, tag))
            await page.screenshot(path=shot, full_page=False)
            print(tag, json.dumps(checks, ensure_ascii=False), "->", os.path.basename(shot), flush=True)
            await ctx.close()
        await browser.close()
    with open(os.path.join(BASE, "%s_checks.json" % PREFIX), "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    print("ALL_PASS", all(v["pass"] for v in result.values()))


asyncio.run(main())
