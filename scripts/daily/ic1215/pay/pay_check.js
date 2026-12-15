// 12/15 ユーザー「支払い方法はサイトに掲載しているけども」: 公開ページのどこに支払い方法が出ているかを確かめる（計測の通信は止める・購入しない・2ページだけ）
const { chromium, devices } = require('playwright');
const BLOCK = /facebook|fbcdn|connect\.facebook|google-analytics|googletagmanager|monorail|\/api\/collect|analytics|clarity\.ms|tiktok|doubleclick|pinterest|snapchat|bing\.com|trekkie|web-pixels/;
const URLS = ['https://looty-japan.com/products/nano-fine-fiber-defogging-and-windproof-window-cleaning-brush',
              'https://looty-japan.com/products/car-day-and-night-sun-goggles'];
const WORDS = ['PayPay', 'ペイペイ', 'メルペイ', 'ペイディ', 'Paidy', 'あと払い', '後払い', 'Apple Pay', 'Google Pay', 'Shop Pay', 'クレジットカード', 'コンビニ', '支払い方法', 'お支払い'];
(async () => {
  const b = await chromium.launch();
  const ctx = await b.newContext({ ...devices['iPhone 13'] });
  await ctx.route('**/*', r => BLOCK.test(r.request().url()) ? r.abort() : r.continue());
  const out = [];
  for (const u of URLS) {
    const p = await ctx.newPage();
    await p.goto(u, { waitUntil: 'domcontentloaded', timeout: 60000 });
    await p.waitForTimeout(4000);
    const r = await p.evaluate((WORDS) => {
      const H = document.documentElement.scrollHeight;
      const add = document.querySelector('product-form button[name="add"]');
      const addY = add ? add.getBoundingClientRect().top + scrollY : null;
      const hits = [];
      const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
      let n;
      while ((n = walker.nextNode())) {
        const t = n.textContent.trim(); if (!t) continue;
        const el = n.parentElement; if (!el) continue;
        const cs = getComputedStyle(el); if (cs.display === 'none' || cs.visibility === 'hidden') continue;
        for (const w of WORDS) if (t.includes(w)) {
          const y = el.getBoundingClientRect().top + scrollY;
          hits.push({ w, y: Math.round(y), pct: Math.round(y / H * 100), text: t.slice(0, 80), tag: el.tagName, cls: (el.className || '').toString().slice(0, 40) });
        }
      }
      const imgs = [...document.querySelectorAll('svg[aria-labelledby], img[alt]')].map(e => {
        const lab = e.getAttribute('alt') || (e.querySelector('title') ? e.querySelector('title').textContent : '');
        return { lab, y: Math.round(e.getBoundingClientRect().top + scrollY) };
      }).filter(x => /pay|card|visa|master|jcb|amex|paypay|paidy|メルペイ|支払/i.test(x.lab));
      return { H, addY: addY && Math.round(addY), hits, imgs, looty_pay: !!document.querySelector('[class*="looty-pay"], #looty-pay') };
    }, WORDS);
    out.push(u + '\n' + JSON.stringify(r, null, 1));
    await p.screenshot({ path: __dirname + '/pay_' + URLS.indexOf(u) + '.png' });
    await p.close();
  }
  require('fs').writeFileSync(__dirname + '/pay_check_1215.txt', out.join('\n\n'));
  console.log(out.join('\n\n'));
  await b.close();
})();
