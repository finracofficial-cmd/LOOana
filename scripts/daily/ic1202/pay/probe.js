// 12/02 支払い方法の表示を入れる場所を調べる（iPhone 13・計測は止める）
const { chromium, devices } = require('playwright');
const BLOCK = /monorail|facebook\.com\/tr|connect\.facebook\.net|google-analytics|googletagmanager|analytics\.tiktok|clarity\.ms|\/api\/collect|web-pixels|wpm@|provesrc|doubleclick/i;
(async () => {
  const b = await chromium.launch(); const ctx = await b.newContext({ ...devices['iPhone 13'], deviceScaleFactor: 1, locale: 'ja-JP' });
  await ctx.route('**/*', r => BLOCK.test(r.request().url()) ? r.abort() : r.continue());
  const p = await ctx.newPage();
  await p.goto('https://looty-japan.com/products/nano-fine-fiber-defogging-and-windproof-window-cleaning-brush', { waitUntil: 'load', timeout: 60000 }); await p.waitForTimeout(4000);
  const info = await p.evaluate(() => {
    const btn = document.querySelector('product-form button[name="add"]');
    const cont = document.querySelector('.product__info-container') || btn.closest('section');
    let blk = btn; while (blk.parentElement && blk.parentElement !== cont) blk = blk.parentElement;
    const kids = [...cont.children].map(e => ({ tag: e.tagName, cls: (e.className || '').toString().slice(0, 60), id: e.id, top: Math.round(e.getBoundingClientRect().top + scrollY), h: Math.round(e.getBoundingClientRect().height), txt: (e.innerText || '').replace(/\s+/g, ' ').slice(0, 40), isBtn: e === blk }));
    const pay = document.querySelector('.list-payment, .footer__payment, ul[class*="payment"]');
    const icons = pay ? [...pay.querySelectorAll('svg')].map(s => (s.querySelector('title') || {}).textContent || s.getAttribute('aria-labelledby')) : [];
    return { contCls: cont.className, kids, payCls: pay && pay.className, icons, btnTop: Math.round(btn.getBoundingClientRect().top + scrollY) };
  });
  console.log(JSON.stringify(info, null, 1)); await b.close();
})();
