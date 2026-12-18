// 12/18 21時台 ユーザー「サイト全体の cvr をあげるためのチェックをしてほしい」
// 来訪の多い商品ページを iPhone 13 で開き、表示の速さ・重さ・最初の画面に何があるか・主な部品の位置を測る。
// 計測の通信（Meta・Shopify の集計・Clarity など）は止める＝そのぶん本番より少し軽く出る。カートへの送信は止める（何も押さない）。
// 1回に4ページまで・ページの間は8秒あける（お店の接続確認 429 を避ける）。
const { chromium, devices } = require('playwright');
const SHOT = '/tmp/claude-0/-home-user-LOOana/91ae6ee3-db77-5228-ad52-aeac6ce2aa54/scratchpad/audit1218';
const PAGES = process.argv.slice(2);
(async () => {
  require('fs').mkdirSync(SHOT, { recursive: true });
  const b = await chromium.launch();
  for (const path of PAGES) {
    const ctx = await b.newContext({ ...devices['iPhone 13'] });
    await ctx.route(/(facebook\.net|facebook\.com\/tr|monorail|\/api\/collect|analytics|clarity\.ms|googletagmanager|google-analytics|tiktok|doubleclick)/, r => r.abort());
    await ctx.route(/\/cart\/add/, r => r.abort());
    const p = await ctx.newPage(); const errs = []; const urls = {}; const req = { n: 0, bytes: 0, js: 0, img: 0, font: 0, css: 0, hosts: {} };
    p.on('pageerror', e => errs.push(String(e).slice(0, 90)));
    p.on('requestfinished', async r => {
      try {
        const s = await r.sizes(); const sz = (s.responseBodySize || 0) + (s.responseHeadersSize || 0);
        req.n++; req.bytes += sz; const t = r.resourceType(); const u = new URL(r.url()); const k = u.hostname.replace('looty-japan.com','（お店）') + u.pathname.replace(/\/[0-9a-f]{8,}[^/]*/g,'/*').replace(/\d{3,}/g,'#').slice(0,60); urls[k] = (urls[k] || 0) + 1;
        if (t === 'script') { req.js += sz; const h = new URL(r.url()).hostname; req.hosts[h] = (req.hosts[h] || 0) + sz; }
        else if (t === 'image') req.img += sz; else if (t === 'font') req.font += sz; else if (t === 'stylesheet') req.css += sz;
      } catch (e) {}
    });
    const t0 = Date.now();
    let status = null;
    try { const res = await p.goto('https://looty-japan.com' + path, { waitUntil: 'load', timeout: 60000 }); status = res.status(); } catch (e) { status = 'timeout'; }
    const loadMs = Date.now() - t0;
    await p.waitForTimeout(4000);
    const perf = await p.evaluate(() => new Promise(res => {
      let lcp = 0, cls = 0;
      new PerformanceObserver(l => { for (const e of l.getEntries()) lcp = e.startTime; }).observe({ type: 'largest-contentful-paint', buffered: true });
      new PerformanceObserver(l => { for (const e of l.getEntries()) if (!e.hadRecentInput) cls += e.value; }).observe({ type: 'layout-shift', buffered: true });
      const nav = performance.getEntriesByType('navigation')[0];
      setTimeout(() => res({ lcp: Math.round(lcp), cls: +cls.toFixed(3), dcl: Math.round(nav.domContentLoadedEventEnd), load: Math.round(nav.loadEventEnd), domNodes: document.getElementsByTagName('*').length }), 600);
    }));
    await p.screenshot({ path: `${SHOT}/${path.split('/').pop().slice(0, 30)}_top.png` });
    await p.evaluate(() => scrollTo(0, 0));
    const info = await p.evaluate(() => {
      const Y = el => el ? Math.round(el.getBoundingClientRect().top + scrollY) : null;
      const vis = el => el && el.offsetParent !== null;
      const q = s => [...document.querySelectorAll(s)].find(vis) || null;
      const txt = document.body.innerText;
      const has = re => re.test(txt);
      const title = q('.product__title h1, .product__title, h1');
      const price = q('.price__sale .price-item--sale, .price-item--sale, .price-item--regular, .price');
      const cmp = q('.price__sale s, .price-item--regular s, s.price-item');
      const add = q('button[name="add"]');
      const exp = q('.shopify-payment-button, shopify-accelerated-checkout');
      const pumper = q('[class*="pumper"]');
      const trust = q('.looty-trust');
      const badge = q('.jdgm-prev-badge, .jdgm-widget.jdgm-preview-badge');
      const rev = q('.jdgm-rev-widg, #judgeme_product_reviews, .jdgm-review-widget');
      const desc = q('.product__description');
      const faq = q('.product__accordion, details');
      const byText = re => { const all = [...document.querySelectorAll('main *')].filter(e => vis(e) && e.children.length === 0 && re.test(e.innerText || '')); return all[0] || null; };
      const priceT = byText(/^¥\s?[\d,]+/); const cartNow = byText(/カートに追加しています/); const timerEl = byText(/限定セール終了|あと\s*\d+[:：]/);
      const imgs = [...document.querySelectorAll('.product__media img, .product-media-container img')].length;
      const vids = document.querySelectorAll('.product__media video, deferred-media, video').length;
      const vh = innerHeight;
      // 最初の画面（0〜画面の高さ）に入っている部品
      const inFirst = el => { const y = Y(el); return y !== null && y < vh; };
      const revCount = (txt.match(/(\d+)\s*件のレビュー/) || txt.match(/口コミ\s*(\d+)\s*件/) || [])[1] || null;
      return {
        title: title ? title.innerText.trim().slice(0, 60) : null, titleLen: title ? title.innerText.trim().length : null,
        price: price ? price.innerText.replace(/\s+/g, ' ').trim().slice(0, 30) : null, compareAt: cmp ? cmp.innerText.trim().slice(0, 20) : null,
        y: { title: Y(title), priceText: Y(priceT), priceTextVal: priceT ? priceT.innerText.trim().slice(0, 20) : null, cartNow: Y(cartNow), timer: Y(timerEl), price: Y(price), badge: Y(badge), pumper: Y(pumper), add: Y(add), express: Y(exp), trust: Y(trust), desc: Y(desc), faq: Y(faq), reviews: Y(rev) },
        pageH: document.documentElement.scrollHeight, vh,
        firstScreen: { title: inFirst(title), priceText: inFirst(priceT), price: inFirst(price), badge: inFirst(badge), add: inFirst(add) },
        imgs, vids, descChars: desc ? desc.innerText.length : null, revCount,
        text: { deliveryDays: has(/営業日|お届けまで|日以内に発送|発送後/), returns: has(/返品|返金/), paypay: has(/PayPay|ペイペイ/), paidy: has(/ペイディ|Paidy/),
                urgency: has(/残りわずか|在庫残り|残り\d|限定/), timer: has(/あと\s*\d+[:：]\d+|分\d*秒|で限定セール終了/), freeShip: has(/送料無料/),
                no1: has(/No\.?1|ナンバーワン/), cum15: has(/累計15万/) }
      };
    });
    const topHosts = Object.entries(req.hosts).sort((a, b) => b[1] - a[1]).slice(0, 6).map(([h, s]) => `${h}:${Math.round(s / 1024)}KB`);
    const topUrls = Object.entries(urls).sort((a, b) => b[1] - a[1]).slice(0, 8).map(([k, v]) => `${k}×${v}`);
    console.log(JSON.stringify({ path, topUrls, status, loadMs, ...perf, reqN: req.n, KB: Math.round(req.bytes / 1024), jsKB: Math.round(req.js / 1024), imgKB: Math.round(req.img / 1024), fontKB: Math.round(req.font / 1024), cssKB: Math.round(req.css / 1024), jsHosts: Object.keys(req.hosts).length, topHosts, jsErrors: errs.length, firstErr: errs[0], ...info }));
    await ctx.close(); await new Promise(r => setTimeout(r, 8000));
  }
  await b.close();
})();
