// 12/16 静電気ペット毛取りグローブの出稿: リンク先の公開ページ（iPhone 13・計測の通信は止める・カートは押さない）
const { chromium, devices } = require('playwright');
const BLOCK = /facebook|fbcdn|connect\.facebook|google-analytics|googletagmanager|monorail|\/api\/collect|analytics|clarity\.ms|tiktok|doubleclick|pinterest|snapchat|bing\.com|trekkie|web-pixels/;
(async () => {
  const b = await chromium.launch();
  const ctx = await b.newContext({ ...devices['iPhone 13'] });
  await ctx.route('**/*', r => BLOCK.test(r.request().url()) ? r.abort() : r.continue());
  const p = await ctx.newPage(); const errs = [];
  p.on('pageerror', e => errs.push(String(e).slice(0, 120)));
  const res = await p.goto('https://looty-japan.com/products/pet-hair-remover-mitt-pet-hair-remover-gloves-deshedding-brush-glove-for-dog-cat-rabbit-with-long-short-curly-hair', { waitUntil: 'domcontentloaded', timeout: 60000 });
  await p.waitForTimeout(4000);
  console.log('HTTP', res.status());
  const t = await p.evaluate(() => document.body.innerText);
  require('fs').writeFileSync(__dirname + '/page_petglove_text.txt', t);
  for (const w of ['静電気ペット毛取りグローブ', '3,980', '1個入り', '24', '18cm', '5mm', '水洗い', '静電気', '売り切れ', '在庫切れ', 'カートに追加する', '2個購入', '全ての毛', '100%', 'どんな'])
    console.log(w, t.split(w).length - 1);
  const others = ['ガラスクリーナー', 'ワイパー', '車載ホルダー', 'インソール', 'サンバイザー', 'マルチクリーナー', '脱毛パッド', '美顔器', 'ドアポケット', '健康サンダル', '毛玉クリーナー', '防寒グローブ', '家事手袋'];
  console.log('other product names', others.filter(w => t.includes(w)).join('・') || 'なし');
  const btn = await p.$('product-form button[name="add"]');
  console.log('add button', !!btn, btn ? await btn.isDisabled() : null, btn ? (await btn.innerText()).trim() : null);
  console.log('page errors', errs.length, errs.slice(0, 3));
  await p.screenshot({ path: __dirname + '/page_petglove_top.png' });
  await b.close();
})();
