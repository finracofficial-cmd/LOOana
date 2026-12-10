// 12/11 02:1x 間をあけて1回だけ「カートに追加する」→ /cart/add.js の最初の返事が 429（接続の確認の画面）か 200 かを見る（計測の通信は止める・決済はしない）
const { chromium, devices } = require('playwright');
const BLOCK = /facebook|fbcdn|connect\.facebook|google-analytics|googletagmanager|monorail|\/api\/collect|analytics|clarity\.ms|tiktok|doubleclick|pinterest|snapchat|bing\.com|trekkie|web-pixels/;
const H = process.argv[2];
(async () => {
  const b = await chromium.launch();
  const ctx = await b.newContext({ ...devices['iPhone 13'] });
  await ctx.route('**/*', r => BLOCK.test(r.request().url()) ? r.abort() : r.continue());
  const p = await ctx.newPage(); const adds = [];
  p.on('response', async r => { if (/\/cart\/add/.test(r.url())) { let t = ''; try { t = (await r.text()).slice(0, 60); } catch (e) {} adds.push(r.status() + ' ' + t.replace(/\s+/g, ' ')); } });
  const res = await p.goto('https://looty-japan.com/products/' + H, { waitUntil: 'domcontentloaded', timeout: 60000 });
  await p.waitForTimeout(6000);
  const btn = await p.$('product-form button[name="add"]');
  if (!btn) { console.log(new Date(Date.now() + 9 * 3600e3).toISOString().slice(11, 19), H.slice(0, 30), 'status', res.status(), 'title', (await p.title()).slice(0, 60), '→ 商品のフォームが出ていない'); await b.close(); return; }
  await btn.scrollIntoViewIfNeeded(); await btn.click(); await p.waitForTimeout(7000);
  const cart = await p.evaluate(async () => { const r = await fetch('/cart.js'); const j = await r.json(); return [j.item_count, j.total_price]; });
  console.log(new Date(Date.now() + 9 * 3600e3).toISOString().slice(11, 19), H.slice(0, 30), 'status', res.status(), 'cart', JSON.stringify(cart), '| add:', adds.join(' | ') || 'なし');
  await b.close();
})();
