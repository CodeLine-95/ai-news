# -*- coding: utf-8 -*-
"""12:00 巡检截图 + 样式断言：本地六态 + 线上实测。"""
import json
from playwright.sync_api import sync_playwright

BASE_LOCAL = "http://127.0.0.1:8080/?sharecode=YM64NRHD37"
BASE_ONLINE = "https://a7888a7e046ffc95b.app.workbuddy.host/?sharecode=YM64NRHD37"
OUT = "/workspace/ai-news"
PREFIX = "1200_1207_patrol"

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
  return {
    entry_before_rules: hasEntryBefore ? 1 : 0,
    entry_before_content: beforeContent,
    metrics_padding: cs ? [cs.paddingTop, cs.paddingRight, cs.paddingBottom, cs.paddingLeft] : null,
    metrics_padding_all_zero: cs ? [cs.paddingTop, cs.paddingRight, cs.paddingBottom, cs.paddingLeft].every(v => v === '0px') : false,
    sync_buttons: syncBtns,
    entries: document.querySelectorAll('.entry').length,
    data_theme: document.documentElement.getAttribute('data-theme')
  };
}"""

results = {}
with sync_playwright() as p:
    b = p.chromium.launch(args=["--no-sandbox"])

    # ---- 本地六态 ----
    pg = b.new_page(viewport={"width": 1280, "height": 1400})
    pg.goto(BASE_LOCAL, wait_until="networkidle")
    pg.wait_for_timeout(2500)

    pg.evaluate("document.documentElement.setAttribute('data-theme','light')")
    pg.wait_for_timeout(600)
    pg.screenshot(path=f"{OUT}/{PREFIX}_light.png", full_page=False)
    results["light"] = pg.evaluate(ASSERT_JS)

    pg.evaluate("document.documentElement.setAttribute('data-theme','dark')")
    pg.wait_for_timeout(600)
    pg.screenshot(path=f"{OUT}/{PREFIX}_dark.png", full_page=False)
    results["dark"] = pg.evaluate(ASSERT_JS)

    pg.emulate_media(color_scheme="dark")
    pg.evaluate("document.documentElement.setAttribute('data-theme','auto')")
    pg.wait_for_timeout(600)
    pg.screenshot(path=f"{OUT}/{PREFIX}_auto_dark.png", full_page=False)
    results["auto_dark"] = pg.evaluate(ASSERT_JS)

    pg.emulate_media(color_scheme="light")
    pg.evaluate("document.documentElement.setAttribute('data-theme','auto')")
    pg.wait_for_timeout(600)
    pg.screenshot(path=f"{OUT}/{PREFIX}_auto_light.png", full_page=False)
    results["auto_light"] = pg.evaluate(ASSERT_JS)

    pg.evaluate("document.documentElement.setAttribute('data-theme','light')")
    pg.emulate_media(color_scheme="no-preference")
    try:
        pg.click('#viewToggle .seg-btn[data-mode="en"]', timeout=3000)
    except Exception as e:
        print("en click skipped:", e)
    pg.wait_for_timeout(800)
    pg.screenshot(path=f"{OUT}/{PREFIX}_en.png", full_page=False)
    results["en"] = pg.evaluate(ASSERT_JS)
    pg.close()

    # ---- 线上实测 ----
    pg2 = b.new_page(viewport={"width": 1280, "height": 1400})
    pg2.goto(BASE_ONLINE, wait_until="networkidle")
    pg2.wait_for_timeout(3000)
    pg2.screenshot(path=f"{OUT}/{PREFIX}_online.png", full_page=False)
    results["online"] = pg2.evaluate(ASSERT_JS)
    pg2.close()
    b.close()

for k, v in results.items():
    print(k, "=>", json.dumps(v, ensure_ascii=False))

all_pass = all(
    v["entry_before_rules"] == 0
    and v["metrics_padding_all_zero"]
    and v["sync_buttons"] == 0
    and v["entries"] > 0
    for v in results.values()
)
print("ALL_ASSERTIONS_PASS =", all_pass)
