// 12/02 コードを入れる前のページでも同じエラーが出ているか（入れたせいのエラーでないか）を見る
const { chromium, devices } = require('playwright');
const BLOCK = /monorail|facebook\.com\/tr|connect\.facebook\.net|google-analytics|googletagmanager|analytics\.tiktok|clarity\.ms|\/api\/collect|web-pixels|wpm@|provesrc|doubleclick/i;
(async () => { const b = await chromium.launch(); const ctx = await b.newContext({ ...devices['iPhone 13'], locale: 'ja-JP' });
  await ctx.route('**/*', r => BLOCK.test(r.request().url()) ? r.abort() : r.continue());
  const p = await ctx.newPage(); const errs = []; p.on('pageerror', e => errs.push(String(e).slice(0, 100)));
  await p.goto('https://looty-japan.com/products/car-day-and-night-sun-goggles', { waitUntil: 'load', timeout: 60000 }); await p.waitForTimeout(3500);
  console.log('入れる前のエラー', errs.length, [...new Set(errs)]); await b.close(); })();
