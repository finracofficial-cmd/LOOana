// 12/18 16時台: 伸縮ガラスクリーナーのページで今日カートがほとんど入っていない件。
// 公開ページが開くか・「カートに追加する」が見えて押せるか・何かがボタンに重なっていないか・押すとカートへの送信が起きるかを見る。
// 送信は途中で止める（abort）＝お店のカートには入らない。計測の通信も止める。同じページを iPhone の Safari と Instagram のアプリ内ブラウザの名乗りで1回ずつ（計2回）。
const { chromium, devices } = require('playwright');
const U = 'https://looty-japan.com/products/nano-fine-fiber-defogging-and-windproof-window-cleaning-brush';
const IG = 'Mozilla/5.0 (iPhone; CPU iPhone OS 18_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Mobile/22B83 Instagram 359.0.0.59.89 (iPhone14,5; iOS 18_1; ja_JP; ja; scale=3.00; 1170x2532; 665236765)';
(async () => {
  const b = await chromium.launch();
  for (const [nm, extra] of [['safari', {}], ['instagram', { userAgent: IG }]]) {
    const ctx = await b.newContext({ ...devices['iPhone 13'], ...extra });
    await ctx.route(/(facebook\.net|facebook\.com\/tr|monorail|\/api\/collect|analytics|clarity\.ms|googletagmanager|google-analytics|tiktok|doubleclick)/, r => r.abort());
    let addReq = 0; let addBody = null;
    await ctx.route(/\/cart\/add/, r => { addReq++; addBody = (r.request().postData() || '').slice(0, 200); r.abort(); });
    const p = await ctx.newPage(); const errs = [];
    p.on('pageerror', e => errs.push(String(e).slice(0, 80)));
    const res = await p.goto(U, { waitUntil: 'domcontentloaded', timeout: 45000 });
    await p.waitForTimeout(5000);
    await p.screenshot({ path: `/tmp/claude-0/-home-user-LOOana/91ae6ee3-db77-5228-ad52-aeac6ce2aa54/scratchpad/glass_${nm}_top.png` });
    const top = await p.evaluate(() => {
      const j = document.querySelector('.looty-jump'); const cs = j ? getComputedStyle(j) : null;
      const tab = document.querySelector('.looty-jump__rate, .looty-jump__tab, [class*="looty-jump"] a');
      return { title: document.title.slice(0, 30), jump: !!j, jumpShown: j ? (cs.display !== 'none' && cs.visibility !== 'hidden' && j.getBoundingClientRect().height > 0) : null,
               jumpClass: j ? j.className : null, tabText: tab ? tab.innerText.trim().slice(0, 30) : null,
               price: document.querySelector('.price-item--sale, .price__sale, .price')?.innerText?.replace(/\s+/g, ' ').slice(0, 40),
               trust: !!document.querySelector('.looty-trust'), pumper: !!document.querySelector('[class*="pumper"]') };
    });
    const btn = p.locator('button[name="add"]').filter({ visible: true }).first();
    let out = { nm, status: res.status(), ...top };
    try {
      await btn.scrollIntoViewIfNeeded({ timeout: 8000 }); await p.waitForTimeout(1200);
      const st = await p.evaluate(() => {
        const bt = [...document.querySelectorAll('button[name="add"]')].find(x => x.offsetParent !== null);
        const r = bt.getBoundingClientRect(); const el = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);
        const j = document.querySelector('.looty-jump'); const jr = j ? j.getBoundingClientRect() : null; const cs = j ? getComputedStyle(j) : null;
        return { btnText: bt.innerText.trim().slice(0, 20), disabled: bt.disabled, btnTop: Math.round(r.top), btnBottom: Math.round(r.bottom), vh: innerHeight,
                 topElIsBtn: el === bt || bt.contains(el), topEl: el ? (el.tagName + '.' + String(el.className).slice(0, 40)) : null,
                 jumpAtBtn: j ? { cls: j.className, display: cs.display, opacity: cs.opacity, top: Math.round(jr.top), bottom: Math.round(jr.bottom), pe: cs.pointerEvents } : null,
                 pageH: document.documentElement.scrollHeight, y: Math.round(scrollY) };
      });
      await p.screenshot({ path: `/tmp/claude-0/-home-user-LOOana/91ae6ee3-db77-5228-ad52-aeac6ce2aa54/scratchpad/glass_${nm}_btn.png` });
      await btn.click({ timeout: 8000 }); await p.waitForTimeout(2500);
      out = { ...out, ...st };
    } catch (e) { out.err = String(e).slice(0, 120); }
    console.log(JSON.stringify({ ...out, addRequestFired: addReq > 0, addBody, jsErrors: errs.length, firstErr: errs[0] }));
    await ctx.close(); await new Promise(r => setTimeout(r, 5000));
  }
  await b.close();
})();
