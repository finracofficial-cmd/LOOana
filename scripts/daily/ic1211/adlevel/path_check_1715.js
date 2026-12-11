// 12/11 17:1x 広告以外の入口（トップページ・商品一覧）から商品を開いてカートに入るか（計測の通信は止める・決済はしない・連絡先は入れない）
const { chromium, devices } = require('playwright');
const BLOCK = /facebook|fbcdn|connect\.facebook|google-analytics|googletagmanager|monorail|\/api\/collect|analytics|clarity\.ms|tiktok|doubleclick|pinterest|snapchat|bing\.com|trekkie|web-pixels/;
const START = process.argv[2];
(async () => {
  const b = await chromium.launch();
  const ctx = await b.newContext({ ...devices['iPhone 13'] });
  await ctx.route('**/*', r => BLOCK.test(r.request().url()) ? r.abort() : r.continue());
  const p = await ctx.newPage(); const adds = []; const errs = [];
  p.on('pageerror', e => errs.push(String(e).slice(0, 80)));
  p.on('response', async r => { if (/\/cart\/add/.test(r.url())) { let t = ''; try { t = (await r.text()).slice(0, 60); } catch (e) {} adds.push(r.status() + ' ' + t.replace(/\s+/g, ' ')); } });
  const now = () => new Date(Date.now() + 9 * 3600e3).toISOString().slice(11, 19);
  const res = await p.goto('https://looty-japan.com' + START, { waitUntil: 'domcontentloaded', timeout: 60000 });
  await p.waitForTimeout(5000);
  const links = await p.$$eval('a[href*="/products/"]', as => as.map(a => a.getAttribute('href')).filter(h => h && !/#/.test(h)));
  console.log(now(), '入口', START, 'status', res.status(), 'title', (await p.title()).slice(0, 40), '商品へのリンク', links.length, '本');
  if (!links.length) { await b.close(); return; }
  const a = p.locator('a[href*="/products/"]:visible').first();
  await a.scrollIntoViewIfNeeded({ timeout: 15000 }); await Promise.all([p.waitForNavigation({ waitUntil: 'domcontentloaded', timeout: 60000 }).catch(() => null), a.click({ timeout: 15000 })]);
  await p.waitForTimeout(6000);
  const title = (await p.title()).slice(0, 50); const url = p.url().replace('https://looty-japan.com', '').slice(0, 70);
  const btn = await p.$('product-form button[name="add"]');
  if (!btn) { console.log(now(), '商品ページ', url, title, '→ 商品のフォームが出ていない'); await b.close(); return; }
  const dis = await btn.isDisabled();
  await btn.scrollIntoViewIfNeeded(); await btn.click(); await p.waitForTimeout(7000);
  const cart = await p.evaluate(async () => { const r = await fetch('/cart.js'); const j = await r.json(); return [j.item_count, j.total_price]; });
  console.log(now(), '商品ページ', url, '｜ボタン disabled', dis, '｜cart', JSON.stringify(cart), '｜add:', adds.join(' | ') || 'なし', '｜エラー', errs.length);
  await b.close();
})();
