// 12/18 21時台 ユーザー「チェックアウトの必須の入力をしらべてみて」。決済画面を1回だけ開いて、入力欄と「任意」の表示・支払い方法を読む。
// 何も入力しない・ボタンは押さない・注文は作らない。計測の通信（Shopify の集計・Meta など）は止める。
const { chromium, devices } = require('playwright');
(async () => {
  const b = await chromium.launch();
  const ctx = await b.newContext({ ...devices['iPhone 13'], locale: 'ja-JP' });
  const p = await ctx.newPage();
  await p.route(/(facebook\.net|facebook\.com\/tr|monorail|\/api\/collect|analytics|clarity\.ms|googletagmanager|google-analytics|tiktok|doubleclick)/, r => r.abort());
  const url = 'https://looty-japan.com/cart/50036871987442:1';
  const res = await p.goto(url, { waitUntil: 'domcontentloaded', timeout: 60000 });
  console.log('status', res && res.status(), 'url', p.url().replace(/\/checkouts\/[^/?]+/, '/checkouts/…').slice(0, 120));
  await p.waitForTimeout(9000);
  const info = await p.evaluate(() => {
    const vis = el => { const r = el.getBoundingClientRect(); const s = getComputedStyle(el); return r.width > 0 && r.height > 0 && s.visibility !== 'hidden' && s.display !== 'none'; };
    const fields = [...document.querySelectorAll('input, select, textarea')].filter(vis).map(el => {
      let lab = '';
      if (el.id) { const l = document.querySelector(`label[for="${el.id}"]`); if (l) lab = l.innerText; }
      if (!lab) lab = el.getAttribute('aria-label') || el.getAttribute('placeholder') || '';
      return { name: el.name || el.id || '', type: el.type || el.tagName, label: lab.replace(/\s+/g, ' ').slice(0, 60), required: el.required || el.getAttribute('aria-required') === 'true' };
    });
    const txt = document.body.innerText;
    const lines = txt.split('\n').map(s => s.trim()).filter(Boolean);
    return { title: document.title, fields, lines: lines.slice(0, 160), h: document.documentElement.scrollHeight };
  });
  console.log('title', info.title, 'height', info.h);
  console.log('FIELDS'); for (const f of info.fields) console.log(' ', JSON.stringify(f));
  console.log('TEXT'); for (const l of info.lines) console.log(' ', l.slice(0, 100));
  await p.screenshot({ path: process.argv[2] + '/checkout_top.png' });
  await p.screenshot({ path: process.argv[2] + '/checkout_full.png', fullPage: true });
  await b.close();
})();
