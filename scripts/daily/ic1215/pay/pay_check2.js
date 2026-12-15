// 続き: 画像として載っている支払い方法がないか（img の src・alt・位置）と、「カートに追加する」のまわりの見た目
const { chromium, devices } = require('playwright');
const BLOCK = /facebook|fbcdn|connect\.facebook|google-analytics|googletagmanager|monorail|\/api\/collect|analytics|clarity\.ms|tiktok|doubleclick|pinterest|snapchat|bing\.com|trekkie|web-pixels/;
(async () => {
  const b = await chromium.launch();
  const ctx = await b.newContext({ ...devices['iPhone 13'] });
  await ctx.route('**/*', r => BLOCK.test(r.request().url()) ? r.abort() : r.continue());
  const p = await ctx.newPage();
  await p.goto('https://looty-japan.com/products/nano-fine-fiber-defogging-and-windproof-window-cleaning-brush', { waitUntil: 'domcontentloaded', timeout: 60000 });
  await p.waitForTimeout(4000);
  const r = await p.evaluate(() => {
    const H = document.documentElement.scrollHeight;
    const imgs = [...document.querySelectorAll('img')].map(e => ({ src: (e.currentSrc || e.src || '').split('?')[0].split('/').pop(), alt: e.alt, y: Math.round(e.getBoundingClientRect().top + scrollY), w: Math.round(e.getBoundingClientRect().width) }));
    const txt = document.body.innerText;
    const i = txt.search(/決済|支払|PayPay|ペイ/);
    return { H, imgs, around: i >= 0 ? txt.slice(Math.max(0, i - 200), i + 300) : null };
  });
  require('fs').writeFileSync(__dirname + '/pay_check2_1215.txt', JSON.stringify(r, null, 1));
  console.log('H', r.H); console.log(r.around);
  for (const x of r.imgs) if (/pay|card|kessai|shiharai|payment|支払|決済/i.test(x.src + x.alt) || (x.y > 1500 && x.y < 2600)) console.log(JSON.stringify(x));
  await p.evaluate(() => { const a = document.querySelector('product-form button[name="add"]'); a && a.scrollIntoView({ block: 'center' }); });
  await p.waitForTimeout(800);
  await p.screenshot({ path: __dirname + '/pay_addbutton.png' });
  await b.close();
})();
