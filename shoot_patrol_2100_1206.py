import os
from playwright.sync_api import sync_playwright

OUT = "/workspace/ai-news/screenshots"
os.makedirs(OUT, exist_ok=True)
URL = "http://127.0.0.1:8080"

def wait_ready(page):
    page.wait_for_selector("#statTotal", state="attached")
    page.wait_for_function(
        "() => { const t=document.getElementById('statTotal');"
        " return t && t.textContent !== '0' && document.querySelectorAll('.entry').length>0; }",
        timeout=30000,
    )
    page.wait_for_timeout(1200)

def click(page, sel):
    page.click(sel)
    page.wait_for_timeout(400)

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
        bodyBg: getComputedStyle(document.body).backgroundColor,
        entryBefore, pad, syncBtns,
        entries: document.querySelectorAll('.entry').length,
        total: (document.getElementById('statTotal')||{}).textContent,
      };
    }""")
    results[label] = r
    print("[%s]" % label, r)
    return r

with sync_playwright() as p:
    # 浅色 + 中文
    b = p.chromium.launch()
    ctx = b.new_context(viewport={"width": 1440, "height": 1000}, color_scheme="light")
    page = ctx.new_page()
    page.goto(URL, wait_until="networkidle")
    wait_ready(page)
    click(page, theme("light")); click(page, view("zh"))
    assert_dom(page, "light_zh")
    p1 = os.path.join(OUT, "deliverable_2100_1206_light.png"); page.screenshot(path=p1, full_page=False); shots.append(p1)

    # 暗黑 + 中文
    click(page, theme("dark"))
    assert_dom(page, "dark_zh")
    p2 = os.path.join(OUT, "deliverable_2100_1206_dark.png"); page.screenshot(path=p2, full_page=False); shots.append(p2)

    # 英文原文视图
    click(page, theme("light")); click(page, view("en"))
    assert_dom(page, "light_en")
    p3 = os.path.join(OUT, "deliverable_2100_1206_en.png"); page.screenshot(path=p3, full_page=False); shots.append(p3)
    ctx.close(); b.close()

    # 系统自动 - 浅色系统
    b = p.chromium.launch()
    ctx = b.new_context(viewport={"width": 1440, "height": 1000}, color_scheme="light")
    page = ctx.new_page()
    page.goto(URL, wait_until="networkidle"); wait_ready(page)
    click(page, theme("auto"))
    assert_dom(page, "auto_light")
    p4 = os.path.join(OUT, "deliverable_2100_1206_auto_light.png"); page.screenshot(path=p4, full_page=False); shots.append(p4)
    ctx.close(); b.close()

    # 系统自动 - 暗黑系统
    b = p.chromium.launch()
    ctx = b.new_context(viewport={"width": 1440, "height": 1000}, color_scheme="dark")
    page = ctx.new_page()
    page.goto(URL, wait_until="networkidle"); wait_ready(page)
    click(page, theme("auto"))
    assert_dom(page, "auto_dark")
    p5 = os.path.join(OUT, "deliverable_2100_1206_auto_dark.png"); page.screenshot(path=p5, full_page=False); shots.append(p5)
    ctx.close(); b.close()

# 断言汇总
ok = True
checks = []
for label, r in results.items():
    checks.append((label + ":entry::before=0", r["entryBefore"] == 0))
    checks.append((label + ":metrics_padding=0", r["pad"].replace(" ", "") in ("0px", "0px0px0px0px", "0")))
    checks.append((label + ":no_sync_btn", r["syncBtns"] == 0))
    checks.append((label + ":entries>0", r["entries"] > 0))
# 主题断言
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
