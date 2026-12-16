// 12/16 健康サンダルv2 の出稿: リンク先の公開ページ（iPhone 13・計測の通信は止める・カートは押さない）
const { chromium, devices } = require('playwright');
const BLOCK = /facebook|fbcdn|connect\.facebook|google-analytics|googletagmanager|monorail|\/api\/collect|analytics|clarity\.ms|tiktok|doubleclick|pinterest|snapchat|bing\.com|trekkie|web-pixels/;
(async () => {
  const b = await chromium.launch();
  const ctx = await b.newContext({ ...devices['iPhone 13'] });
  await ctx.route('**/*', r => BLOCK.test(r.request().url()) ? r.abort() : r.continue());
  const p = await ctx.newPage(); const errs = [];
  p.on('pageerror', e => errs.push(String(e).slice(0, 120)));
  const res = await p.goto('https://looty-japan.com/products/slippers-womens-summer-home-is-light-and-comfortable', { waitUntil: 'domcontentloaded', timeout: 60000 });
  await p.waitForTimeout(4000);
  console.log('HTTP', res.status());
  const t = await p.evaluate(() => document.body.innerText);
  require('fs').writeFileSync(__dirname + '/page_sandal_text.txt', t);
  for (const w of ['健康サンダル', '4,980', 'ブラック', 'グリーン', 'グレー', 'モカ', 'ピンク', '売り切れ', '在庫切れ', 'カートに追加する', '2個購入'])
    console.log(w, t.split(w).length - 1);
  const others = ['ガラスクリーナー', 'ワイパー', '車載ホルダー', 'インソール', 'サンバイザー', 'マルチクリーナー', '脱毛パッド', '美顔器', 'ドアポケット', 'リカバリーサンダル', '肉球サンダル'];
  console.log('other product names', others.filter(w => t.includes(w)).join('・') || 'なし');
  const btn = await p.$('product-form button[name="add"]');
  console.log('add button', !!btn, btn ? await btn.isDisabled() : null, btn ? (await btn.innerText()).trim() : null);
  console.log('page errors', errs.length, errs.slice(0, 3));
  await p.screenshot({ path: __dirname + '/page_sandal_top.png' });
  await b.close();
})();
