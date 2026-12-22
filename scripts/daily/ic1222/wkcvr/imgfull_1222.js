// 12/22 4-in-1マルチクリーナーのページで、画像の「画面の高さに制限」を外した場合の見え方を確認用ブラウザで試す（お店には保存されない・計測は止める・何も押さない）
const { chromium, devices } = require('playwright'); const S = process.argv[2];
(async () => { const b = await chromium.launch(); const c = await b.newContext({ ...devices['iPhone 13'], deviceScaleFactor: 1 });
 await c.route('**/*', r => { const u = r.request().url(); return /facebook|google|clarity|analytics|monorail|tiktok|web-pixels|\/cart\/|produce_batch|trekkie/i.test(u) ? r.abort() : r.continue(); });
 const p = await c.newPage(); const r = await p.goto('https://looty-japan.com/products/portable-small-wireless-mini-dust-blower', { waitUntil: 'domcontentloaded', timeout: 40000 });
 await p.waitForTimeout(5000);
 const m = () => p.evaluate(() => { const q = s => { const e = document.querySelector(s); if (!e) return null; const x = e.getBoundingClientRect(); return { y: Math.round(x.top + scrollY), w: Math.round(x.width), h: Math.round(x.height) }; };
  return { vh: innerHeight, img: q('.product__media-item.is-active .media img'), title: q('.product__title h1'), pumper: q('.pumper_block'), add: q('.product-form__submit') }; });
 console.log('HTTP', r.status(), '今', JSON.stringify(await m())); await p.screenshot({ path: S + '/fz_now.png' });
 await p.addStyleTag({ content: '.product-media-container.constrain-height{--constrained-min-height:0 !important} .product-media-container.constrain-height{width:100% !important}' });
 await p.evaluate(() => document.querySelectorAll('.product-media-container.constrain-height').forEach(e => e.classList.remove('constrain-height')));
 await p.waitForTimeout(1200); console.log('制限なし', JSON.stringify(await m())); await p.screenshot({ path: S + '/fz_full.png' }); await b.close(); })();
