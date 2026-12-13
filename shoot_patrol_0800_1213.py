"""08:00 例行巡检 - 七视图实测断言 + 截图。

覆盖：默认浅色 / 暗黑 / 系统自动(跟随深) / 系统自动(跟随浅) / 英文原文 /
线上域名 / 移动端；同时断言 entry::before、metrics padding、无同步按钮。
"""
import asyncio, os, json, datetime
from playwright.async_api import async_playwright

OUT = "/workspace/ai-news/screenshots"
os.makedirs(OUT, exist_ok=True)
LOCAL = "http://127.0.0.1:8080/"
ONLINE = "https://a7888a7e046ffc95b.app.workbuddy.host/?sharecode=YM64NRHD37"
TS = "0800_1213"

ASSERT_JS = """() => {
    const any_before = [...document.querySelectorAll('.entry')].some(e => {
        const cs = getComputedStyle(e, '::before');
        return cs.content && cs.content !== 'none' && cs.content !== 'normal';
    });
    const m = document.querySelector('.metrics');
    const mp = m ? getComputedStyle(m).padding : 'N/A';
    const btn = [...document.querySelectorAll('button, .seg-btn')].find(b => /同步/.test(b.textContent||''));
    return {
        theme: document.documentElement.getAttribute('data-theme'),
        entries: document.querySelectorAll('.entry').length,
        entry_before: any_before,
        metrics_padding: mp,
        sync_button: !!btn
    };
}"""

async def new_page(browser, color_scheme=None, width=1280, height=1000):
    ctx = await browser.new_context(
        viewport={"width": width, "height": height},
        device_scale_factor=2,
        color_scheme=color_scheme or "light",
    )
    return ctx, await ctx.new_page()

async def load(pg, url):
    await pg.goto(url, wait_until="networkidle", timeout=45000)
    await pg.wait_for_selector(".entry", timeout=25000)

async def set_theme(pg, theme):
    await pg.evaluate("t => localStorage.setItem('themeMode', t)", theme)
    await pg.reload(wait_until="networkidle", timeout=45000)
    await pg.wait_for_selector(".entry", timeout=25000)
    await pg.wait_for_timeout(600)

async def main():
    res = {}
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--no-sandbox"])

        # 1) 默认浅色
        ctx, pg = await new_page(b, "light")
        await load(pg, LOCAL)
        await set_theme(pg, "light")
        await pg.screenshot(path=f"{OUT}/{TS}_patrol_light.png")
        res["light"] = await pg.evaluate(ASSERT_JS)
        await ctx.close()

        # 2) 暗黑
        ctx, pg = await new_page(b, "dark")
        await load(pg, LOCAL)
        await set_theme(pg, "dark")
        await pg.screenshot(path=f"{OUT}/{TS}_patrol_dark.png")
        res["dark"] = await pg.evaluate(ASSERT_JS)
        await ctx.close()

        # 3) 系统自动 - 跟随深色
        ctx, pg = await new_page(b, "dark")
        await load(pg, LOCAL)
        await set_theme(pg, "auto")
        await pg.screenshot(path=f"{OUT}/{TS}_patrol_auto_dark.png")
        res["auto_dark"] = await pg.evaluate(ASSERT_JS)
        await ctx.close()

        # 4) 系统自动 - 跟随浅色
        ctx, pg = await new_page(b, "light")
        await load(pg, LOCAL)
        await set_theme(pg, "auto")
        await pg.screenshot(path=f"{OUT}/{TS}_patrol_auto_light.png")
        res["auto_light"] = await pg.evaluate(ASSERT_JS)
        await ctx.close()

        # 5) 英文原文视图
        ctx, pg = await new_page(b, "light")
        await load(pg, LOCAL)
        await set_theme(pg, "light")
        vb = pg.locator("#viewToggle .seg-btn[data-view='en']")
        if await vb.count():
            await vb.first.click()
            await pg.wait_for_timeout(600)
        await pg.screenshot(path=f"{OUT}/{TS}_patrol_en.png")
        res["en"] = await pg.evaluate(ASSERT_JS)
        await ctx.close()

        # 6) 线上域名
        ctx, pg = await new_page(b, "light")
        await load(pg, ONLINE)
        await set_theme(pg, "light")
        await pg.screenshot(path=f"{OUT}/{TS}_patrol_online.png")
        res["online"] = await pg.evaluate(ASSERT_JS)
        await ctx.close()

        # 7) 移动端
        ctx, pg = await new_page(b, "light", width=390, height=844)
        await load(pg, LOCAL)
        await set_theme(pg, "light")
        await pg.screenshot(path=f"{OUT}/{TS}_patrol_mobile.png")
        res["mobile"] = await pg.evaluate(ASSERT_JS)
        await ctx.close()

        await b.close()

    ok = True
    for k, v in res.items():
        if v["entry_before"] or v["sync_button"] or v["metrics_padding"] not in ("0px",):
            ok = False
    if res["auto_dark"]["theme"] != "dark" or res["auto_light"]["theme"] != "light":
        ok = False
    print(json.dumps({"ok": ok, "results": res}, ensure_ascii=False, indent=2))

asyncio.run(main())
