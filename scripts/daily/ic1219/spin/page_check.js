// 12/19 電動スピンスクラバーの出稿: リンク先の公開ページ（iPhone 13・計測の通信は止める・カートは押さない・1ページだけ）
const { chromium, devices } = require('playwright');
const BLOCK = /facebook|fbcdn|connect\.facebook|google-analytics|googletagmanager|monorail|\/api\/collect|analytics|clarity\.ms|tiktok|doubleclick|pinterest|snapchat|bing\.com|trekkie|web-pixels/;
(async () => {
  const b = await chromium.launch();
  const ctx = await b.newContext({ ...devices['iPhone 13'] });
  await ctx.route('**/*', r => (BLOCK.test(r.request().url()) || /\/cart\/add/.test(r.request().url())) ? r.abort() : r.continue());
  const p = await ctx.newPage(); const errs = [];
  p.on('pageerror', e => errs.push(String(e).slice(0, 120)));
  const res = await p.goto('https://looty-japan.com/products/long-handle-telescopic-multi-functional-electric-household-cleaning-brush', { waitUntil: 'domcontentloaded', timeout: 60000 });
  await p.waitForTimeout(4000);
  console.log('HTTP', res.status());
  const t = await p.evaluate(() => document.body.innerText);
  require('fs').writeFileSync(__dirname + '/page_spin_text.txt', t);
  for (const w of ['電動スピンスクラバー', '7,980', '14,364', '20,349', '500', '回転', '7種', '7つ', 'ヘッド', '2段階', 'USB', '充電', 'LED', 'ディスプレイ', '着脱', 'ロングハンドル', 'コードレス', '防水', 'IPX', 'バッテリー', 'リチウム', 'mAh', '連続', '分間', 'PSE', '車', '床', 'キッチン', '売り切れ', '在庫切れ', 'カートに追加する', '1個購入', '2個購入', '使用上の注意', '発送', '営業日', '全車種', '100%', 'No.1'])
    console.log(w, t.split(w).length - 1);
  const others = ['伸縮ガラスクリーナー', 'ワイパー', '車載ホルダー', 'インソール', 'サンバイザー', 'マルチクリーナー', '脱毛パッド', '美顔器', 'ドアポケット', '健康サンダル', '毛玉クリーナー', 'シェーバー', 'ヒートシーラー', 'シャワーヘッド', 'ナノバブル', '浄水', '撥水', 'トランク'];
  console.log('other product names', others.filter(w => t.includes(w)).map(w => w + '×' + (t.split(w).length - 1)).join('・') || 'なし');
  const btn = await p.$('product-form button[name="add"]');
  console.log('add button', !!btn, btn ? await btn.isDisabled() : null, btn ? (await btn.innerText()).trim() : null);
  console.log('page errors', errs.length, errs.slice(0, 3));
  await p.screenshot({ path: __dirname + '/page_spin_top.png' });
  await b.close();
})();
