import asyncio, json
from playwright.async_api import async_playwright

URL = "http://127.0.0.1:8080/"
OUT = "/workspace/ai-news"

ASSERT_JS = """() => {
  const r = {};
  let beforeRules = 0;
  for (const sheet of document.styleSheets) {
    let rules; try { rules = sheet.cssRules; } catch(e){ continue; }
    for (const rule of rules) {
      if (rule.selectorText && rule.selectorText.includes('.entry::before')) beforeRules++;
    }
  }
  r.entry_before_rules = beforeRules;
  const entry = document.querySelector('.entry');
  r.entry_before_content = entry ? getComputedStyle(entry,'::before').content : '(none)';
  const m = document.querySelector('.metrics');
  if (m) {
    const cs = getComputedStyle(m);
    r.metrics_padding = [cs.paddingTop, cs.paddingRight, cs.paddingBottom, cs.paddingLeft];
    r.metrics_padding_all_zero = r.metrics_padding.every(v => parseFloat(v)===0);
  } else { r.metrics_padding_all_zero = 'no .metrics'; }
  const sync = [...document.querySelectorAll('button,a')].filter(x => /同步|sync|refresh|刷新/i.test(x.textContent||''));
  r.sync_buttons = sync.length;
  r.entries = document.querySelectorAll('.entry').length;
  r.theme = document.documentElement.getAttribute('data-theme');
  r.viewMode = document.documentElement.getAttribute('data-view') || document.body.getAttribute('data-view') || '';
  return r;
}"""

async def new_page(pw, scheme='light'):
    browser = await pw.chromium.launch(executable_path='/usr/bin/chromium', args=['--no-sandbox'])
    ctx = await browser.new_context(viewport={'width':1440,'height':1000}, device_scale_factor=2,
                                    locale='zh-CN', color_scheme=scheme)
    page = await ctx.new_page()
    await page.goto(URL, wait_until='networkidle', timeout=90000)
    await page.wait_for_function("() => document.querySelectorAll('.entry').length > 3", timeout=60000)
    await page.wait_for_timeout(2000)
    return browser, page

async def click_theme(page, theme):
    try:
        await page.click(f'#themeToggle button[data-theme="{theme}"]', timeout=5000)
    except Exception:
        try:
            await page.click(f'button[data-theme="{theme}"]', timeout=5000)
        except Exception as e:
            print(' theme click skipped:', e)
    await page.wait_for_timeout(1200)

async def main():
    results = {}
    async with async_playwright() as pw:
        # 默认浅色
        b, p = await new_page(pw, 'light')
        await p.screenshot(path=f'{OUT}/巡检截图-1500-默认浅色.png')
        results['light'] = await p.evaluate(ASSERT_JS)
        await b.close()
        # 暗黑
        b, p = await new_page(pw, 'dark')
        await click_theme(p, 'dark')
        await p.screenshot(path=f'{OUT}/巡检截图-1500-暗黑.png')
        results['dark'] = await p.evaluate(ASSERT_JS)
        await b.close()
        # 系统自动（跟随浅色）
        b, p = await new_page(pw, 'light')
        await click_theme(p, 'auto')
        await p.wait_for_timeout(3000)
        await p.screenshot(path=f'{OUT}/巡检截图-1500-系统自动-跟随浅色.png')
        results['auto_light'] = await p.evaluate(ASSERT_JS)
        await b.close()
        # 系统自动（跟随深色）
        b, p = await new_page(pw, 'dark')
        await click_theme(p, 'auto')
        await p.wait_for_timeout(3000)
        await p.screenshot(path=f'{OUT}/巡检截图-1500-系统自动-跟随深色.png')
        results['auto_dark'] = await p.evaluate(ASSERT_JS)
        await b.close()
        # 英文原文视图
        b, p = await new_page(pw, 'light')
        try:
            await p.click('#viewToggle button[data-view="en"]', timeout=5000)
        except Exception:
            try:
                await p.click('button[data-view-mode="en"]', timeout=5000)
            except Exception as e:
                print(' en view click skipped:', e)
        await p.wait_for_timeout(1200)
        await p.screenshot(path=f'{OUT}/巡检截图-1500-英文原文.png')
        results['en_view'] = await p.evaluate(ASSERT_JS)
        await b.close()
    print(json.dumps(results, ensure_ascii=False, indent=2))
    # 汇总断言
    all_ok = all(
        r.get('entry_before_rules')==0 and r.get('metrics_padding_all_zero')==True
        and r.get('sync_buttons')==0 and r.get('entries',0)>3
        for r in results.values()
    )
    auto_ok = results['auto_light']['theme']=='light' and results['auto_dark']['theme']=='dark'
    print('ASSERTIONS_ALL_OK:', all_ok and auto_ok)
    print('AUTO_FOLLOWS_SYSTEM:', auto_ok)

asyncio.run(main())
