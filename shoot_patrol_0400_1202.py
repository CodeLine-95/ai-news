import asyncio
from playwright.async_api import async_playwright

URL = "https://a7888a7e046ffc95b.app.workbuddy.host/?sharecode=YM64NRHD37"
OUT = "/workspace/ai-news/screenshots"

SHOTS = [
    ("线上-0400-1202_默认浅色.png", "light", "zh", "light"),
    ("线上-0400-1202_暗黑.png", "dark", "zh", "dark"),
    ("线上-0400-1202_系统自动-跟随暗黑.png", "auto", "zh", "dark"),
    ("线上-0400-1202_系统自动-跟随浅色.png", "auto", "zh", "light"),
    ("线上-0400-1202_英文原文.png", "light", "en", "light"),
]


async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(args=["--no-sandbox"])
        for fname, theme, view, prefers in SHOTS:
            ctx = await browser.new_context(viewport={"width": 1280, "height": 900})
            page = await ctx.new_page()
            await page.emulate_media(color_scheme=prefers)
            await page.add_init_script(
                "localStorage.setItem('themeMode','%s');"
                "localStorage.setItem('viewMode','%s');" % (theme, view)
            )
            try:
                await page.goto(URL, wait_until="domcontentloaded", timeout=30000)
                await page.wait_for_function(
                    "() => { const e=document.getElementById('statTotal');"
                    " return e && e.textContent.trim()!=='0' && e.textContent.trim()!==''; }",
                    timeout=20000,
                )
            except Exception as e:
                print("warn:", fname, repr(e))
            await page.wait_for_timeout(2500)
            try:
                total = await page.eval_on_selector("#statTotal", "el=>el.textContent.trim()")
                eff = await page.eval_on_selector(
                    "html", "el=>el.getAttribute('data-theme')"
                )
            except Exception:
                total, eff = "?", "?"
            path = "%s/%s" % (OUT, fname)
            await page.screenshot(path=path, full_page=False)
            print("%s: total=%s data-theme=%s view=%s" % (fname, total, eff, view))
            await ctx.close()
        await browser.close()
    print("DONE")


asyncio.run(main())
