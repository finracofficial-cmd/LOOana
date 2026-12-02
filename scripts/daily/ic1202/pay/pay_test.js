// 12/02 支払い方法の表示を公開ページに仮で差し込み、見え方と「カートに追加する」が下がる幅を見る（iPhone 13・計測は止める・お店には保存しない）
// 置き場所＝まとめ買いの枠の上（カスタム Liquid ブロックをそのまま置ける場所）。iPhone 13 と iPhone SE（幅 375）で見る
const { chromium, devices } = require('playwright'); const fs = require('fs');
const BLOCK = /monorail|facebook\.com\/tr|connect\.facebook\.net|google-analytics|googletagmanager|analytics\.tiktok|clarity\.ms|\/api\/collect|web-pixels|wpm@|provesrc|doubleclick/i;
const HTML = fs.readFileSync(__dirname + '/pay_block.html', 'utf8');
const URLS = { glass: 'https://looty-japan.com/products/nano-fine-fiber-defogging-and-windproof-window-cleaning-brush', visor: 'https://looty-japan.com/products/car-day-and-night-sun-goggles' };
const DEV = { iphone13: devices['iPhone 13'], iphoneSE: devices['iPhone SE'] };
(async () => {
  const b = await chromium.launch();
  for (const [key, url] of Object.entries(URLS)) for (const [dk, dev] of Object.entries(DEV)) { const pos = 'A';
    const ctx = await b.newContext({ ...dev, locale: 'ja-JP' });
    await ctx.route('**/*', r => BLOCK.test(r.request().url()) ? r.abort() : r.continue());
    const p = await ctx.newPage(); await p.goto(url, { waitUntil: 'load', timeout: 60000 }); await p.waitForTimeout(4000);
    const r = await p.evaluate(({ HTML, pos }) => {
      const want = ['Visa', 'Mastercard', 'JCB', 'American Express', 'Apple Pay', 'Google Pay'];
      const svgs = [...document.querySelectorAll('.footer__payment svg')].filter(s => want.includes((s.querySelector('title') || {}).textContent));
      const icons = want.map(w => svgs.find(s => (s.querySelector('title') || {}).textContent === w)).filter(Boolean).map(s => s.outerHTML).join('');
      const btn = document.querySelector('product-form button[name="add"]'); const before = Math.round(btn.getBoundingClientRect().top + scrollY);
      const cont = document.querySelector('.product__info-container'); let blk = btn; while (blk.parentElement !== cont) blk = blk.parentElement;
      const wrap = document.createElement('div'); wrap.innerHTML = HTML.replace('__ICONS__', icons);
      if (pos === 'A') cont.insertBefore(wrap, blk); else { const f = btn.closest('product-form'); f.parentElement.insertBefore(wrap, f); }
      const after = Math.round(btn.getBoundingClientRect().top + scrollY); const box = wrap.getBoundingClientRect();
      return { iconsFound: svgs.length, before, after, blockTop: Math.round(box.top + scrollY), blockH: Math.round(box.height), lines: Math.round(wrap.querySelector('.looty-pay__row').getBoundingClientRect().height) };
    }, { HTML, pos });
    console.log(key, dk, pos, JSON.stringify(r));
    await p.evaluate(y => scrollTo(0, y), r.blockTop - 380); await p.waitForTimeout(600);
    await p.screenshot({ path: `pay_${key}_${dk}.png` }); await ctx.close();
  }
  await b.close();
})();
