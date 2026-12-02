# -*- coding: utf-8 -*-
"""01:00 例行巡检截图 + 样式实测：本地站点与线上域名。

校验：.entry::before=0、.metrics padding 四向 0、无手动同步按钮、
浅色/暗黑/系统自动三主题在线可用，并输出线上截图。
"""
import asyncio
import json
import os

from playwright.async_api import async_playwright

LOCAL = "http://127.0.0.1:8080/?sharecode=YM64NRHD37"
ONLINE = "https://a7888a7e046ffc95b.app.workbuddy.host/?sharecode=YM64NRHD37"
OUT = "/workspace/ai-news/screenshots"
os.makedirs(OUT, exist_ok=True)
STAMP = "0100patrol1203"

CHECK = """() => {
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
        res.metrics_padding = { top: cs.paddingTop, right: cs.paddingRight,
            bottom: cs.paddingBottom, left: cs.paddingLeft };
        res.metrics_padding_all_zero = ['top','right','bottom','left']
            .map(k => parseFloat(res.metrics_padding[k]) === 0).every(Boolean);
    }
    res.entries = document.querySelectorAll('.entry').length;
    res.sync_buttons = Array.from(document.querySelectorAll('button'))
        .filter(b => /同步|sync|refresh|刷新/i.test(b.textContent)).length;
    res.theme = document.documentElement.getAttribute('data-theme');
    res.theme_controls = Array.from(document.querySelectorAll('[data-theme-set]')).map(e => e.getAttribute('data-theme-set'));
    return res;
}"""


async def shoot(page, theme, name):
    await page.evaluate("t => document.documentElement.setAttribute('data-theme', t)", theme)
    await page.wait_for_timeout(900)
    await page.screenshot(path=os.path.join(OUT, name), full_page=False)
    return await page.evaluate(CHECK)


async def main():
    result = {}
    async with async_playwright() as p:
        browser = await p.chromium.launch(args=["--no-sandbox"])

        page = await browser.new_page(viewport={"width": 1440, "height": 1700}, device_scale_factor=2)
        await page.goto(LOCAL, wait_until="networkidle", timeout=30000)
        await page.wait_for_function("() => document.querySelectorAll('.entry').length > 3", timeout=30000)
        await page.wait_for_timeout(2000)
        result["local_light"] = await shoot(page, "light", f"deliverable_{STAMP}_light.png")
        result["local_dark"] = await shoot(page, "dark", f"deliverable_{STAMP}_dark.png")
        result["local_auto"] = await shoot(page, "auto", f"deliverable_{STAMP}_auto.png")
        await page.close()

        page2 = await browser.new_page(viewport={"width": 1440, "height": 1700}, device_scale_factor=2)
        await page2.goto(ONLINE, wait_until="networkidle", timeout=60000)
        await page2.wait_for_function("() => document.querySelectorAll('.entry').length > 3", timeout=60000)
        await page2.wait_for_timeout(2500)
        result["online"] = await page2.evaluate(CHECK)
        result["online_theme_dark"] = await shoot(page2, "dark", f"deliverable_{STAMP}_online.png")
        await browser.close()

    print(json.dumps(result, ensure_ascii=False, indent=2))
    with open(os.path.join(OUT, f"result_{STAMP}.json"), "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)


asyncio.run(main())
