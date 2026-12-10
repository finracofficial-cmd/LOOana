// 12/11 01:5x 1回だけ商品ページを開き、400番台・500番台で返った通信を数える（こちらの確認用ブラウザが制限されているだけかを見る。計測の通信は止める・決済はしない）
const { chromium, devices } = require('playwright');
const BLOCK = /facebook|fbcdn|connect\.facebook|google-analytics|googletagmanager|monorail|\/api\/collect|analytics|clarity\.ms|tiktok|doubleclick|pinterest|snapchat|bing\.com|trekkie|web-pixels/;
(async () => {
  const b = await chromium.launch();
  const ctx = await b.newContext({ ...devices['iPhone 13'] });
  await ctx.route('**/*', r => BLOCK.test(r.request().url()) ? r.abort() : r.continue());
  const p = await ctx.newPage(); const bad = []; let n = 0; const errs = [];
  p.on('response', r => { n++; if (r.status() >= 400) bad.push(r.status() + ' ' + r.url().replace(/\?.*/, '').slice(0, 110)); });
  p.on('pageerror', e => errs.push(String(e).slice(0, 120)));
  const res = await p.goto('https://looty-japan.com/products/washable-reusable-fuzz-remover', { waitUntil: 'load', timeout: 60000 });
  await p.waitForTimeout(8000);
  const st = await p.evaluate(() => ({ pf: !!customElements.get('product-form'), btn: !!document.querySelector('product-form button[name="add"]'), title: document.title.slice(0, 40) }));
  console.log(new Date(Date.now() + 9 * 3600e3).toISOString().slice(11, 19), 'status', res.status(), JSON.stringify(st), 'responses', n, 'bad', bad.length);
  for (const x of [...new Set(bad)].slice(0, 15)) console.log('  ', x);
  console.log('  pageerrors', errs.length, [...new Set(errs)].join(' || ').slice(0, 400));
  await b.close();
})();
