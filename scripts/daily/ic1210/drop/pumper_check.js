// 12/10 まとめ買い割引（Pumper）の設定が 10:00:06 に更新 → その後の注文が11件続けて1個 → 枠で「2個購入」を選んでカートに入れ、カートの値段に10%OFFが付くかを確かめる（計測の通信は止める・購入はしない）
const { chromium, devices } = require('playwright');
const BLOCK = /monorail|facebook\.com\/tr|connect\.facebook\.net|google-analytics|googletagmanager|analytics\.tiktok|clarity\.ms|\/api\/collect|web-pixels|wpm@|provesrc|doubleclick/;
const PAGES = ['nano-fine-fiber-defogging-and-windproof-window-cleaning-brush', 'washable-reusable-fuzz-remover', 'car-day-and-night-sun-goggles'];
(async () => {
  const b = await chromium.launch();
  for (const h of PAGES) {
    const ctx = await b.newContext({ ...devices['iPhone 13'] });
    await ctx.route('**/*', r => BLOCK.test(r.request().url()) ? r.abort() : r.continue());
    const p = await ctx.newPage();
    try {
      await p.goto('https://looty-japan.com/products/' + h, { waitUntil: 'domcontentloaded', timeout: 60000 });
      await p.waitForTimeout(5000);
      const has = await p.locator('.pumper_block').count();
      const t = p.locator('.pumper_block .basic-tier-mount__left', { hasText: '2個購入' }).first();
      await t.scrollIntoViewIfNeeded(); await t.click(); await p.waitForTimeout(1500);
      const box = (await p.evaluate(() => (document.querySelector('.pumper_block') || {}).innerText || '')).replace(/\s+/g, ' ').slice(0, 160);
      const btn = p.locator('form[action*="/cart/add"] button[type=submit], button[name=add]').first();
      await btn.scrollIntoViewIfNeeded(); await btn.click(); await p.waitForTimeout(4000);
      const cart = await p.evaluate(async () => { const r = await fetch('/cart.js'); const j = await r.json(); return { items: j.items.map(i => [i.title.slice(0, 30), i.quantity, i.final_line_price]), total: j.total_price, disc: j.total_discount, apps: (j.cart_level_discount_applications || []).map(d => d.title) }; });
      console.log(h, '| 枠', has, '|', box, '| カート', JSON.stringify(cart));
    } catch (e) { console.log(h, 'ERR', String(e).slice(0, 150)); }
    await ctx.close();
  }
  await b.close();
})();
