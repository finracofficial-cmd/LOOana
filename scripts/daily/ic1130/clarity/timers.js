// 公開ページで「動いているタイマー」を探す（計測の通信は止める・お店には何も保存しない）
const { chromium, devices } = require('playwright');
(async () => {
  const b = await chromium.launch(); const ctx = await b.newContext({ ...devices['iPhone 13'] }); const page = await ctx.newPage();
  await page.route('**/*', r => /monorail|facebook|fbevents|clarity\.ms|google-analytics|googletagmanager|tiktok|\/api\/collect|web-pixels|trekkie|analytics/.test(r.request().url()) ? r.abort() : r.continue());
  await page.goto(process.argv[2], { waitUntil: 'load', timeout: 60000 }); await page.waitForTimeout(5000);
  const snap = () => page.evaluate(() => [...document.querySelectorAll('body *')].filter(e => e.childElementCount === 0 && /\d{1,2}\s*[:：]\s*\d{2}/.test(e.textContent || '') && !e.closest('script,style')).map(e => {
    const r = e.getBoundingClientRect(); let p = e, path = [];
    for (let i = 0; i < 5 && p; i++, p = p.parentElement) path.push(p.tagName.toLowerCase() + (p.id ? '#' + p.id : '') + (p.className && typeof p.className === 'string' ? '.' + p.className.trim().split(/\s+/).slice(0, 2).join('.') : ''));
    return { text: e.textContent.trim().slice(0, 60), y: Math.round(r.top + window.scrollY), visible: r.width > 0 && r.height > 0, path: path.join(' < ') };
  }));
  const a = await snap(); await page.waitForTimeout(3000); const c = await snap();
  a.forEach((x, i) => console.log(JSON.stringify({ ...x, after3s: c[i] && c[i].text })));
  await page.screenshot({ path: process.argv[3], clip: { x: 0, y: 0, width: 390, height: 1400 }, fullPage: true });
  await b.close();
})();
