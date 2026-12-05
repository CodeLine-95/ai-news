# -*- coding: utf-8 -*-
"""例行巡检(2026-12-06 00:00)截图：本地站点浅色/暗黑/英文原文三视图 + 样式断言。"""
import asyncio
import json
import os

from playwright.async_api import async_playwright

URL = "http://127.0.0.1:8080/"
OUT = "/workspace/ai-news/screenshots"
os.makedirs(OUT, exist_ok=True)


async def style_check(page):
    return await page.evaluate(
        """() => {
        const res = {};
        let beforeCount = 0;
        for (const sheet of document.styleSheets) {
            let rules;
            try { rules = sheet.cssRules; } catch (e) { continue; }
            for (const r of rules) {
                if (r.selectorText && r.selectorText.includes('.entry::before')) beforeCount++;
            }
        }
        res.entry_before_rules = beforeCount;
        const entry = document.querySelector('.entry');
        res.entry_before_content = entry ? getComputedStyle(entry, '::before').content : '(no .entry)';
        const m = document.querySelector('.metrics');
        if (m) {
            const cs = getComputedStyle(m);
            res.metrics_padding = [cs.paddingTop, cs.paddingRight, cs.paddingBottom, cs.paddingLeft];
            res.metrics_padding_all_zero = res.metrics_padding.every(v => parseFloat(v) === 0);
        }
        res.entries = document.querySelectorAll('.entry').length;
        res.sync_buttons = Array.from(document.querySelectorAll('button'))
            .filter(b => /同步|sync|refresh|刷新/i.test(b.textContent)).length;
        res.theme = document.documentElement.getAttribute('data-theme');
        return res;
    }"""
    )


async def main():
    results = {}
    async with async_playwright() as p:
        browser = await p.chromium.launch(args=["--no-sandbox"])
        page = await browser.new_page(viewport={"width": 1280, "height": 1600})
        await page.goto(URL, wait_until="networkidle", timeout=30000)
        await page.wait_for_timeout(2500)

        # 默认浅色
        await page.click('#themeToggle [data-theme="light"]')
        await page.wait_for_timeout(600)
        await page.screenshot(path=os.path.join(OUT, "巡检截图-0000-默认浅色.png"), full_page=False)
        results["light"] = await style_check(page)

        # 暗黑
        await page.click('#themeToggle [data-theme="dark"]')
        await page.wait_for_timeout(600)
        await page.screenshot(path=os.path.join(OUT, "巡检截图-0000-暗黑.png"), full_page=False)
        results["dark"] = await style_check(page)

        # 系统自动（模拟系统深色）
        await page.click('#themeToggle [data-theme="auto"]')
        await page.emulate_media(color_scheme="dark")
        await page.wait_for_timeout(600)
        await page.screenshot(path=os.path.join(OUT, "巡检截图-0000-系统自动深色.png"), full_page=False)
        results["auto_dark"] = await style_check(page)

        # 英文原文视图（中文译文对照）
        await page.emulate_media(color_scheme="light")
        await page.click('#viewToggle [data-mode="en"]')
        await page.wait_for_timeout(600)
        await page.screenshot(path=os.path.join(OUT, "巡检截图-0000-英文原文.png"), full_page=False)
        results["en_view"] = await style_check(page)

        await browser.close()

    print(json.dumps(results, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    asyncio.run(main())
