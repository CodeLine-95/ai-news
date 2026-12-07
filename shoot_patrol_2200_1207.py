# -*- coding: utf-8 -*-
"""2026-12-07 22:00 巡检：本地七态 + 线上截图与样式断言。"""
import json
import os
from playwright.sync_api import sync_playwright

BASE = "/workspace/ai-news"
OUT = BASE
LOCAL = "http://127.0.0.1:8080"
ONLINE = "https://a7888a7e046ffc95b.app.workbuddy.host/?sharecode=YM64NRHD37"
PREFIX = "2200_1207_patrol_"


def wait_ready(page):
    page.wait_for_selector("#statTotal", state="attached")
    page.wait_for_function(
        "() => { const t=document.getElementById('statTotal');"
        " return t && t.textContent !== '0' && document.querySelectorAll('.entry').length>0; }",
        timeout=45000,
    )
    page.wait_for_timeout(1200)


def click(page, sel):
    page.click(sel)
    page.wait_for_timeout(500)


def theme(mode):
    return "#themeToggle .seg-btn[data-theme='%s']" % mode


def view(mode):
    return "#viewToggle .seg-btn[data-mode='%s']" % mode


def assert_dom(page, label, results):
    r = page.evaluate("""() => {
      const css = [...document.styleSheets].flatMap(s=>{try{return [...s.cssRules]}catch(e){return []}});
      const entryBefore = css.filter(r=>r.selectorText && r.selectorText.includes('.entry') && r.selectorText.includes('::before')).length;
      const m = css.find(r=>r.selectorText && r.selectorText.trim()==='.metrics');
      const pad = m ? getComputedStyle(document.querySelector('.metrics')||document.body).padding : 'na';
      const syncBtns = [...document.querySelectorAll('button,a')].filter(b=>/同步|sync/i.test(b.textContent||'')).length;
      return {
        dataTheme: document.documentElement.getAttribute('data-theme'),
        bodyBg: getComputedStyle(document.body).backgroundColor,
        entryBefore, pad, syncBtns,
        entries: document.querySelectorAll('.entry').length,
        total: (document.getElementById('statTotal')||{}).textContent,
      };
    }""")
    results[label] = r
    print("[%s]" % label, r)
    return r


def snap(page, name, results, label):
    assert_dom(page, label, results)
    path = os.path.join(OUT, PREFIX + name + ".png")
    page.screenshot(path=path, full_page=False)
    print("SAVED", path, os.path.getsize(path))


results = {}
with sync_playwright() as p:
    # 1 默认浅色
    b = p.chromium.launch()
    ctx = b.new_context(viewport={"width": 1440, "height": 1000}, color_scheme="light")
    page = ctx.new_page()
    page.goto(LOCAL, wait_until="networkidle")
    wait_ready(page)
    click(page, theme("light")); click(page, view("zh"))
    snap(page, "默认浅色", results, "light_zh")

    # 2 暗黑
    click(page, theme("dark"))
    snap(page, "暗黑", results, "dark_zh")

    # 3 英文原文
    click(page, theme("light")); click(page, view("en"))
    snap(page, "英文原文", results, "light_en")
    ctx.close(); b.close()

    # 4 系统自动-浅色系统
    b = p.chromium.launch()
    ctx = b.new_context(viewport={"width": 1440, "height": 1000}, color_scheme="light")
    page = ctx.new_page()
    page.goto(LOCAL, wait_until="networkidle"); wait_ready(page)
    click(page, theme("auto"))
    snap(page, "系统自动-跟随浅色", results, "auto_light")
    ctx.close(); b.close()

    # 5 系统自动-暗黑系统
    b = p.chromium.launch()
    ctx = b.new_context(viewport={"width": 1440, "height": 1000}, color_scheme="dark")
    page = ctx.new_page()
    page.goto(LOCAL, wait_until="networkidle"); wait_ready(page)
    click(page, theme("auto"))
    snap(page, "系统自动-跟随暗黑", results, "auto_dark")
    ctx.close(); b.close()

    # 6 移动端
    b = p.chromium.launch()
    ctx = b.new_context(viewport={"width": 390, "height": 844}, color_scheme="light", is_mobile=True, has_touch=True)
    page = ctx.new_page()
    page.goto(LOCAL, wait_until="networkidle"); wait_ready(page)
    snap(page, "移动端", results, "mobile")
    ctx.close(); b.close()

    # 7 线上
    b = p.chromium.launch()
    ctx = b.new_context(viewport={"width": 1440, "height": 1000}, color_scheme="light")
    page = ctx.new_page()
    page.goto(ONLINE, wait_until="networkidle", timeout=60000)
    wait_ready(page)
    snap(page, "线上", results, "online")
    ctx.close(); b.close()

checks = []
for label, r in results.items():
    checks.append((label + ":entry::before=0", r["entryBefore"] == 0))
    checks.append((label + ":metrics_padding=0", r["pad"].replace(" ", "") in ("0px", "0px0px0px0px", "0")))
    checks.append((label + ":no_sync_btn", r["syncBtns"] == 0))
    checks.append((label + ":entries>0", r["entries"] > 0))
checks.append(("light=data-theme light", results["light_zh"]["dataTheme"] == "light"))
checks.append(("dark=data-theme dark", results["dark_zh"]["dataTheme"] == "dark"))
checks.append(("auto_light follows system", results["auto_light"]["dataTheme"] == "light"))
checks.append(("auto_dark follows system", results["auto_dark"]["dataTheme"] == "dark"))
ok = True
for name, passed in checks:
    print(("PASS " if passed else "FAIL ") + name)
    if not passed:
        ok = False
print("ALL_ASSERTIONS_PASS=", ok)
with open(os.path.join(OUT, PREFIX + "checks.json"), "w", encoding="utf-8") as f:
    json.dump({"results": results, "checks": {n: v for n, v in checks}, "all_pass": ok}, f, ensure_ascii=False, indent=2)
