import asyncio, json
from playwright.async_api import async_playwright
ONLINE = "https://a7888a7e046ffc95b.app.workbuddy.host/?sharecode=YM64NRHD37"
OUT = "/workspace/ai-news"
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(executable_path='/usr/bin/chromium', args=['--no-sandbox'])
        # 线上桌面
        ctx = await b.new_context(viewport={'width':1440,'height':1000}, device_scale_factor=2, locale='zh-CN', color_scheme='light')
        p = await ctx.new_page()
        await p.goto(ONLINE, wait_until='networkidle', timeout=90000)
        await p.wait_for_function("() => document.querySelectorAll('.entry').length > 3", timeout=60000)
        await p.wait_for_timeout(2500)
        await p.screenshot(path=f'{OUT}/巡检截图-1400-线上.png')
        n = await p.evaluate("() => document.querySelectorAll('.entry').length")
        print('线上桌面条目数:', n)
        await ctx.close()
        # 移动端
        ctx2 = await b.new_context(viewport={'width':390,'height':844}, device_scale_factor=2, locale='zh-CN', color_scheme='light', is_mobile=True, has_touch=True)
        p2 = await ctx2.new_page()
        await p2.goto(ONLINE, wait_until='networkidle', timeout=90000)
        await p2.wait_for_function("() => document.querySelectorAll('.entry').length > 3", timeout=60000)
        await p2.wait_for_timeout(2500)
        await p2.screenshot(path=f'{OUT}/巡检截图-1400-移动端.png', full_page=False)
        print('移动端截图完成')
        await ctx2.close()
        await b.close()
asyncio.run(main())
