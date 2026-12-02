// 12/02 ワイパーリフレッシュツールの公開ページ: 本文にほかの商品の文がないか・値段・カートに追加するボタン（計測の通信は止める）
const { chromium, devices } = require('playwright');
const BLOCK = /facebook|fbcdn|connect\.facebook|google-analytics|googletagmanager|monorail|\/api\/collect|analytics|clarity\.ms|tiktok|doubleclick|pinterest|snapchat|bing\.com|trekkie|web-pixels/;
(async () => {
  const b = await chromium.launch();
  const ctx = await b.newContext({ ...devices['iPhone 13'] });
  await ctx.route('**/*', r => BLOCK.test(r.request().url()) ? r.abort() : r.continue());
  const p = await ctx.newPage();
  await p.goto('https://looty-japan.com/products/car-wiper-hole-protective-cover-dirt-proof-cover', { waitUntil: 'domcontentloaded', timeout: 60000 });
  await p.waitForTimeout(4000);
  const t = await p.evaluate(() => document.body.innerText);
  require('fs').writeFileSync(__dirname + '/page_refresh_text.txt', t);
  const words = ['水切り', 'ワイド', 'ガラスクリーナー', 'レインガード', 'サンバイザー', 'シリコン', 'ノーズ', 'ナノ', 'インソール', 'リフレッシュツール', '3個入り', '研磨', '粗目', 'カートに追加する', '3,980', '¥3,980'];
  for (const w of words) console.log(w, (t.split(w).length - 1));
  const btn = await p.$('product-form button[name="add"]');
  console.log('add button', !!btn, btn ? await btn.isDisabled() : null);
  await p.screenshot({ path: __dirname + '/page_refresh_top.png' });
  await b.close();
})();
