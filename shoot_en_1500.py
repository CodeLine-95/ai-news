import asyncio
from playwright.async_api import async_playwright
OUT="/workspace/ai-news"
async def main():
    async with async_playwright() as pw:
        b=await pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
        ctx=await b.new_context(viewport={'width':1440,'height':1000},device_scale_factor=2,locale='zh-CN',color_scheme='light')
        p=await ctx.new_page()
        await p.goto("http://127.0.0.1:8080/",wait_until='networkidle',timeout=90000)
        await p.wait_for_function("() => document.querySelectorAll('.entry').length > 3",timeout=60000)
        await p.click('#viewToggle .seg-btn[data-mode="en"]',timeout=8000)
        await p.wait_for_timeout(1500)
        await p.screenshot(path=f'{OUT}/巡检截图-1500-英文原文.png')
        r=await p.evaluate("() => ({view: document.querySelector('#viewToggle .seg-btn.active')?.getAttribute('data-mode'), firstTitle: document.querySelector('.entry-title')?.textContent?.slice(0,80), entries: document.querySelectorAll('.entry').length})")
        print("英文视图校验:",r)
        await b.close()
asyncio.run(main())
