// 12/06 スライド式スティック茶こしの公開ページ: 本文の文・よくある質問・まとめ買いの表示・カートに追加するボタン（計測の通信は止める）
const { chromium, devices } = require('playwright');
const BLOCK = /facebook|fbcdn|connect\.facebook|google-analytics|googletagmanager|monorail|\/api\/collect|analytics|clarity\.ms|tiktok|doubleclick|pinterest|snapchat|bing\.com|trekkie|web-pixels/;
(async () => {
  const b = await chromium.launch();
  const ctx = await b.newContext({ ...devices['iPhone 13'] });
  await ctx.route('**/*', r => BLOCK.test(r.request().url()) ? r.abort() : r.continue());
  const p = await ctx.newPage();
  await p.goto('https://looty-japan.com/products/stainless-steel-hanging-tea-strainer', { waitUntil: 'domcontentloaded', timeout: 60000 });
  await p.waitForTimeout(4000);
  // 閉じている欄（よくある質問など）を開く
  await p.evaluate(() => document.querySelectorAll('details').forEach(d => d.open = true));
  await p.waitForTimeout(800);
  const t = await p.evaluate(() => document.body.innerText);
  require('fs').writeFileSync(__dirname + '/page_teastick_text.txt', t);
  const words = ['茶こし', 'ワイパー', 'ガラスクリーナー', 'サンバイザー', '爪やすり', 'ナノ', '2個セット', '3,980', '10%', '15%', 'カートに追加する', '食洗機', '洗い', 'ステンレス', '304', '31g', 'フック'];
  for (const w of words) console.log(w, (t.split(w).length - 1));
  const btn = await p.$('product-form button[name="add"]');
  console.log('add button', !!btn, btn ? await btn.isDisabled() : null);
  await p.screenshot({ path: __dirname + '/page_teastick_top.png' });
  await b.close();
})();
