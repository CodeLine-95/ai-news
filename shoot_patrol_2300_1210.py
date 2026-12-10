# -*- coding: utf-8 -*-
"""2026-12-10 23:00 巡检六视图断言与截图。"""
import json
from playwright.sync_api import sync_playwright

LOCAL = "http://127.0.0.1:8080/?sharecode=YM64NRHD37"
ONLINE = "https://a7888a7e046ffc95b.app.workbuddy.host/?sharecode=YM64NRHD37"
OUT = "/workspace/ai-news/screenshots"
TS = "2300_1210"

ASSERT_JS = """()=>{
  const m=document.querySelector('.metrics');
  const cs=m?getComputedStyle(m):null;
  const pad=cs?[cs.paddingTop,cs.paddingRight,cs.paddingBottom,cs.paddingLeft]:[];
  const rules=[...document.styleSheets].flatMap(s=>{try{return [...s.cssRules]}catch(e){return []}});
  const entryBefore=rules.filter(r=>r.selectorText&&r.selectorText.includes('entry::before')).map(r=>r.cssText);
  const beforeContent=[...document.styleSheets].flatMap(s=>{try{return [...s.cssRules]}catch(e){return []}})
      .filter(r=>r.selectorText&&r.selectorText.includes('entry')&&r.selectorText.includes('before'))
      .map(r=>r.style&&r.style.content);
  const syncBtns=[...document.querySelectorAll('button,input,a')].filter(x=>/手动同步|立即同步|sync now/i.test(x.textContent||x.value||'')).length;
  const entries=document.querySelectorAll('.entry').length;
  const themes=[...document.querySelectorAll('#themeToggle .seg-btn')].map(x=>x.getAttribute('data-theme'));
  const viewModes=[...document.querySelectorAll('#viewToggle .seg-btn')].map(x=>x.getAttribute('data-mode'));
  return {theme:document.documentElement.getAttribute('data-theme'),
          metricsPadding:pad, metricsAllZero:pad.length===4&&pad.every(v=>parseFloat(v)===0),
          entryBeforeRules:entryBefore.length, beforeContent,
          syncBtns, entries, themes, viewModes};
}"""

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    ctx = browser.new_context(viewport={"width": 1440, "height": 900})
    page = ctx.new_page()

    def shot(url, tag, theme=None, scheme=None, view=None):
        page.goto(url, wait_until="networkidle", timeout=60000)
        if theme:
            page.evaluate('(t)=>localStorage.setItem("themeMode",t)', theme)
        if scheme:
            page.emulate_media(color_scheme=scheme)
        page.reload(wait_until="networkidle", timeout=60000)
        page.wait_for_timeout(3000)
        if view:
            try:
                page.click(f'#viewToggle .seg-btn[data-mode="{view}"]', timeout=5000)
                page.wait_for_timeout(1500)
            except Exception as e:
                print("view click skipped:", view, e)
        page.screenshot(path=f"{OUT}/{TS}_{tag}.png", full_page=False)
        return page.evaluate(ASSERT_JS)

    results = {}
    results["默认浅色"] = shot(LOCAL, "patrol_light", theme="light", scheme="light")
    results["暗黑"] = shot(LOCAL, "patrol_dark", theme="dark", scheme="dark")
    results["系统自动-跟随深色"] = shot(LOCAL, "patrol_auto_dark", theme="auto", scheme="dark")
    results["系统自动-跟随浅色"] = shot(LOCAL, "patrol_auto_light", theme="auto", scheme="light")
    results["英文原文"] = shot(LOCAL, "patrol_en", theme="light", scheme="light", view="en")
    results["线上"] = shot(ONLINE, "patrol_online", theme="light", scheme="light")

    print("ASSERTIONS:", json.dumps(results, ensure_ascii=False, indent=2))
    browser.close()
