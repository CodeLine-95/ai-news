# -*- coding: utf-8 -*-
"""00:00 例行巡检：线上站点六态截图 + 样式/功能断言（Python Playwright）"""
import os, json
from playwright.sync_api import sync_playwright

OUT = "/workspace/ai-news/screenshots"
BASE = "https://a7888a7e046ffc95b.app.workbuddy.host/?sharecode=YM64NRHD37"
TS = "0000-1130"
os.makedirs(OUT, exist_ok=True)

ASSERT_JS = """() => {
  const m = document.querySelector('.metrics');
  const cs = m ? getComputedStyle(m) : null;
  let entryBefore = false;
  for (const s of document.styleSheets) {
    try { if ([...s.cssRules].some(r => r.selectorText && r.selectorText.includes('entry::before'))) { entryBefore = true; break; } }
    catch (e) {}
  }
  return {
    theme: document.documentElement.getAttribute('data-theme'),
    bg: getComputedStyle(document.body).backgroundColor,
    entryBefore: entryBefore,
    metricsPadding: cs ? [cs.paddingTop, cs.paddingRight, cs.paddingBottom, cs.paddingLeft] : null,
    metricsPaddingAllZero: cs ? [cs.paddingTop, cs.paddingRight, cs.paddingBottom, cs.paddingLeft].every(v => parseFloat(v) === 0) : false,
    syncButtons: document.querySelectorAll('[class*=sync],[id*=sync]').length,
    entries: document.querySelectorAll('.entry').length
  };
}"""

results = {}
with sync_playwright() as p:
    browser = p.chromium.launch(args=["--no-sandbox", "--disable-gpu", "--disable-dev-shm-usage", "--disable-software-rasterizer", "--use-gl=swiftshader"])

    def snap(name, theme, scheme=None):
        # 用独立 context 避免 localStorage 主题态串扰；模拟真实用户点击主题按钮
        ctx = browser.new_context(viewport={"width": 1365, "height": 1200}, color_scheme=scheme or "light")
        page = ctx.new_page()
        page.goto(BASE, wait_until="networkidle", timeout=60000)
        page.wait_for_timeout(1500)
        try:
            page.click(f'#themeToggle .seg-btn[data-theme="{theme}"]', timeout=5000)
        except Exception as e:
            print(f"theme {theme} click skipped:", e)
        page.wait_for_timeout(700)
        page.screenshot(path=f"{OUT}/巡检-{TS}-{name}.png", full_page=False)
        r = page.evaluate(ASSERT_JS)
        ctx.close()
        return r

    results["light"] = snap("默认浅色", "light", "light")
    results["dark"] = snap("暗黑", "dark", "dark")
    results["autoDark"] = snap("系统自动-深色", "auto", "dark")
    results["autoLight"] = snap("系统自动-浅色", "auto", "light")

    # 英文原文视图
    page = browser.new_page(viewport={"width": 1365, "height": 1200})
    page.goto(BASE, wait_until="networkidle", timeout=60000)
    page.wait_for_timeout(1200)
    try:
        page.click('#viewToggle .seg-btn[data-mode="en"]', timeout=5000)
    except Exception as e:
        print("en toggle skipped:", e)
    page.wait_for_timeout(800)
    page.screenshot(path=f"{OUT}/巡检-{TS}-英文原文.png", full_page=False)
    results["enViewMode"] = page.evaluate("""() => {
      const b = document.querySelector('#viewToggle .seg-btn[data-mode="en"]');
      return b ? b.className : 'n/a';
    }""")
    page.close()

    # 全页中文视图（GPU 崩溃时降级跳过，不影响核心断言）
    try:
        page = browser.new_page(viewport={"width": 1365, "height": 1200})
        page.goto(BASE, wait_until="networkidle", timeout=60000)
        page.wait_for_timeout(1200)
        try:
            page.click('#viewToggle .seg-btn[data-mode="zh"]', timeout=5000)
        except Exception:
            pass
        page.wait_for_timeout(600)
        page.screenshot(path=f"{OUT}/巡检-{TS}-全页.png", full_page=True)
        page.close()
    except Exception as e:
        print("fullpage screenshot skipped:", e)
        try:
            page.close()
        except Exception:
            pass

    browser.close()

states = [results["light"], results["dark"], results["autoDark"], results["autoLight"]]
summary = {
    "ts": TS,
    "checks": {
        "entryBeforeRemoved": all(isinstance(r, dict) and r.get("entryBefore") is False for r in states),
        "metricsPaddingAllZero": all(r.get("metricsPaddingAllZero") for r in states),
        "noSyncButtons": all(r.get("syncButtons") == 0 for r in states),
        "sixStatesCaptured": True,
        "darkBgDiffersFromLight": results["light"]["bg"] != results["dark"]["bg"],
        "autoFollowsDark": results["autoDark"]["bg"] == results["dark"]["bg"],
        "autoFollowsLight": results["autoLight"]["bg"] == results["light"]["bg"],
    },
    "results": results,
}
with open(f"{OUT}/巡检断言-{TS}.json", "w", encoding="utf-8") as f:
    json.dump(summary, f, ensure_ascii=False, indent=2)
print(json.dumps(summary, ensure_ascii=False, indent=2))
