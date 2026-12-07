// 12/08 ナノガラス爪やすりの公開ページ: 12/07 に来訪 86・カート 0 → 選べる色・値段・「カートに追加する」が押せるか（計測の通信は止める）
const { chromium, devices } = require('playwright');
const BLOCK = /facebook|fbcdn|connect\.facebook|google-analytics|googletagmanager|monorail|\/api\/collect|analytics|clarity\.ms|tiktok|doubleclick|pinterest|snapchat|bing\.com|trekkie|web-pixels/;
(async () => {
  const b = await chromium.launch();
  const ctx = await b.newContext({ ...devices['iPhone 13'] });
  await ctx.route('**/*', r => BLOCK.test(r.request().url()) ? r.abort() : r.continue());
  const p = await ctx.newPage(); const errs = [];
  p.on('pageerror', e => errs.push(String(e).slice(0, 120)));
  await p.goto('https://looty-japan.com/products/crystal-combination-glass-nail-file', { waitUntil: 'domcontentloaded', timeout: 60000 });
  await p.waitForTimeout(4000);
  const t = await p.evaluate(() => document.body.innerText);
  require('fs').writeFileSync(__dirname + '/page_nail_text.txt', t);
  for (const w of ['爪やすり', '3,980', 'ブラック', '透明', '売り切れ', 'カートに追加する', '在庫切れ']) console.log(w, t.split(w).length - 1);
  const btn = await p.$('product-form button[name="add"]');
  console.log('add button', !!btn, btn ? await btn.isDisabled() : null, btn ? (await btn.innerText()).trim() : null);
  const vid = await p.evaluate(() => { const i = document.querySelector('form[action*="/cart/add"] [name="id"]'); return i ? i.value : null; });
  console.log('variant id in form', vid);
  if (btn && !(await btn.isDisabled())) {
    await btn.click(); await p.waitForTimeout(3000);
    const cart = await p.evaluate(async () => { const r = await fetch('/cart.js'); const j = await r.json(); return j.items.map(i => [i.title, i.quantity, i.price]); });
    console.log('cart after click', JSON.stringify(cart));
  }
  console.log('page errors', errs.length, errs.slice(0, 5));
  await p.screenshot({ path: __dirname + '/page_nail_top.png' });
  await b.close();
})();
