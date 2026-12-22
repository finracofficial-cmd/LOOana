// 12/22 14時台: カートの少なかった2ページ（ナノガラス脱毛パッド・W固定スマホ車載ホルダー）を1回ずつ開く。
// 店には何も保存しない・カートへの送信は止める・計測の通信は止める。
const { chromium, devices } = require('playwright');
const S = process.argv[2];
const IG = 'Mozilla/5.0 (iPhone; CPU iPhone OS 18_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Mobile/22B83 Instagram 359.0.0.59.89 (iPhone14,5; iOS 18_1; ja_JP; ja; scale=3.00; 1170x2532; 665236765)';
(async () => {
  const b = await chromium.launch(); const out = [];
  for (const [nm, extra, H] of [['ナノガラス脱毛パッド・Instagram のアプリ内', { userAgent: IG }, 'washable-reusable-fuzz-remover'], ['W固定スマホ車載ホルダー・Instagram のアプリ内', { userAgent: IG }, 'vacuum-adsorption-car-mobile-phone-folding-360-rotating-suction-cup-bracket']]) {
    const c = await b.newContext({ ...devices['iPhone 13'], ...extra });
    let addReq = 0, n429 = 0;
    await c.route('**/*', r => {
      const u = r.request().url();
      if (/\/cart\/add/.test(u)) { addReq++; return r.abort(); }
      if (/facebook|fbevents|google-analytics|googletagmanager|clarity\.ms|monorail|\/api\/collect|tiktok|pinterest|doubleclick/.test(u)) return r.abort();
      return r.continue();
    });
    const p = await c.newPage(); const errs = {};
    p.on('pageerror', e => { const k = String(e).slice(0, 90); errs[k] = (errs[k] || 0) + 1; });
    p.on('response', r => { if (r.status() === 429) n429++; });
    const t0 = Date.now();
    const resp = await p.goto('https://looty-japan.com/products/' + H, { waitUntil: 'domcontentloaded', timeout: 60000 });
    const dcl = Date.now() - t0; await p.waitForTimeout(3000);
    if (S) await p.screenshot({ path: `${S}/${H.slice(0, 8)}_top.png` });
    await p.waitForTimeout(5000);
    const r = await p.evaluate(() => {
      const cover = [[195, 100], [195, 330], [195, 600]].map(([x, y]) => { const e = document.elementFromPoint(x, y); return e ? e.tagName + '.' + String(e.className).slice(0, 50) : null; });
      const imgs = [...document.querySelectorAll('.product__media img, media-gallery img')].slice(0, 3).map(i => i.complete && i.naturalWidth > 0);
      const btn = [...document.querySelectorAll('button[name="add"]')].find(x => x.offsetParent); let bi = null;
      if (btn) { btn.scrollIntoView({ block: 'center' }); const q = btn.getBoundingClientRect(); const t = document.elementFromPoint(q.left + q.width / 2, q.top + q.height / 2); bi = { text: btn.innerText.trim().slice(0, 20), disabled: btn.disabled, covered: !(t === btn || btn.contains(t)), y: Math.round(q.top + scrollY) }; }
      const lcp = performance.getEntriesByType('paint').map(e => e.name + ' ' + Math.round(e.startTime));
      return { cover, imgs, bi, lcp, price: (document.querySelector('.price__sale .price-item--sale') || {}).innerText, h: document.documentElement.scrollHeight, title: document.title.slice(0, 40), video: document.querySelectorAll('video').length };
    });
    const btn = p.locator('button[name="add"]:visible').first();
    await btn.click({ timeout: 8000 }).catch(e => { r.click = String(e).slice(0, 80); });
    await p.waitForTimeout(2000);
    out.push(`■ ${nm}: HTTP ${resp.status()}・表示の準備 ${dcl}ms・${r.lcp.join('・')}・429 が ${n429}件\n  画面の上に重なる物: ${JSON.stringify(r.cover)}\n  画像の読み込み: ${r.imgs}・動画 ${r.video}・値段 ${r.price}・ページの長さ ${r.h}\n  ボタン: ${JSON.stringify(r.bi)}・押したらカートへの送信 ${addReq}回（途中で止めた）${r.click || ''}\n  エラー: ${JSON.stringify(errs)}`);
    await c.close(); await new Promise(z => setTimeout(z, 8000));
  }
  console.log(out.join('\n')); require('fs').writeFileSync(__dirname + '/page_check_1415.txt', out.join('\n') + '\n'); await b.close();
})();
