# -*- coding: utf-8 -*-
"""2026-12-12 02:00 例行巡检：七视图浏览器断言 + 截图。"""
import json
import asyncio
from playwright.async_api import async_playwright

BASE = "http://127.0.0.1:8080/"
SHOT = "/workspace/ai-news"

async def snap(pg, name):
    await pg.screenshot(path=f"{SHOT}/{name}.png", full_page=False)

async def main():
    out = {}
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        pg = await b.new_page(viewport={"width": 1440, "height": 960})
        await pg.goto(BASE, wait_until="networkidle")
        await pg.wait_for_timeout(1200)

        # CSS 硬规则
        css = await pg.evaluate("""()=>{
          const e=document.querySelector('.entry');
          const m=document.querySelector('.metrics');
          return {
            entryBeforeContent:getComputedStyle(e,'::before').content,
            entryBeforeRule:[...document.styleSheets].flatMap(s=>{try{return [...s.cssRules]}catch(x){return []}})
              .filter(r=>r.selectorText&&/entry::before/.test(r.selectorText)).length,
            metricsPadding:getComputedStyle(m).padding,
            entryCount:document.querySelectorAll('.entry').length
          };
        }""")
        out["css"] = css

        # 中文为主视图（默认）
        await pg.evaluate("localStorage.setItem('themeMode','light')")
        await pg.reload(wait_until="networkidle"); await pg.wait_for_timeout(800)
        out["light"] = await pg.evaluate("document.documentElement.getAttribute('data-theme')")
        await snap(pg, "0200_1212_patrol_默认浅色")

        # 暗黑
        await pg.evaluate("localStorage.setItem('themeMode','dark')")
        await pg.reload(wait_until="networkidle"); await pg.wait_for_timeout(800)
        out["dark"] = await pg.evaluate("document.documentElement.getAttribute('data-theme')")
        await snap(pg, "0200_1212_patrol_暗黑")

        # 系统自动：跟随浅色
        await pg.emulate_media(color_scheme="light")
        await pg.evaluate("localStorage.setItem('themeMode','auto')")
        await pg.reload(wait_until="networkidle"); await pg.wait_for_timeout(800)
        out["auto_light"] = await pg.evaluate("document.documentElement.getAttribute('data-theme')")
        await snap(pg, "0200_1212_patrol_系统自动-跟随浅色")

        # 系统自动：跟随深色
        await pg.emulate_media(color_scheme="dark")
        await pg.reload(wait_until="networkidle"); await pg.wait_for_timeout(800)
        out["auto_dark"] = await pg.evaluate("document.documentElement.getAttribute('data-theme')")
        await snap(pg, "0200_1212_patrol_系统自动-跟随暗黑")

        # 英文原文视图
        await pg.emulate_media(color_scheme="light")
        await pg.evaluate("localStorage.setItem('themeMode','light')")
        await pg.reload(wait_until="networkidle"); await pg.wait_for_timeout(500)
        await pg.click('button[data-mode="en"]'); await pg.wait_for_timeout(600)
        out["en_view"] = await pg.evaluate("""()=>{
          const t=document.querySelector('.entry-title')?.textContent||'';
          return {active:document.querySelector('button[data-mode="en"]')?.classList.contains('active'), sample:t.slice(0,50)};
        }""")
        await snap(pg, "0200_1212_patrol_英文原文")

        # 无手动同步按钮
        out["sync_button"] = await pg.evaluate("""()=>[...document.querySelectorAll('button')]
          .some(x=>/同步|sync/i.test((x.textContent||'')))""")

        # 移动端
        await pg.click('button[data-mode="zh"]'); await pg.wait_for_timeout(400)
        await pg.set_viewport_size({"width": 390, "height": 844})
        await pg.reload(wait_until="networkidle"); await pg.wait_for_timeout(800)
        out["mobile_metrics_padding"] = await pg.evaluate("getComputedStyle(document.querySelector('.metrics')).padding")
        await snap(pg, "0200_1212_patrol_移动端")
        await b.close()
    print(json.dumps(out, ensure_ascii=False, indent=2))
    with open(f"{SHOT}/patrol_0200_assertions.json", "w") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)

asyncio.run(main())
