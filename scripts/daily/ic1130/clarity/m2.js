const { chromium, devices } = require('playwright');
(async () => {
  const b = await chromium.launch(); const ctx = await b.newContext({ ...devices['iPhone 13'] }); const page = await ctx.newPage();
  await page.route('**/*', r => /monorail|facebook|fbevents|clarity\.ms|google-analytics|googletagmanager|tiktok|\/api\/collect|web-pixels|trekkie|analytics/.test(r.request().url()) ? r.abort() : r.continue());
  await page.goto(process.argv[2], { waitUntil: 'load', timeout: 60000 }); await page.waitForTimeout(6000);
  const out = await page.evaluate(() => {
    const H = document.documentElement.scrollHeight;
    const pct = e => e ? +(((e.getBoundingClientRect().top + window.scrollY) / H) * 100).toFixed(1) : null;
    const txt = t => { const c = [...document.querySelectorAll('body *')].filter(e => !e.closest('script,style') && e.childElementCount === 0 && e.textContent.includes(t)); return c.length ? pct(c[0]) : null; };
    const at = p => { const y = H * p / 100; const els = [...document.querySelectorAll('main *')].filter(e => { const r = e.getBoundingClientRect(); const t = r.top + window.scrollY; return t <= y && t + r.height >= y && e.childElementCount === 0 && (e.textContent || '').trim().length > 3; }); return els.slice(-2).map(e => (e.textContent || '').trim().slice(0, 40)); };
    return { H, bundle1: txt('1個購入'), bundle2: txt('2個購入'), addToCart: pct(document.querySelector('button[name="add"]')), reviewsWidget: pct(document.querySelector('.jdgm-rev-widg, #judgeme_product_reviews')), related: pct(document.querySelector('product-recommendations')),
      at24: at(23.8), at15: at(15), at50: at(50) };
  });
  console.log(JSON.stringify(out)); await b.close();
})();
