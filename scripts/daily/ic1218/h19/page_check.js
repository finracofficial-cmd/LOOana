// 12/18 油膜除去＆撥水ガラスクリーナーの出稿: リンク先の公開ページ（iPhone 13・計測の通信は止める・カートは押さない・1ページだけ）
const { chromium, devices } = require('playwright');
const BLOCK = /facebook|fbcdn|connect\.facebook|google-analytics|googletagmanager|monorail|\/api\/collect|analytics|clarity\.ms|tiktok|doubleclick|pinterest|snapchat|bing\.com|trekkie|web-pixels/;
(async () => {
  const b = await chromium.launch();
  const ctx = await b.newContext({ ...devices['iPhone 13'] });
  await ctx.route('**/*', r => (BLOCK.test(r.request().url()) || /\/cart\/add/.test(r.request().url())) ? r.abort() : r.continue());
  const p = await ctx.newPage(); const errs = [];
  p.on('pageerror', e => errs.push(String(e).slice(0, 120)));
  const res = await p.goto('https://looty-japan.com/products/solar-powered-auto-sensor-trunk-light-high-brightness-led-cargo-lamp-universal-car-rear-modification-lighting', { waitUntil: 'domcontentloaded', timeout: 60000 });
  await p.waitForTimeout(4000);
  console.log('HTTP', res.status());
  const t = await p.evaluate(() => document.body.innerText);
  require('fs').writeFileSync(__dirname + '/page_solar_text.txt', t);
  for (const w of ['油膜除去＆撥水ガラスクリーナー', '3,980', '7,164', '150ml', 'スポンジ', '一体型', '撥水', '油膜', '凍結', '売り切れ', '在庫切れ', 'カートに追加する', '1個購入', '2個購入', '成分', '使用上の注意', '保管', 'コーティング', '持続', 'か月', 'ヶ月', '全車種', '100%', 'どんな', '発送', '営業日'])
    console.log(w, t.split(w).length - 1);
  const others = ['伸縮ガラスクリーナー', 'ワイパー', '車載ホルダー', 'インソール', 'サンバイザー', 'マルチクリーナー', '脱毛パッド', '美顔器', 'ドアポケット', '健康サンダル', '毛玉クリーナー', 'シェーバー', 'ヒートシーラー', '身だしなみ'];
  console.log('other product names / odd words', others.filter(w => t.includes(w)).map(w => w + '×' + (t.split(w).length - 1)).join('・') || 'なし');
  const btn = await p.$('product-form button[name="add"]');
  console.log('add button', !!btn, btn ? await btn.isDisabled() : null, btn ? (await btn.innerText()).trim() : null);
  console.log('page errors', errs.length, errs.slice(0, 3));
  await p.screenshot({ path: __dirname + '/page_solar_top.png' });
  await b.close();
})();
