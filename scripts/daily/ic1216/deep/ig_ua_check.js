// 12/16 18時台: Instagram のアプリ内ブラウザと同じ名乗り（UA）で公開ページを開き、表示・まとめ買いの枠・ボタン・読み込みの時間を見る。
// カートへの送信は途中で止める（お店のカートには入らない）。計測の通信（Shopify の集計・Meta などのピクセル・Clarity）も止める。1回に3ページまで。
const { chromium } = require('playwright');
const UA = {
  'IG-iOS': 'Mozilla/5.0 (iPhone; CPU iPhone OS 18_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Mobile/22F76 Instagram 400.0.0.25.111 (iPhone15,2; iOS 18_5; ja_JP; ja; scale=3.00; 1179x2556; 801234567)',
  'IG-Android': 'Mozilla/5.0 (Linux; Android 15; SM-S921Q Build/AP3A.240905.015; wv) AppleWebKit/537.36 (KHTML, like Gecko) Version/4.0 Chrome/131.0.6778.135 Mobile Safari/537.36 Instagram 400.0.0.25.111 Android (35/15; 480dpi; 1080x2340; samsung; SM-S921Q; e1q; qcom; ja_JP; 801234567)',
};
const jobs = [['IG-iOS', 'https://looty-japan.com/products/washable-reusable-fuzz-remover?utm_source=facebook&utm_medium=paid'], ['IG-Android', 'https://looty-japan.com/products/high-end-nose-massager-white?utm_source=facebook&utm_medium=paid'], ['IG-iOS', 'https://looty-japan.com/products/nano-fine-fiber-defogging-and-windproof-window-cleaning-brush?utm_source=facebook&utm_medium=paid']];
(async () => {
  const b = await chromium.launch();
  for (const [name, u] of jobs) {
    const ctx = await b.newContext({ userAgent: UA[name], viewport: { width: 390, height: 780 }, deviceScaleFactor: 1, isMobile: true, hasTouch: true, locale: 'ja-JP' });
    await ctx.route(/(facebook\.net|facebook\.com\/tr|monorail|\/api\/collect|clarity\.ms|googletagmanager|google-analytics|tiktok|doubleclick|\.well-known\/shopify\/monorail)/, r => r.abort());
    let addReq = 0; await ctx.route(/\/cart\/add/, r => { addReq++; r.abort(); });
    const p = await ctx.newPage(); const errs = []; const bad = [];
    p.on('pageerror', e => errs.push(String(e).slice(0, 90)));
    p.on('response', r => { if (r.status() >= 400 && !/favicon/.test(r.url())) bad.push(r.status() + ' ' + r.url().slice(0, 70)); });
    const t0 = Date.now();
    const res = await p.goto(u, { waitUntil: 'load', timeout: 60000 });
    const tLoad = Date.now() - t0;
    await p.waitForTimeout(3500);
    const info = await p.evaluate(() => {
      const vis = el => el && el.offsetParent !== null;
      const btn = [...document.querySelectorAll('button[name="add"]')].find(vis);
      const tiers = [...document.querySelectorAll('[class*="pumper"] input[type="radio"]')];
      const nav = performance.getEntriesByType('navigation')[0];
      return { btn: btn ? btn.innerText.trim().slice(0, 14) : null, disabled: btn ? btn.disabled : null, btnTop: btn ? Math.round(btn.getBoundingClientRect().top + scrollY) : null,
               pumperBox: !!document.querySelector('.pumper_block, [class*="pumper"]'), tiers: tiers.length, checked: tiers.findIndex(x => x.checked),
               trust: !!document.querySelector('.looty-trust'), jump: !!document.querySelector('.looty-jump'), challenge: /Verifying your connection|Just a moment/.test(document.body.innerText),
               ttfb: Math.round(nav.responseStart), dcl: Math.round(nav.domContentLoadedEventEnd), h: document.documentElement.scrollHeight };
    });
    if (info.btn && !info.disabled) { const bt = p.locator('button[name="add"]').filter({ visible: true }).first(); await bt.scrollIntoViewIfNeeded(); await bt.click({ timeout: 8000 }).catch(e => info.clickErr = String(e).slice(0, 60)); await p.waitForTimeout(2000); }
    const own = errs.filter(e => !/importScripts|minutes|seconds|null \(reading|null \(setting/.test(e));
    console.log(JSON.stringify({ ua: name, page: u.split('/products/')[1].slice(0, 30), status: res.status(), loadMs: tLoad, ...info, addRequestFired: addReq > 0, jsErrors: errs.length, otherErrors: own.slice(0, 2), badResponses: bad.slice(0, 3) }));
    await ctx.close(); await new Promise(r => setTimeout(r, 5000));
  }
  await b.close();
})();
