# -*- coding: utf-8 -*-
"""13:00 例行巡检截图 + 浏览器断言：本地六态 + 线上实测。"""
import json
from playwright.sync_api import sync_playwright

BASE_LOCAL = "http://127.0.0.1:8080/?sharecode=YM64NRHD37"
BASE_ONLINE = "https://a7888a7e046ffc95b.app.workbuddy.host/?sharecode=YM64NRHD37"
OUT = "/workspace/ai-news"
PREFIX = "1300_1212_patrol"

ASSERT_JS = """() => {
  const m = document.querySelector('.metrics');
  const cs = m ? getComputedStyle(m) : null;
  const hasEntryBefore = [...document.styleSheets].some(s => {
    try { return [...s.cssRules].some(r => r.selectorText && r.selectorText.includes('entry::before')); }
    catch(e) { return false; }
  });
  const beforeContent = getComputedStyle(document.querySelector('.entry'), '::before').content;
  const syncBtns = [...document.querySelectorAll('button,[class*=sync],[id*=sync]')]
      .filter(x => /同步|sync/i.test((x.textContent||'') + ' ' + (x.className||'') + ' ' + (x.id||''))).length;
  const padd = cs ? [cs.paddingTop, cs.paddingRight, cs.paddingBottom, cs.paddingLeft] : null;
  return {
    entry_before_rules: hasEntryBefore ? 1 : 0,
    entry_before_content: beforeContent,
    metrics_padding: padd,
    metrics_padding_all_zero: padd ? padd.every(v => v === '0px') : false,
    sync_buttons: syncBtns,
    entries: document.querySelectorAll('.entry').length,
    data_theme: document.documentElement.getAttribute('data-theme')
  };
}"""

results = {}
with sync_playwright() as p:
    b = p.chromium.launch(args=["--no-sandbox"])

    # 本地六态
    pg = b.new_page(viewport={"width": 1280, "height": 1400})
    pg.goto(BASE_LOCAL, wait_until="networkidle")
    pg.wait_for_timeout(2500)

    pg.evaluate("document.documentElement.setAttribute('data-theme','light')")
    pg.wait_for_timeout(600)
    pg.screenshot(path=f"{OUT}/{PREFIX}_默认浅色.png", full_page=False)
    results["light"] = pg.evaluate(ASSERT_JS)

    pg.evaluate("document.documentElement.setAttribute('data-theme','dark')")
    pg.wait_for_timeout(600)
    pg.screenshot(path=f"{OUT}/{PREFIX}_暗黑.png", full_page=False)
    results["dark"] = pg.evaluate(ASSERT_JS)

    pg.emulate_media(color_scheme="dark")
    pg.evaluate("document.documentElement.setAttribute('data-theme','auto')")
    pg.wait_for_timeout(2800)
    pg.screenshot(path=f"{OUT}/{PREFIX}_系统自动-跟随深色.png", full_page=False)
    results["auto_dark"] = pg.evaluate(ASSERT_JS)

    pg.emulate_media(color_scheme="light")
    pg.evaluate("document.documentElement.setAttribute('data-theme','auto')")
    pg.wait_for_timeout(2800)
    pg.screenshot(path=f"{OUT}/{PREFIX}_系统自动-跟随浅色.png", full_page=False)
    results["auto_light"] = pg.evaluate(ASSERT_JS)

    # 英文原文视图
    pg.emulate_media(color_scheme="no-preference")
    pg.evaluate("document.documentElement.setAttribute('data-theme','light')")
    try:
        pg.click('#viewToggle .seg-btn[data-mode="en"]', timeout=3000)
    except Exception as e:
        print("en click skipped:", e)
    pg.wait_for_timeout(800)
    pg.screenshot(path=f"{OUT}/{PREFIX}_英文原文.png", full_page=False)
    results["en"] = pg.evaluate(ASSERT_JS)

    # 移动端
    mob = b.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=1)
    mob.goto(BASE_LOCAL, wait_until="networkidle")
    mob.wait_for_timeout(2000)
    mob.screenshot(path=f"{OUT}/{PREFIX}_移动端.png", full_page=False)
    results["mobile"] = mob.evaluate(ASSERT_JS)

    # 线上
    on = b.new_page(viewport={"width": 1280, "height": 1400})
    on.goto(BASE_ONLINE, wait_until="networkidle")
    on.wait_for_timeout(2500)
    on.screenshot(path=f"{OUT}/{PREFIX}_线上.png", full_page=False)
    results["online"] = on.evaluate(ASSERT_JS)

    b.close()

for k, v in results.items():
    print(k, "=>", json.dumps(v, ensure_ascii=False))
with open(f"{OUT}/{PREFIX}_checks.json", "w", encoding="utf-8") as f:
    json.dump(results, f, ensure_ascii=False, indent=2)
print("DONE")
