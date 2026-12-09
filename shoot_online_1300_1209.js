const { chromium } = require('/root/.nvm/versions/node/v22.13.1/lib/node_modules/playwright');
const URL = 'https://a7888a7e046ffc95b.app.workbuddy.host/?sharecode=YM64NRHD37';
const OUT = '/workspace/ai-news/screenshots';
const STAMP='patrol_1300_1209_online';
async function styles(page){return await page.evaluate(()=>{
  let before=0;for(const s of document.styleSheets){let r;try{r=s.cssRules;}catch(e){continue;}for(const x of r)if(x.selectorText&&x.selectorText.includes('.entry::before'))before++;}
  const e=document.querySelector('.entry');const m=document.querySelector('.metrics');
  const pad=m?[getComputedStyle(m).paddingTop,getComputedStyle(m).paddingRight,getComputedStyle(m).paddingBottom,getComputedStyle(m).paddingLeft].map(parseFloat):[];
  const btns=Array.from(document.querySelectorAll('button,a')).filter(b=>/同步|sync|refresh|刷新/i.test(b.textContent||'')).map(b=>b.textContent.trim());
  return {entry_before_rules:before,entry_before_content:e?getComputedStyle(e,'::before').content:'-',metrics_padding:pad,sync_buttons:btns,entries:document.querySelectorAll('.entry').length,theme:document.documentElement.getAttribute('data-theme')};
});}
async function shoot(pw,name,theme,cs){
  const b=await pw.launch({args:['--no-sandbox']});
  const c=await b.newContext({viewport:{width:1440,height:1100},device_scale_factor:2,locale:'zh-CN',colorScheme:cs});
  const p=await c.newPage();await p.goto(URL,{waitUntil:'networkidle',timeout:90000});
  await p.waitForFunction("()=>document.querySelectorAll('.entry').length>3",{timeout:60000});await p.waitForTimeout(1500);
  if(theme){await p.click(`#themeToggle button[data-theme="${theme}"]`).catch(()=>{});await p.waitForTimeout(1500);}
  const path=`${OUT}/${STAMP}_${name}.png`;await p.screenshot({path,full_page:false});
  console.log(name,JSON.stringify(await styles(p)));await b.close();
}
(async()=>{await shoot(chromium,'light','light','light');await shoot(chromium,'dark','dark','dark');await shoot(chromium,'auto','auto','dark');})();
