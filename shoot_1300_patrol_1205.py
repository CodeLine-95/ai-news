"""13:00 例行巡检：六态截图 + 浏览器断言。"""
from playwright.sync_api import sync_playwright
import os
import json

OUT = "/workspace/ai-news/screenshots"
os.makedirs(OUT, exist_ok=True)
BASE = "http://127.0.0.1:8080/?sharecode=YM64NRHD37"
TAG = "1300_1205"
res = {}

ASSERT_JS = """() => {
  const cs = getComputedStyle(document.querySelector('.metrics'));
  let entryBefore = 0;
  for (const s of document.styleSheets) {
    try { for (const r of s.cssRules) {
      if (r.selectorText && r.selectorText.includes('entry::before')) entryBefore++;
    }} catch(e) {}
  }
  return {
    entry_before_rules: entryBefore,
    metrics_padding: [cs.paddingTop, cs.paddingRight, cs.paddingBottom, cs.paddingLeft],
    metrics_padding_all_zero: [cs.paddingTop, cs.paddingRight, cs.paddingBottom, cs.paddingLeft].every(v => v === '0px'),
    sync_buttons: document.querySelectorAll('[class*=sync],[id*=sync]').length,
    entries: document.querySelectorAll('.entry').length,
    data_theme: document.documentElement.getAttribute('data-theme'),
    body_bg: getComputedStyle(document.body).backgroundColor
  };
}"""

with sync_playwright() as p:
    b = p.chromium.launch(args=["--no-sandbox"])
    pg = b.new_page(viewport={"width": 1360, "height": 1500})
    pg.goto(BASE, wait_until="networkidle", timeout=60000)
    pg.wait_for_timeout(2500)

    # 默认浅色
    pg.emulate_media(color_scheme="no-preference")
    pg.evaluate("document.documentElement.setAttribute('data-theme','light')")
    pg.wait_for_timeout(800)
    pg.screenshot(path=f"{OUT}/deliverable_{TAG}_light.png")
    res["light"] = pg.evaluate(ASSERT_JS)

    # 暗黑
    pg.evaluate("document.documentElement.setAttribute('data-theme','dark')")
    pg.wait_for_timeout(800)
    pg.screenshot(path=f"{OUT}/deliverable_{TAG}_dark.png")
    res["dark"] = pg.evaluate(ASSERT_JS)

    # 系统自动 → 跟随系统深色
    pg.emulate_media(color_scheme="dark")
    pg.evaluate("document.documentElement.setAttribute('data-theme','auto')")
    pg.wait_for_timeout(800)
    pg.screenshot(path=f"{OUT}/deliverable_{TAG}_auto_dark.png")
    res["auto_dark"] = pg.evaluate(ASSERT_JS)

    # 系统自动 → 跟随系统浅色
    pg.emulate_media(color_scheme="light")
    pg.evaluate("document.documentElement.setAttribute('data-theme','auto')")
    pg.wait_for_timeout(800)
    pg.screenshot(path=f"{OUT}/deliverable_{TAG}_auto_light.png")
    res["auto_light"] = pg.evaluate(ASSERT_JS)

    # 英文原文视图
    pg.emulate_media(color_scheme="no-preference")
    pg.evaluate("document.documentElement.setAttribute('data-theme','light')")
    pg.click('#viewToggle .seg-btn[data-mode="en"]', timeout=5000)
    pg.wait_for_timeout(900)
    pg.screenshot(path=f"{OUT}/deliverable_{TAG}_en.png")
    res["en"] = pg.evaluate(ASSERT_JS)

    b.close()

with open(f"/workspace/ai-news/assert_{TAG}.json", "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=2)
print(json.dumps(res, ensure_ascii=False, indent=2))
