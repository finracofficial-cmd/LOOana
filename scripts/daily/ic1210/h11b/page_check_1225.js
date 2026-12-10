// 12/10 12:2x 11時台に広告の商品の注文が 0件 → 主な4ページで「カートに追加する」→ カートに入るか（計測の通信は止める・決済はしない）
const { chromium, devices } = require('playwright');
const BLOCK = /facebook|fbcdn|connect\.facebook|google-analytics|googletagmanager|monorail|\/api\/collect|analytics|clarity\.ms|tiktok|doubleclick|pinterest|snapchat|bing\.com|trekkie|web-pixels/;
const PAGES = ['nano-fine-fiber-defogging-and-windproof-window-cleaning-brush', 'washable-reusable-fuzz-remover', 'vacuum-adsorption-car-mobile-phone-folding-360-rotating-suction-cup-bracket', 'car-day-and-night-sun-goggles'];
(async () => {
  const b = await chromium.launch();
  for (const h of PAGES) {
    const ctx = await b.newContext({ ...devices['iPhone 13'] });
    await ctx.route('**/*', r => BLOCK.test(r.request().url()) ? r.abort() : r.continue());
    const p = await ctx.newPage(); const errs = [];
    p.on('pageerror', e => errs.push(String(e).slice(0, 100)));
    const res = await p.goto('https://looty-japan.com/products/' + h, { waitUntil: 'domcontentloaded', timeout: 60000 });
    await p.waitForTimeout(3500);
    const btn = await p.$('product-form button[name="add"]');
    let cart = null;
    if (btn && !(await btn.isDisabled())) {
      await btn.click(); await p.waitForTimeout(3000);
      cart = await p.evaluate(async () => { const r = await fetch('/cart.js'); const j = await r.json(); return [j.item_count, j.total_price]; });
    }
    console.log(h.slice(0, 40), 'status', res.status(), 'button', !!btn, btn ? await btn.isDisabled() : null, 'cart', JSON.stringify(cart), 'errors', errs.length);
    await ctx.close();
  }
  await b.close();
})();
