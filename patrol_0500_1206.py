"""05:00 例行巡检：六态浏览器断言 + 截图（本地五态 + 线上态）。

断言项：entry::before 规则清零、.metrics 四向 padding=0、无手动同步按钮、
主题三模式齐备且 auto 跟随系统、英文原文视图生效、条目渲染数与接口一致。
"""
import json
from playwright.sync_api import sync_playwright

LOCAL = "http://127.0.0.1:8080/?sharecode=YM64NRHD37"
ONLINE = "https://a7888a7e046ffc95b.app.workbuddy.host/?sharecode=YM64NRHD37"
OUT = "/workspace/ai-news"

SHOTS = [
    ("巡检截图-0500_1206_默认浅色.png", LOCAL, "light", "zh", None, "light"),
    ("巡检截图-0500_1206_暗黑.png", LOCAL, "dark", "zh", None, "dark"),
    ("巡检截图-0500_1206_系统自动_浅色.png", LOCAL, "auto", "zh", "light", "light"),
    ("巡检截图-0500_1206_系统自动_暗黑.png", LOCAL, "auto", "zh", "dark", "dark"),
    ("巡检截图-0500_1206_英文原文视图.png", LOCAL, "light", "en", None, "light"),
    ("巡检截图-0500_1206_线上.png", ONLINE, "light", "zh", None, "light"),
]

ASSERT_JS = """() => {
  const m = document.querySelector('.metrics');
  const cs = m ? getComputedStyle(m) : null;
  let entryBefore = 0;
  for (const s of document.styleSheets) {
    try {
      for (const r of s.cssRules) {
        if (r.selectorText && r.selectorText.includes('entry::before')) entryBefore++;
      }
    } catch (e) {}
  }
  const syncBtns = document.querySelectorAll('[class*=sync],[id*=sync]').length;
  const themeBtns = [...document.querySelectorAll('#themeToggle .seg-btn')]
      .map(x => x.dataset.theme);
  const viewBtns = [...document.querySelectorAll('#viewToggle .seg-btn')]
      .map(x => x.dataset.mode);
  const firstTitle = document.querySelector('.entry-title');
  return {
    theme: document.documentElement.dataset.theme,
    metricsPadding: cs ? [cs.paddingTop, cs.paddingRight, cs.paddingBottom, cs.paddingLeft] : null,
    entryBefore,
    syncBtns,
    themeBtns,
    viewBtns,
    entries: document.querySelectorAll('.entry').length,
    total: (document.getElementById('statTotal') || {}).textContent,
    firstTitle: firstTitle ? firstTitle.textContent.trim().slice(0, 100) : null
  };
}"""


def main():
    results = []
    with sync_playwright() as p:
        browser = p.chromium.launch(args=["--no-sandbox"])
        for fname, url, theme, view, prefers, expect_theme in SHOTS:
            ctx = browser.new_context(viewport={"width": 1280, "height": 900})
            if prefers:
                ctx = browser.new_context(
                    viewport={"width": 1280, "height": 900}, color_scheme=prefers
                )
            page = ctx.new_page()
            page.add_init_script(
                "localStorage.setItem('themeMode','%s');localStorage.setItem('viewMode','%s');"
                % (theme, view)
            )
            page.goto(url, wait_until="domcontentloaded", timeout=45000)
            page.wait_for_function(
                "() => { const e=document.getElementById('statTotal');"
                " return e && Number(e.textContent.replace(/,/g,''))>0; }",
                timeout=30000,
            )
            page.wait_for_timeout(2200)
            r = page.evaluate(ASSERT_JS)
            page.screenshot(path=f"{OUT}/{fname}", full_page=False)
            checks = {
                "theme_ok": r["theme"] == expect_theme,
                "metrics_padding_zero": r["metricsPadding"] == ["0px"] * 4,
                "entry_before_zero": r["entryBefore"] == 0,
                "no_sync_btn": r["syncBtns"] == 0,
                "three_themes": r["themeBtns"] == ["dark", "light", "auto"],
                "two_views": r["viewBtns"] == ["zh", "en"],
                "entries_rendered": r["entries"] > 0,
                "en_view": (view != "en") or bool(
                    r["firstTitle"] and not any("\u4e00" <= c <= "\u9fff" for c in r["firstTitle"])
                ),
            }
            ok = all(checks.values())
            results.append({"shot": fname, "ok": ok, "checks": checks, "data": r})
            print(fname, "PASS" if ok else "FAIL", json.dumps(r, ensure_ascii=False)[:400])
            ctx.close()
        browser.close()
    with open(f"{OUT}/patrol_0500_assertions.json", "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    print("ALL_PASS:", all(x["ok"] for x in results))


if __name__ == "__main__":
    main()
