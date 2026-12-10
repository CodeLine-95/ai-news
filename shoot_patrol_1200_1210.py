import asyncio
from playwright.async_api import async_playwright

SHARE = "?sharecode=YM64NRHD37"
LOCAL = "http://127.0.0.1:8080/" + SHARE
ONLINE = "https://a7888a7e046ffc95b.app.workbuddy.host/" + SHARE
OUT = "/workspace/ai-news/screenshots"
PREFIX = "1200_1210_patrol"


async def run(browser, url, tag):
    page = await browser.new_page(viewport={"width": 1280, "height": 1200})
    await page.goto(url, wait_until="networkidle", timeout=90000)
    await page.wait_for_function(
        "() => document.querySelectorAll('.entry').length > 3", timeout=60000
    )
    await page.wait_for_timeout(2000)

    async def shot(name):
        await page.wait_for_timeout(700)
        path = f"{OUT}/{PREFIX}_{tag}_{name}.png"
        await page.screenshot(path=path, full_page=False)
        print("saved", path)

    async def click_theme(t):
        await page.click(f'#themeToggle .seg-btn[data-theme="{t}"]')

    res = {}
    await click_theme("light")
    await shot("默认浅色")
    await click_theme("dark")
    await shot("暗黑")
    await click_theme("auto")
    await page.emulate_media(color_scheme="dark")
    await page.wait_for_timeout(3000)
    await shot("系统自动-跟随暗黑")
    await page.emulate_media(color_scheme="light")
    await page.wait_for_timeout(3000)
    await shot("系统自动-跟随浅色")
    await page.emulate_media(color_scheme="no-preference")

    await click_theme("light")
    await page.click('#viewToggle .seg-btn[data-mode="en"]')
    await page.wait_for_timeout(800)
    await shot("英文原文")
    await page.click('#viewToggle .seg-btn[data-mode="zh"]')

    res = await page.evaluate(
        """() => {
          let before = 0;
          for (const s of document.styleSheets) {
            try { for (const r of s.cssRules) {
              if (r.selectorText && r.selectorText.includes('.entry::before')) before++;
            }} catch (e) {}
          }
          const e = document.querySelector('.entry');
          const m = document.querySelector('.metrics');
          const cs = m ? getComputedStyle(m) : null;
          return {
            entryBeforeRules: before,
            entryBeforeContent: e ? getComputedStyle(e, '::before').content : 'NONE',
            metricsPadding: cs ? [cs.paddingTop, cs.paddingRight, cs.paddingBottom, cs.paddingLeft] : 'NONE',
            entries: document.querySelectorAll('.entry').length,
            syncButtons: Array.from(document.querySelectorAll('button,a'))
              .filter(b => /同步|sync|refresh|刷新/i.test(b.textContent || '')).length,
            themeModes: Array.from(document.querySelectorAll('#themeToggle .seg-btn'))
              .map(b => b.getAttribute('data-theme')),
            enViewSwitch: !!document.querySelector('#viewToggle .seg-btn[data-mode="en"]'),
          };
        }"""
    )
    auto_follow = {}
    await click_theme("auto")
    for scheme in ("dark", "light"):
        await page.emulate_media(color_scheme=scheme)
        await page.wait_for_timeout(3000)
        auto_follow[scheme] = await page.evaluate(
            "() => getComputedStyle(document.body).backgroundColor"
        )
    res["autoFollow"] = auto_follow
    await page.close()
    return res


async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(args=["--no-sandbox"])
        local_res = await run(browser, LOCAL, "local")
        online_res = await run(browser, ONLINE, "online")
        print("LOCAL:", local_res)
        print("ONLINE:", online_res)
        with open(f"{OUT}/{PREFIX}_checks.json", "w", encoding="utf-8") as f:
            import json
            json.dump({"local": local_res, "online": online_res}, f, ensure_ascii=False, indent=2)
        await browser.close()


asyncio.run(main())
