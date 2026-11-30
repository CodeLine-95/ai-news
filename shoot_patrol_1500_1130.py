import asyncio
import json
import os

from playwright.async_api import async_playwright

URL = "http://127.0.0.1:8080"
OUT = "/workspace/ai-news/screenshots"
os.makedirs(OUT, exist_ok=True)


async def check_styles(page):
    return await page.evaluate("""() => {
        const res = {};
        let beforeCount = 0;
        for (const sheet of document.styleSheets) {
            let rules;
            try { rules = sheet.cssRules; } catch (e) { continue; }
            for (const rule of rules) {
                if (rule.selectorText && rule.selectorText.includes('.entry::before')) beforeCount++;
            }
        }
        res.entry_before_rules = beforeCount;
        const entry = document.querySelector('.entry');
        res.entry_before_content = entry ? getComputedStyle(entry, '::before').content : '(no .entry)';
        const m = document.querySelector('.metrics');
        if (m) {
            const cs = getComputedStyle(m);
            res.metrics_padding_all_zero = [cs.paddingTop, cs.paddingRight, cs.paddingBottom, cs.paddingLeft].every(v => parseFloat(v) === 0);
        } else { res.metrics_padding_all_zero = 'no .metrics'; }
        const btns = Array.from(document.querySelectorAll('button, a'));
        res.sync_buttons = btns.filter(b => /同步|sync|refresh|刷新/i.test(b.textContent || '')).map(b => (b.textContent||'').trim());
        res.entries = document.querySelectorAll('.entry').length;
        res.theme = document.documentElement.getAttribute('data-theme');
        return res;
    }""")


async def shoot(pw, name, color_scheme="light", theme=None, mode=None):
    browser = await pw.chromium.launch(args=["--no-sandbox"])
    ctx = await browser.new_context(
        viewport={"width": 1440, "height": 1000},
        device_scale_factor=2,
        locale="zh-CN",
        color_scheme=color_scheme,
    )
    page = await ctx.new_page()
    await page.goto(URL, wait_until="networkidle", timeout=90000)
    await page.wait_for_function("() => document.querySelectorAll('.entry').length > 3", timeout=60000)
    await page.wait_for_timeout(1800)
    if theme:
        await page.click(f'#themeToggle button[data-theme="{theme}"]')
        await page.wait_for_timeout(900)
    if mode:
        await page.click(f'#viewToggle button[data-mode="{mode}"]')
        await page.wait_for_timeout(900)
    path = os.path.join(OUT, name)
    await page.screenshot(path=path, full_page=False)
    styles = await check_styles(page)
    print("saved:", path)
    print("  styles:", json.dumps(styles, ensure_ascii=False))
    await browser.close()
    return styles


async def main():
    results = {}
    async with async_playwright() as pw:
        results["light"] = await shoot(pw, "巡检-1500-默认浅色.png", color_scheme="light")
        results["dark"] = await shoot(pw, "巡检-1500-暗黑.png", color_scheme="dark", theme="dark")
        results["auto_light"] = await shoot(pw, "巡检-1500-系统自动-浅色.png", color_scheme="light", theme="auto")
        results["auto_dark"] = await shoot(pw, "巡检-1500-系统自动-深色.png", color_scheme="dark", theme="auto")
        results["english"] = await shoot(pw, "巡检-1500-英文原文.png", color_scheme="light", mode="en")
    ok = all(
        r.get("entry_before_rules") == 0
        and r.get("entry_before_content") in ("none", "(no .entry)")
        and r.get("metrics_padding_all_zero") is True
        and not r.get("sync_buttons")
        and r.get("entries", 0) > 3
        for r in results.values()
    )
    print("ALL_ASSERTIONS_PASS:", ok)
    with open(os.path.join(OUT, "巡检-1500-1130.json"), "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    asyncio.run(main())
