// 12/15 ユーザー「口コミに遷移するボタンも大事？いらない？」: ページ上の Judge.me の★（.jdgm-prev-badge）を押すと口コミ欄へ移るかを確かめる
// 店には何も保存しない・計測の通信は止める・カートは触らない・1ページだけ
const { chromium, devices } = require('playwright');
const BLOCK = /google-analytics|googletagmanager|facebook|fbevents|doubleclick|clarity\.ms|tiktok|pinterest|monorail|\/api\/collect|web-pixels|trekkie|shopify-perf-kit|analytics/i;
(async () => {
  const url = process.argv[2];
  const b = await chromium.launch();
  const c = await b.newContext({ ...devices['iPhone 13'] });
  await c.route('**/*', r => BLOCK.test(r.request().url()) ? r.abort() : r.continue());
  const p = await c.newPage();
  await p.goto(url, { waitUntil: 'domcontentloaded', timeout: 60000 });
  await p.waitForTimeout(6000);
  const before = await p.evaluate(() => {
    const bd = document.querySelector('.jdgm-prev-badge');
    const w = document.getElementById('judgeme_product_reviews');
    const a = bd && bd.closest('a');
    return { y: window.pageYOffset, badge: !!bd, cursor: bd && getComputedStyle(bd).cursor, inLink: !!a, href: a && a.getAttribute('href'),
             widgetTop: w && Math.round(w.getBoundingClientRect().top + window.pageYOffset), pageH: document.documentElement.scrollHeight };
  });
  let clicked = false;
  try { await p.click('.jdgm-prev-badge', { timeout: 5000 }); clicked = true; } catch (e) { clicked = 'click failed: ' + e.message.split('\n')[0]; }
  await p.waitForTimeout(2500);
  const after = await p.evaluate(() => {
    const w = document.getElementById('judgeme_product_reviews');
    return { y: Math.round(window.pageYOffset), widgetFromTop: w && Math.round(w.getBoundingClientRect().top), hash: location.hash };
  });
  console.log(JSON.stringify({ url: url.split('/products/')[1], before, clicked, after }));
  await b.close();
})();
