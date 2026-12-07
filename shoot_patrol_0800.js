const { chromium } = require('/root/.nvm/versions/node/v22.13.1/lib/node_modules/playwright');
(async () => {
  const browser = await chromium.launch({ headless: true, args:['--no-sandbox'] });
  const results = {};
  const modes = [
    ['light','light','0800_1207_patrol_light.png'],
    ['dark','dark','0800_1207_patrol_dark.png'],
    ['auto-dark','dark','0800_1207_patrol_auto_dark.png'],
    ['auto-light','light','0800_1207_patrol_auto_light.png'],
  ];
  for (const [name, colorScheme, file] of modes) {
    const ctx = await browser.newContext({ viewport:{width:1440,height:1000}, colorScheme: colorScheme==='dark'?'dark':'light' });
    const page = await ctx.newPage();
    await page.goto('http://127.0.0.1:8080/?sharecode=YM64NRHD37', {waitUntil:'networkidle'});
    if (name.startsWith('auto')) {
      await page.evaluate(() => { document.documentElement.setAttribute('data-theme','auto'); localStorage.setItem('theme','auto'); });
    } else {
      await page.evaluate((t) => { document.documentElement.setAttribute('data-theme',t); localStorage.setItem('theme',t); }, name);
    }
    await page.reload({waitUntil:'networkidle'});
    await page.waitForTimeout(800);
    const r = await page.evaluate(() => {
      let beforeCount=0;
      for (const ss of document.styleSheets) { let rules; try { rules=ss.cssRules; } catch(e){continue;} for (const rule of rules) if (rule.selectorText && rule.selectorText.includes('.entry::before')) beforeCount++; }
      const m=document.querySelector('.metrics'); const cs=m?getComputedStyle(m):null;
      return {
        beforeCount,
        metricsPadding: cs?[cs.paddingTop,cs.paddingRight,cs.paddingBottom,cs.paddingLeft]:null,
        syncButtons: document.querySelectorAll('button, a').length ? [...document.querySelectorAll('button,a')].filter(e=>/同步|sync/i.test(e.textContent||'')).length : 0,
        theme: document.documentElement.getAttribute('data-theme'),
        bodyBg: getComputedStyle(document.body).backgroundColor,
        items: document.querySelectorAll('.entry').length,
      };
    });
    results[name]=r;
    await page.screenshot({path:file, fullPage:false});
    await ctx.close();
  }
  // 英文原文视图
  const ctx = await browser.newContext({viewport:{width:1440,height:1000}});
  const p = await ctx.newPage();
  await p.goto('http://127.0.0.1:8080/?sharecode=YM64NRHD37',{waitUntil:'networkidle'});
  const enBtns = await p.locator('button, a').filter({hasText:/原文|EN|English/i}).count();
  if (enBtns) { await p.locator('button, a').filter({hasText:/原文|EN|English/i}).first().click(); await p.waitForTimeout(600); }
  await p.screenshot({path:'0800_1207_patrol_en.png'});
  results.enView = { buttons: enBtns };
  await ctx.close();
  // 线上
  const ctx2=await browser.newContext({viewport:{width:1440,height:1000}});
  const p2=await ctx2.newPage();
  await p2.goto('https://a7888a7e046ffc95b.app.workbuddy.host/?sharecode=YM64NRHD37',{waitUntil:'networkidle',timeout:30000});
  await p2.waitForTimeout(1000);
  await p2.screenshot({path:'0800_1207_patrol_online.png'});
  results.online={ title: await p2.title(), entries: await p2.locator('.entry').count() };
  await ctx2.close();
  console.log(JSON.stringify(results,null,2));
  await browser.close();
})();
