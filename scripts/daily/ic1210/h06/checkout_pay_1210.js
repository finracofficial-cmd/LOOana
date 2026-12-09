// 12/10 07:1x（カードの注文が止まって見えたので確認）。12/02 決済画面に出る支払い方法の名前を読む（iPhone 13・計測の通信は止める・連絡先は入れない・購入しない）
const { chromium, devices } = require('playwright');
const BLOCK = /monorail|facebook\.com\/tr|connect\.facebook\.net|google-analytics|googletagmanager|analytics\.tiktok|clarity\.ms|\/api\/collect|web-pixels|wpm@|provesrc|doubleclick/i;
(async () => {
  const b = await chromium.launch(); const ctx = await b.newContext({ ...devices['iPhone 13'], deviceScaleFactor: 1, locale: 'ja-JP' });
  await ctx.route('**/*', r => BLOCK.test(r.request().url()) ? r.abort() : r.continue());
  const p = await ctx.newPage();
  await p.goto('https://looty-japan.com/products/nano-fine-fiber-defogging-and-windproof-window-cleaning-brush', { waitUntil: 'load', timeout: 60000 });
  const v = await p.evaluate(async () => { const pr = await (await fetch(location.pathname + '.js')).json(); const v = pr.variants.find(x => x.available); await fetch('/cart/add.js', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ items: [{ id: v.id, quantity: 1 }] }) }); return v.title; });
  await p.goto('https://looty-japan.com/checkout', { waitUntil: 'load', timeout: 60000 }); await p.waitForTimeout(8000);
  const txt = await p.evaluate(() => document.body.innerText.replace(/\n+/g, '\n'));
  const i = txt.search(/支払い|お支払い/); console.log('variant', v, 'url', p.url().replace(/\?.*/, ''));
  console.log('■ 決済画面の「支払い」から後の文（1,200字まで）\n' + (i >= 0 ? txt.slice(i, i + 1200) : txt.slice(0, 1200)));
  const imgs = await p.evaluate(() => [...document.querySelectorAll('img[alt], svg[aria-label]')].map(e => e.getAttribute('alt') || e.getAttribute('aria-label')).filter(Boolean));
  console.log('■ 画像・マークの名前:', [...new Set(imgs)].join(' / '));
  await p.screenshot({ path: 'checkout_pay.png', fullPage: true }); await b.close();
})();
