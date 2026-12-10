// 12/11 02:0x 2WAY防眩サンバイザーのページで「カートに追加する」を押してもカートが 0 だった（page_check_0155）→ くわしく確かめる（計測の通信は止める・決済はしない）
const { chromium, devices } = require('playwright');
const BLOCK = /facebook|fbcdn|connect\.facebook|google-analytics|googletagmanager|monorail|\/api\/collect|analytics|clarity\.ms|tiktok|doubleclick|pinterest|snapchat|bing\.com|trekkie|web-pixels/;
(async () => {
  const b = await chromium.launch();
  for (let run = 1; run <= 3; run++) {
    const ctx = await b.newContext({ ...devices['iPhone 13'] });
    await ctx.route('**/*', r => BLOCK.test(r.request().url()) ? r.abort() : r.continue());
    const p = await ctx.newPage(); const errs = []; const adds = [];
    p.on('pageerror', e => errs.push(String(e).slice(0, 160)));
    p.on('response', async r => { if (/\/cart\/add/.test(r.url())) { let t = ''; try { t = (await r.text()).slice(0, 300); } catch (e) {} adds.push(r.status() + ' ' + r.url().slice(0, 80) + ' ' + t.replace(/\s+/g, ' ')); } });
    const res = await p.goto('https://looty-japan.com/products/car-day-and-night-sun-goggles', { waitUntil: 'domcontentloaded', timeout: 60000 });
    await p.waitForTimeout(run === 1 ? 3500 : 8000);
    const info = await p.evaluate(() => {
      const f = document.querySelector('product-form form'); const id = f && f.querySelector('input[name="id"]');
      const btn = document.querySelector('product-form button[name="add"]');
      return { variantId: id && id.value, idDisabled: id && id.disabled, btnText: btn && btn.innerText.trim().slice(0, 30), btnDisabled: btn && btn.disabled, price: (document.querySelector('.price-item--sale, .price-item') || {}).innerText };
    });
    const btn = await p.$('product-form button[name="add"]');
    await btn.scrollIntoViewIfNeeded(); await btn.click(); await p.waitForTimeout(run === 1 ? 3000 : 7000);
    const cart = await p.evaluate(async () => { const r = await fetch('/cart.js'); const j = await r.json(); return [j.item_count, j.total_price, j.items.map(i => i.variant_title)]; });
    const errTxt = await p.evaluate(() => { const e = document.querySelector('.product-form__error-message-wrapper:not([hidden]) .product-form__error-message'); return e ? e.innerText.trim().slice(0, 120) : null; });
    console.log('run', run, 'status', res.status(), JSON.stringify(info), 'cart', JSON.stringify(cart), 'formError', errTxt);
    console.log('   add responses:', adds.length ? adds.join(' | ') : 'なし');
    console.log('   pageerrors:', errs.length, [...new Set(errs)].join(' || ').slice(0, 700));
    await ctx.close();
  }
  // 商品の公開データ（在庫の有無）
  const ctx = await b.newContext(); const p = await ctx.newPage();
  const r = await p.goto('https://looty-japan.com/products/car-day-and-night-sun-goggles.js'); const j = JSON.parse(await r.text());
  console.log('product.js: available', j.available, 'variants', j.variants.map(v => [v.id, v.title, v.available, v.price]).map(x => x.join('/')).join(' , '));
  await b.close();
})();
