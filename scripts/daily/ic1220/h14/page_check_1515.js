// 12/20 15時台: ナノガラス脱毛パッドのページでカートに入れる割合が 1.6%（4/246）の件。公開ページが開くか・「カートに追加する」を押せるかを確かめる（元は 12/17 の page_check_2030.js）
// 送信は途中で止める（abort）ので、お店のカートには入らない。計測の通信（Shopify の集計・Meta などのピクセル）も止める。1回に3ページ。
const { chromium, devices } = require('playwright');
const urls = process.argv.slice(2);
(async () => {
  const b = await chromium.launch();
  const ctx = await b.newContext({ ...devices['iPhone 13'] });
  await ctx.route(/(facebook\.net|facebook\.com\/tr|monorail|\/api\/collect|analytics|clarity\.ms|googletagmanager|google-analytics|tiktok|doubleclick)/, r => r.abort());
  let addReq = 0;
  await ctx.route(/\/cart\/add/, r => { addReq++; r.abort(); });
  for (const u of urls) {
    const p = await ctx.newPage(); const errs = [];
    p.on('pageerror', e => errs.push(String(e).slice(0, 80)));
    const before = addReq;
    const res = await p.goto(u, { waitUntil: 'domcontentloaded', timeout: 45000 });
    await p.waitForTimeout(4000);
    const info = await p.evaluate(() => {
      const btn = [...document.querySelectorAll('button[name="add"], form[action*="/cart/add"] button[type="submit"]')].find(x => x.offsetParent !== null);
      const price = document.querySelector('.price-item--sale, .price__sale, .price')?.innerText?.replace(/\s+/g, ' ').slice(0, 40);
      return { title: document.title.slice(0, 40), btn: btn ? btn.innerText.trim().slice(0, 20) : null, disabled: btn ? btn.disabled : null,
               pumper: !!document.querySelector('[class*="pumper"]'), trust: !!document.querySelector('.looty-trust'), price };
    });
    if (info.btn && !info.disabled) {
      const btn = p.locator('button[name="add"]').filter({ visible: true }).first();
      await btn.scrollIntoViewIfNeeded(); await btn.click({ timeout: 8000 }).catch(e => info.clickErr = String(e).slice(0, 60));
      await p.waitForTimeout(2500);
    }
    console.log(JSON.stringify({ u: u.replace('https://looty-japan.com', ''), status: res.status(), ...info, addRequestFired: addReq > before, jsErrors: errs.length, firstErr: errs[0] }));
    await p.close(); await new Promise(r => setTimeout(r, 4000));
  }
  await b.close();
})();
