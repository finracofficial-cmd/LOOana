// 12/09 車用フロントガラス凍結防止カバーの公開ページ: 本文・よくある質問・まとめ買いの表示・カートに追加するボタン（計測の通信は止める）
const { chromium, devices } = require('playwright');
const BLOCK = /facebook|fbcdn|connect\.facebook|google-analytics|googletagmanager|monorail|\/api\/collect|analytics|clarity\.ms|tiktok|doubleclick|pinterest|snapchat|bing\.com|trekkie|web-pixels/;
(async () => {
  const b = await chromium.launch();
  const ctx = await b.newContext({ ...devices['iPhone 13'] });
  await ctx.route('**/*', r => BLOCK.test(r.request().url()) ? r.abort() : r.continue());
  const p = await ctx.newPage();
  await p.goto('https://looty-japan.com/products/magnetic-anti-frost-and-anti-freeze-snow-cover-for-automobile-snow-gear-in-winter', { waitUntil: 'domcontentloaded', timeout: 60000 });
  await p.waitForTimeout(4000);
  await p.evaluate(() => document.querySelectorAll('details').forEach(d => d.open = true));
  await p.waitForTimeout(800);
  const t = await p.evaluate(() => document.body.innerText);
  require('fs').writeFileSync(__dirname + '/page_frost_text_2105.txt', t);
  const words = ['凍結防止カバー', 'ワイパー', 'ガラスクリーナー', 'サンバイザー', '爪やすり', 'ナノ', 'チェア', 'ディスペンサー', '4,980', '10%', '15%', 'カートに追加する', 'マグネット', '磁石', '裏起毛', '220', '486', 'ドア', '固定'];
  for (const w of words) console.log(w, (t.split(w).length - 1));
  const btn = await p.$('product-form button[name="add"]');
  console.log('add button', !!btn, btn ? await btn.isDisabled() : null);
  if (btn) { await btn.click(); await p.waitForTimeout(2500);
    const cart = await p.evaluate(async () => (await fetch('/cart.js')).json());
    console.log('cart', cart.item_count, cart.total_price, cart.items.map(i => i.title + ' x' + i.quantity).join(' / ')); }
  await p.screenshot({ path: __dirname + '/page_frost_top_2105.png' });
  await b.close();
})();
