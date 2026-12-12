"""2026-12-12 21:00 例行巡检截图与浏览器断言（本地 + 线上）。"""
import os
from playwright.sync_api import sync_playwright

OUT = "/workspace/ai-news"
URL = "http://127.0.0.1:8080"
ONLINE = "https://a7888a7e046ffc95b.app.workbuddy.host/?sharecode=YM64NRHD37"
TAG = "2100_1212_patrol"
os.makedirs(OUT, exist_ok=True)


def wait_ready(page):
    page.wait_for_selector("#statTotal", state="attached")
    page.wait_for_function(
        "() => { const t=document.getElementById('statTotal');"
        " return t && t.textContent !== '0' && document.querySelectorAll('.entry').length>0; }",
        timeout=30000,
    )
    page.wait_for_timeout(1500)


def click(page, sel):
    page.locator(sel).click(force=True, timeout=60000)
    page.wait_for_timeout(1000)


def theme(mode):
    return "#themeToggle .seg-btn[data-theme='%s']" % mode


def view(mode):
    return "#viewToggle .seg-btn[data-mode='%s']" % mode


results = {}
shots = []


def assert_dom(page, label):
    r = page.evaluate("""() => {
      const css = [...document.styleSheets].flatMap(s=>{try{return [...s.cssRules]}catch(e){return []}});
      const entryBefore = css.filter(r=>r.selectorText && r.selectorText.includes('.entry') && r.selectorText.includes('::before')).length;
      const m = css.find(r=>r.selectorText && r.selectorText.trim()==='.metrics');
      const pad = m ? getComputedStyle(document.querySelector('.metrics')||document.body).padding : 'na';
      const syncBtns = [...document.querySelectorAll('button,a')].filter(b=>/同步|sync/i.test(b.textContent||'')).length;
      return {
        dataTheme: document.documentElement.getAttribute('data-theme'),
        entryBefore, pad, syncBtns,
        entries: document.querySelectorAll('.entry').length,
        total: (document.getElementById('statTotal')||{}).textContent,
      };
    }""")
    results[label] = r
    print("[%s]" % label, r)
    return r


def shot(page, name):
    p = os.path.join(OUT, "%s_%s.png" % (TAG, name))
    page.screenshot(path=p, full_page=False)
    shots.append(p)
    return p


with sync_playwright() as pw:
    # 默认浅色 + 中文
    b = pw.chromium.launch()
    ctx = b.new_context(viewport={"width": 1440, "height": 1000}, color_scheme="light")
    page = ctx.new_page()
    page.goto(URL, wait_until="networkidle")
    wait_ready(page)
    click(page, theme("light")); click(page, view("zh"))
    assert_dom(page, "light_zh")
    shot(page, "默认浅色")
    # 暗黑
    click(page, theme("dark"))
    assert_dom(page, "dark_zh")
    shot(page, "暗黑")
    # 英文原文
    click(page, theme("light")); click(page, view("en"))
    assert_dom(page, "light_en")
    shot(page, "英文原文")
    ctx.close(); b.close()

    # 系统自动 - 浅色系统
    b = pw.chromium.launch()
    ctx = b.new_context(viewport={"width": 1440, "height": 1000}, color_scheme="light")
    page = ctx.new_page()
    page.goto(URL, wait_until="networkidle"); wait_ready(page)
    click(page, theme("auto"))
    assert_dom(page, "auto_light")
    shot(page, "系统自动-跟随浅色")
    ctx.close(); b.close()

    # 系统自动 - 暗黑系统
    b = pw.chromium.launch()
    ctx = b.new_context(viewport={"width": 1440, "height": 1000}, color_scheme="dark")
    page = ctx.new_page()
    page.goto(URL, wait_until="networkidle"); wait_ready(page)
    click(page, theme("auto"))
    assert_dom(page, "auto_dark")
    shot(page, "系统自动-跟随深色")
    ctx.close(); b.close()

    # 移动端 390x844
    b = pw.chromium.launch()
    ctx = b.new_context(viewport={"width": 390, "height": 844}, color_scheme="light")
    page = ctx.new_page()
    page.goto(URL, wait_until="networkidle"); wait_ready(page)
    assert_dom(page, "mobile")
    shot(page, "移动端")
    ctx.close(); b.close()

    # 线上
    b = pw.chromium.launch()
    ctx = b.new_context(viewport={"width": 1440, "height": 1000}, color_scheme="light")
    page = ctx.new_page()
    page.goto(ONLINE, wait_until="networkidle"); wait_ready(page)
    click(page, theme("light")); click(page, view("zh"))
    assert_dom(page, "online")
    shot(page, "线上")
    ctx.close(); b.close()

# 断言汇总
ok = True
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
for name, passed in checks:
    print(("PASS " if passed else "FAIL ") + name)
    if not passed:
        ok = False
print("ALL_ASSERTIONS_PASS=", ok)
for s in shots:
    print("SAVED", s, os.path.getsize(s))
