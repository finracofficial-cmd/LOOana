// 12/10 07:1x 決済画面のカード入力欄（別のドメインの枠）が読み込まれているか（iPhone 13・計測の通信は止める・入力しない・購入しない）
const { chromium, devices } = require('playwright');
const BLOCK = /monorail|facebook\.com\/tr|connect\.facebook\.net|google-analytics|googletagmanager|analytics\.tiktok|clarity\.ms|\/api\/collect|web-pixels|wpm@|provesrc|doubleclick/i;
(async () => {
  const b = await chromium.launch(); const ctx = await b.newContext({ ...devices['iPhone 13'], deviceScaleFactor: 1, locale: 'ja-JP' });
  await ctx.route('**/*', r => BLOCK.test(r.request().url()) ? r.abort() : r.continue());
  const p = await ctx.newPage(); const bad = [];
  p.on('response', r => { if (r.status() >= 400 && !BLOCK.test(r.url())) bad.push(r.status() + ' ' + r.url().slice(0, 120)); });
  p.on('console', m => { if (m.type() === 'error') bad.push('console: ' + m.text().slice(0, 160)); });
  await p.goto('https://looty-japan.com/products/nano-fine-fiber-defogging-and-windproof-window-cleaning-brush', { waitUntil: 'load', timeout: 60000 });
  await p.evaluate(async () => { const pr = await (await fetch(location.pathname + '.js')).json(); const v = pr.variants.find(x => x.available); await fetch('/cart/add.js', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ items: [{ id: v.id, quantity: 1 }] }) }); });
  await p.goto('https://looty-japan.com/checkout', { waitUntil: 'load', timeout: 60000 }); await p.waitForTimeout(10000);
  const fr = p.frames().map(f => f.url()).filter(u => u && u !== 'about:blank');
  console.log('■ 枠の数', fr.length); for (const u of fr) console.log('  ' + u.replace(/\?.*/, '').slice(0, 120));
  for (const f of p.frames()) { if (/pci|card-fields|checkout\.pci/.test(f.url())) { const t = await f.evaluate(() => [...document.querySelectorAll('input')].map(i => (i.getAttribute('aria-label') || i.name || i.id) + (i.disabled ? '(使えない)' : '')).join(' / ')).catch(e => 'err ' + e.message); console.log('  入力欄:', t); } }
  console.log('■ 400 以上の応答・エラー（計測を除く）', bad.length); bad.slice(0, 20).forEach(x => console.log('  ' + x));
  await b.close();
})();
