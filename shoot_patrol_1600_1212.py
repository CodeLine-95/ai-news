# -*- coding: utf-8 -*-
"""16:00 例行巡检：七视图截图 + 样式实测（本地 + 线上）+ 线上 API 同步校验。"""
import asyncio
import json
import os
import urllib.request
from playwright.async_api import async_playwright

LOCAL = "http://127.0.0.1:8080/"
DOMAIN = "https://a7888a7e046ffc95b.app.workbuddy.host"
SHARE = "YM64NRHD37"
ONLINE = f"{DOMAIN}/?sharecode={SHARE}"
API = f"{DOMAIN}/api/news?sharecode={SHARE}"
PREFIX = "1600_1212_patrol"
OUT = "/workspace/ai-news"
os.makedirs(OUT, exist_ok=True)

STYLE_JS = """() => {
  const res = {};
  let beforeCount = 0, beforeContents = [];
  for (const sheet of document.styleSheets) {
    let rules; try { rules = sheet.cssRules; } catch (e) { continue; }
    for (const r of rules) {
      if (r.selectorText && r.selectorText.includes('.entry::before')) {
        beforeCount++; beforeContents.push(r.style && r.style.content);
      }
    }
  }
  res.entry_before_rules = beforeCount;
  const entry = document.querySelector('.entry');
  res.entry_before_content = entry ? getComputedStyle(entry, '::before').content : '(no .entry)';
  const m = document.querySelector('.metrics');
  if (m) {
    const cs = getComputedStyle(m);
    res.metrics_padding = {top: cs.paddingTop, right: cs.paddingRight,
      bottom: cs.paddingBottom, left: cs.paddingLeft};
    res.metrics_padding_all_zero = ['top','right','bottom','left']
      .map(k => parseFloat(res.metrics_padding[k]) === 0).every(Boolean);
  }
  const btns = Array.from(document.querySelectorAll('button, a'));
  res.sync_buttons = btns.filter(b => /同步数据|手动同步|sync now/i.test(b.textContent||''))
    .map(b => (b.textContent||'').trim());
  res.entries = document.querySelectorAll('.entry').length;
  res.theme_attr = document.documentElement.getAttribute('data-theme');
  res.active_theme_btn = (document.querySelector('#themeToggle .seg-btn.active')||{}).textContent;
  res.active_view_btn = (document.querySelector('#viewToggle .seg-btn.active')||{}).textContent;
  res.bg = getComputedStyle(document.body).backgroundColor;
  res.title = document.title;
  return res;
}"""

async def new_page(pw, url, scheme="light", mobile=False):
    browser = await pw.chromium.launch(args=["--no-sandbox"])
    vp = {"width": 390, "height": 844} if mobile else {"width": 1440, "height": 1000}
    ctx = await browser.new_context(viewport=vp, device_scale_factor=2,
        locale="zh-CN", color_scheme=scheme)
    page = await ctx.new_page()
    await page.goto(url, wait_until="networkidle", timeout=90000)
    await page.wait_for_timeout(2500)
    return browser, page

def online_api_check():
    try:
        with urllib.request.urlopen(API, timeout=30) as r:
            d = json.loads(r.read().decode("utf-8"))
        items = d.get("items", [])
        return {"online_total": d.get("total", len(items)),
                "online_translated": d.get("translated",
                    sum(1 for x in items if x.get("translated") or x.get("title_zh"))),
                "online_items_in_payload": len(items),
                "last_update": d.get("last_update")}
    except Exception as e:
        return {"error": str(e)}

async def main():
    result = {}
    async with async_playwright() as pw:
        # 默认浅色
        browser, page = await new_page(pw, LOCAL)
        await page.click('#themeToggle .seg-btn[data-theme="light"]')
        await page.wait_for_timeout(900)
        result["light"] = await page.evaluate(STYLE_JS)
        await page.screenshot(path=f"{OUT}/{PREFIX}_默认浅色.png")
        # 暗黑
        await page.click('#themeToggle .seg-btn[data-theme="dark"]')
        await page.wait_for_timeout(900)
        result["dark"] = await page.evaluate(STYLE_JS)
        await page.screenshot(path=f"{OUT}/{PREFIX}_暗黑.png")
        # 系统自动（浅色系统环境）-> 需等待收敛
        await page.click('#themeToggle .seg-btn[data-theme="auto"]')
        await page.wait_for_timeout(3200)
        result["auto_light"] = await page.evaluate(STYLE_JS)
        await browser.close()

        # 系统自动（深色系统环境）
        browser2, page2 = await new_page(pw, LOCAL, scheme="dark")
        await page2.click('#themeToggle .seg-btn[data-theme="auto"]')
        await page2.wait_for_timeout(3200)
        result["auto_dark"] = await page2.evaluate(STYLE_JS)
        await page2.screenshot(path=f"{OUT}/{PREFIX}_系统自动-跟随深色.png")
        await browser2.close()

        # 系统自动（浅色系统）截图
        browser2b, page2b = await new_page(pw, LOCAL, scheme="light")
        await page2b.click('#themeToggle .seg-btn[data-theme="auto"]')
        await page2b.wait_for_timeout(3200)
        await page2b.screenshot(path=f"{OUT}/{PREFIX}_系统自动-跟随浅色.png")
        await browser2b.close()

        # 英文原文视图
        browser3, page3 = await new_page(pw, LOCAL)
        await page3.click('#viewToggle .seg-btn[data-mode="en"]')
        await page3.wait_for_timeout(900)
        result["en_view"] = await page3.evaluate(STYLE_JS)
        await page3.screenshot(path=f"{OUT}/{PREFIX}_英文原文.png")
        await browser3.close()

        # 移动端
        browser5, page5 = await new_page(pw, LOCAL, mobile=True)
        result["mobile"] = await page5.evaluate(STYLE_JS)
        await page5.screenshot(path=f"{OUT}/{PREFIX}_移动端.png")
        await browser5.close()

        # 线上
        browser4, page4 = await new_page(pw, ONLINE)
        result["online"] = await page4.evaluate(STYLE_JS)
        await page4.screenshot(path=f"{OUT}/{PREFIX}_线上.png")
        await browser4.close()

    result["online_api"] = online_api_check()
    with open(f"{OUT}/{PREFIX}_checks.json", "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    print(json.dumps(result, ensure_ascii=False, indent=2))

asyncio.run(main())
