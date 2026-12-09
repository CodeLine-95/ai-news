from playwright.sync_api import sync_playwright
import json

URL = "http://127.0.0.1:8080/?sharecode=YM64NRHD37"
OUT = "/workspace/ai-news/screenshots"
TS = "2200_1209"

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page(viewport={"width": 1440, "height": 900})
    page.goto(URL, wait_until="networkidle", timeout=60000)
    page.wait_for_timeout(2500)

    # 默认浅色
    page.evaluate('localStorage.setItem("themeMode","light")')
    page.reload(wait_until="networkidle"); page.wait_for_timeout(2500)
    page.screenshot(path=f"{OUT}/{TS}_patrol_light.png", full_page=False)

    # 暗黑
    page.evaluate('localStorage.setItem("themeMode","dark")')
    page.reload(wait_until="networkidle"); page.wait_for_timeout(2500)
    page.screenshot(path=f"{OUT}/{TS}_patrol_dark.png", full_page=False)

    # 系统自动（跟随系统深色）
    page.evaluate('localStorage.setItem("themeMode","auto")')
    page.emulate_media(color_scheme="dark")
    page.reload(wait_until="networkidle"); page.wait_for_timeout(3000)
    auto_dark = page.evaluate('document.documentElement.getAttribute("data-theme")')
    page.screenshot(path=f"{OUT}/{TS}_patrol_auto_dark.png", full_page=False)

    # 系统自动（跟随系统浅色）
    page.emulate_media(color_scheme="light")
    page.wait_for_timeout(3000)
    auto_light = page.evaluate('document.documentElement.getAttribute("data-theme")')
    page.screenshot(path=f"{OUT}/{TS}_patrol_auto_light.png", full_page=False)

    # 英文原文视图
    page.emulate_media(color_scheme="no-preference")
    page.evaluate('localStorage.setItem("themeMode","light")')
    page.reload(wait_until="networkidle"); page.wait_for_timeout(2000)
    try:
        page.click('#viewToggle .seg-btn[data-mode="en"]', timeout=5000)
        page.wait_for_timeout(1200)
    except Exception as e:
        print("en click skipped:", e)
    page.screenshot(path=f"{OUT}/{TS}_patrol_en.png", full_page=False)

    res = page.evaluate("""()=>{
      const m=document.querySelector('.metrics');
      const cs=m?getComputedStyle(m):null;
      const rules=[...document.styleSheets].flatMap(s=>{try{return [...s.cssRules]}catch(e){return []}});
      const entryBefore=rules.filter(r=>r.selectorText&&r.selectorText.includes('entry::before')).map(r=>r.cssText);
      const syncBtns=[...document.querySelectorAll('button,input')].filter(x=>/同步|sync/i.test(x.textContent||x.value||'')).length;
      const entries=document.querySelectorAll('.entry').length;
      const themes=[...document.querySelectorAll('#themeToggle .seg-btn')].map(x=>x.getAttribute('data-theme'));
      return {metricsPadding:cs?cs.padding:'none', entryBefore, syncBtns, entries, themes,
              status:document.querySelector('.stat-value')?.textContent||''};
    }""")
    print("ASSERTIONS:", json.dumps({"auto_dark":auto_dark,"auto_light":auto_light,**res}, ensure_ascii=False))
    browser.close()
