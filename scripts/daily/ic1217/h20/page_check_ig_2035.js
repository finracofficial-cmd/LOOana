// 12/17 20時台: 同じ2ページを Instagram のアプリ内ブラウザの名乗り（iPhone）で開く。表示・ボタン・カートへの送信（途中で止める）だけを見る。計測の通信は止める。
const { chromium, devices } = require('playwright');
const urls = process.argv.slice(2);
const UA = 'Mozilla/5.0 (iPhone; CPU iPhone OS 18_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Mobile/15E148 Instagram 360.0.0.30.100 (iPhone14,5; iOS 18_1; ja_JP; ja; scale=3.00; 1170x2532; 600000000)';
(async () => {
  const b = await chromium.launch();
  const ctx = await b.newContext({ ...devices['iPhone 13'], userAgent: UA });
  await ctx.route(/(facebook\.net|facebook\.com\/tr|monorail|\/api\/collect|analytics|clarity\.ms|googletagmanager|google-analytics|tiktok|doubleclick)/, r => r.abort());
  let addReq = 0;
  await ctx.route(/\/cart\/add/, r => { addReq++; r.abort(); });
  for (const u of urls) {
    const p = await ctx.newPage(); const errs = [];
    p.on('pageerror', e => errs.push(String(e).slice(0, 80)));
    const before = addReq; const t0 = Date.now();
    const res = await p.goto(u + '?utm_source=facebook&utm_medium=paid', { waitUntil: 'domcontentloaded', timeout: 45000 });
    const tDom = Date.now() - t0;
    await p.waitForTimeout(5000);
    const info = await p.evaluate(() => {
      const btn = [...document.querySelectorAll('button[name="add"], form[action*="/cart/add"] button[type="submit"]')].find(x => x.offsetParent !== null);
      const img = document.querySelector('.product__media img, media-gallery img');
      return { title: document.title.slice(0, 30), bodyLen: document.body.innerText.length, btn: btn ? btn.innerText.trim().slice(0, 20) : null, disabled: btn ? btn.disabled : null,
               btnTop: btn ? Math.round(btn.getBoundingClientRect().top + window.scrollY) : null, imgLoaded: img ? (img.complete && img.naturalWidth > 0) : null,
               pumper: !!document.querySelector('[class*="pumper"]'), challenge: /Verifying your connection|Just a moment/i.test(document.body.innerText) };
    });
    if (info.btn && !info.disabled) {
      const btn = p.locator('button[name="add"]').filter({ visible: true }).first();
      await btn.scrollIntoViewIfNeeded(); await btn.click({ timeout: 8000 }).catch(e => info.clickErr = String(e).slice(0, 60));
      await p.waitForTimeout(2500);
    }
    console.log(JSON.stringify({ u: u.replace('https://looty-japan.com', ''), status: res.status(), domMs: tDom, ...info, addRequestFired: addReq > before, jsErrors: errs.length }));
    await p.screenshot({ path: '/tmp/claude-0/-home-user-LOOana/91ae6ee3-db77-5228-ad52-aeac6ce2aa54/scratchpad/ig_' + (u.includes('fuzz') ? 'nano' : 'nose') + '_2035.png' });
    await p.close(); await new Promise(r => setTimeout(r, 6000));
  }
  await b.close();
})();
