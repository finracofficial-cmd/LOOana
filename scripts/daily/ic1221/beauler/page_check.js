// 12/21 ホットビューラーの出稿: リンク先の公開ページ（iPhone 13・計測の通信は止める・カートは押さない・1ページだけ）
const { chromium, devices } = require('playwright');
const BLOCK = /facebook|fbcdn|connect\.facebook|google-analytics|googletagmanager|monorail|\/api\/collect|analytics|clarity\.ms|tiktok|doubleclick|pinterest|snapchat|bing\.com|trekkie|web-pixels/;
(async () => {
  const b = await chromium.launch();
  const ctx = await b.newContext({ ...devices['iPhone 13'] });
  await ctx.route('**/*', r => (BLOCK.test(r.request().url()) || /\/cart\/add/.test(r.request().url())) ? r.abort() : r.continue());
  const p = await ctx.newPage(); const errs = [];
  p.on('pageerror', e => errs.push(String(e).slice(0, 120)));
  const res = await p.goto('https://looty-japan.com/products/cross-border-kimjeong-electric-eyelash-curler-portable', { waitUntil: 'domcontentloaded', timeout: 60000 });
  await p.waitForTimeout(4000);
  console.log('HTTP', res.status());
  const t = await p.evaluate(() => document.body.innerText);
  require('fs').writeFileSync(__dirname + '/page_beauler_text.txt', t);
  for (const w of ['ホットビューラー', '3,980', '7,164', '10,149', '40℃', '50℃', '60℃', '40°C', '34mm', 'シリコン', 'レバー', '充電', 'USB', '電池', 'バッテリー', '連続', '分', 'やけど', '火傷', '注意', 'まぶた', '目元', 'オレンジ', 'ピンク', 'パープル', 'ホワイト', '重さ', 'サイズ'])
    console.log(w, t.split(w).length - 1);
  const others = ['伸縮ガラスクリーナー', 'ワイパー', 'クリーナー', 'ホルダー', '車載ホルダー', 'インソール', 'サンバイザー', 'マルチクリーナー', '脱毛パッド', '美顔器', 'ドアポケット', '健康サンダル', '毛玉クリーナー', 'シェーバー', 'ヒートシーラー', 'シャワーヘッド', 'ナノバブル', 'スピンスクラバー', '撥水', 'トランク', 'ワックス洗車ブラシ'];
  console.log('other product names', others.filter(w => t.includes(w)).map(w => w + '×' + (t.split(w).length - 1)).join('・') || 'なし');
  const btn = await p.$('product-form button[name="add"]');
  console.log('add button', !!btn, btn ? await btn.isDisabled() : null, btn ? (await btn.innerText()).trim() : null);
  console.log('page errors', errs.length, errs.slice(0, 3));
  await p.screenshot({ path: __dirname + '/page_beauler_top.png' });
  await b.close();
})();
