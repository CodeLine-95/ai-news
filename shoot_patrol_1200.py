# -*- coding: utf-8 -*-
"""12:00 巡检：线上真实渲染环境的样式/主题断言 + 截图。"""
import asyncio
import json
import os

from playwright.async_api import async_playwright

DOMAIN = "https://a7888a7e046ffc95b.app.workbuddy.host"
SHARE = "YM64NRHD37"
URL = f"{DOMAIN}/?sharecode={SHARE}"
OUT = "/workspace/ai-news"


async def inspect(page):
    return await page.evaluate(
        """() => {
        const r = {};
        for (const sheet of document.styleSheets) {
            let rules;
            try { rules = sheet.cssRules; } catch (e) { continue; }
            for (const rule of rules) {
                if (rule.selectorText && rule.selectorText.includes('.entry::before')) {
                    r.entry_before_rules = (r.entry_before_rules || 0) + 1;
                }
            }
        }
        r.entry_before_rules = r.entry_before_rules || 0;
        const e = document.querySelector('.entry');
        r.entry_before_content = e ? getComputedStyle(e, '::before').content : '(none)';
        const m = document.querySelector('.metrics');
        if (m) {
            const cs = getComputedStyle(m);
            r.metrics_padding = [cs.paddingTop, cs.paddingRight,
                                 cs.paddingBottom, cs.paddingLeft];
            r.metrics_padding_all_zero = r.metrics_padding.every(v => parseFloat(v) === 0);
        }
        r.sync_buttons = [...document.querySelectorAll('button, a')]
            .filter(b => /同步|sync|refresh|刷新/i.test(b.textContent || ''))
            .map(b => (b.textContent || '').trim());
        r.theme_modes = [...document.querySelectorAll('#themeToggle .seg-btn')]
            .map(b => b.dataset.theme);
        r.active_theme = document.documentElement.dataset.theme;
        r.entries = document.querySelectorAll('.entry').length;
        r.title = document.title;
        return r;
        }"""
    )


async def shot(pw, name, theme=None, mode=None, color_scheme="light", viewport=None):
    browser = await pw.chromium.launch(
        executable_path="/usr/bin/chromium", args=["--no-sandbox"])
    ctx = await browser.new_context(
        viewport=viewport or {"width": 1440, "height": 1200},
        device_scale_factor=2,
        locale="zh-CN",
        color_scheme=color_scheme,
    )
    page = await ctx.new_page()
    await page.goto(URL, wait_until="networkidle", timeout=90000)
    await page.wait_for_function(
        "() => document.querySelectorAll('.entry').length > 5", timeout=60000)
    if theme:
        await page.click(f'#themeToggle button[data-theme="{theme}"]')
    if mode:
        await page.click(f'button[data-mode="{mode}"]')
    if color_scheme and theme == "auto":
        await page.emulate_media(color_scheme=color_scheme)
    await page.wait_for_timeout(1800)
    path = os.path.join(OUT, name)
    await page.screenshot(path=path, full_page=False)
    result = await inspect(page)
    result["screenshot"] = path
    print("saved:", path, json.dumps(result, ensure_ascii=False))
    await browser.close()
    return result


async def main():
    report = {}
    async with async_playwright() as pw:
        report["light"] = await shot(pw, "巡检-1200-1203_默认浅色.png", theme="light")
        report["dark"] = await shot(pw, "巡检-1200-1203_暗黑.png", theme="dark")
        report["auto_dark"] = await shot(
            pw, "巡检-1200-1203_系统自动-跟随暗黑.png", theme="auto", color_scheme="dark")
        report["en"] = await shot(pw, "巡检-1200-1203_英文原文.png", theme="light", mode="en")
        report["mobile"] = await shot(
            pw, "巡检-1200-1203_移动端.png", theme="light",
            viewport={"width": 390, "height": 844})
    os.makedirs(os.path.join(OUT, "data"), exist_ok=True)
    with open(os.path.join(OUT, "data", "frontend_check_1200.json"), "w",
              encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    print("\n=== 汇总 ===")
    print(json.dumps({
        k: {
            "entry_before_rules": v.get("entry_before_rules"),
            "entry_before_content": v.get("entry_before_content"),
            "metrics_padding_all_zero": v.get("metrics_padding_all_zero"),
            "sync_buttons": v.get("sync_buttons"),
            "theme_modes": v.get("theme_modes"),
            "active_theme": v.get("active_theme"),
            "entries": v.get("entries"),
        } for k, v in report.items()
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    asyncio.run(main())
