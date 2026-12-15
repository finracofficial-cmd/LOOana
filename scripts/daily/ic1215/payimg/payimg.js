// 12/15 ユーザー「ご利用いただけるお支払い方法のロゴをひとくくりにした画像にしてもらえる？」
// お店の公開ページのいちばん下に出ている支払いマーク（Shopify の payment_type_svg_tag が出すもの＋looty-trust で足した PayPay・メルペイ・ペイディ）を
// そのまま写して、1枚の画像にする。計測の通信は止める・カートは触らない。
// 使い方: node payimg.js <出力フォルダ>
const fs = require('fs');
const { chromium } = require('playwright');
const outDir = process.argv[2];
const BLOCK = /google-analytics|googletagmanager|facebook|fbevents|doubleclick|clarity\.ms|tiktok|pinterest|monorail|\/api\/collect|web-pixels|trekkie|shopify-perf-kit|analytics/i;
const GROUPS = [
  ['クレジットカード', ['Visa', 'Mastercard', 'JCB', 'American Express']],
  ['スマホ決済', ['PayPay', 'Merpay', 'Apple Pay', 'Google Pay', 'Shop Pay']],
  ['あと払い', ['Paidy']],
];
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1280, height: 900 } });
  await p.route('**/*', r => BLOCK.test(r.request().url()) ? r.abort() : r.continue());
  await p.goto('https://looty-japan.com/products/washable-reusable-fuzz-remover', { waitUntil: 'domcontentloaded', timeout: 60000 });
  await p.waitForTimeout(4000);
  const icons = await p.evaluate(() => {
    const ul = document.querySelector('.footer .list-payment') || document.querySelector('.list-payment');
    return [...ul.querySelectorAll('svg')].map(s => ({ name: (s.querySelector('title') || {}).textContent, svg: s.outerHTML }));
  });
  const byName = Object.fromEntries(icons.map(x => [x.name, x.svg]));
  const missing = GROUPS.flatMap(g => g[1]).filter(n => !byName[n]);
  if (missing.length) throw new Error('マークが見つからない: ' + missing.join(','));
  const clean = s => s.replace(/\sclass="[^"]*"/, '').replace(/\swidth="[^"]*"/, '').replace(/\sheight="[^"]*"/, '');
  const groupHtml = (g, w) => `<div class="g"><p class="gl">${g[0]}</p><div class="row">${g[1].map(n => `<span class="ic" style="width:${w}px">${clean(byName[n])}</span>`).join('')}</div></div>`;
  const page = (W, H, iconW, cols) => `<!doctype html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Noto+Sans+JP:wght@400;700&display=block" rel="stylesheet">
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body { width: ${W}px; height: ${H}px; background: #fff; font-family: 'Noto Sans JP', 'IPAGothic', sans-serif; color: #121212; display: flex; align-items: center; justify-content: center; }
  .card { width: ${W - 80}px; height: ${H - 80}px; border: 3px solid rgba(222, 178, 109, .75); border-radius: 28px; background: rgba(222, 178, 109, .06); display: flex; flex-direction: column; align-items: center; justify-content: center; gap: ${Math.round(H * 0.035)}px; }
  h1 { font-size: ${Math.round(W * (cols ? 0.04 : 0.052))}px; font-weight: 700; letter-spacing: .04em; }
  h1::after { content: ''; display: block; width: 64px; height: 4px; border-radius: 2px; background: rgb(222, 178, 109); margin: ${Math.round(H * 0.02)}px auto 0; }
  .groups { display: flex; flex-direction: column; gap: ${cols ? 34 : Math.round(H * 0.035)}px; align-items: ${cols ? 'stretch' : 'center'}; }
  .g { display: flex; flex-direction: ${cols ? 'row' : 'column'}; align-items: center; gap: ${cols ? 28 : 16}px; }
  .gl { font-size: ${Math.round(W * (cols ? 0.017 : 0.024))}px; font-weight: 700; color: rgb(150, 110, 50); background: rgba(222, 178, 109, .16); border-radius: 999px; padding: 6px 22px; ${cols ? 'width: 300px; white-space: nowrap; text-align: center; flex: none;' : ''} }
  .row { display: flex; flex-wrap: wrap; justify-content: ${cols ? 'flex-start' : 'center'}; gap: 14px; max-width: ${W - 160}px; }
  .ic svg { display: block; width: 100%; height: auto; }
  .note { font-size: ${Math.round(W * (cols ? 0.017 : 0.024))}px; color: rgba(18, 18, 18, .7); }
</style></head><body><div class="card">
  <h1>ご利用いただけるお支払い方法</h1>
  <div class="groups">${GROUPS.map(g => groupHtml(g, iconW)).join('')}</div>
  <p class="note">PayPay・メルペイ・ペイディ（あと払い）もお使いいただけます</p>
</div></body></html>`;
  const out = [];
  for (const [name, W, H, iconW, cols] of [['wide', 1600, 900, 150, true], ['square', 1080, 1080, 172, false]]) {
    const q = await b.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: 2 });
    await q.setContent(page(W, H, iconW, cols), { waitUntil: 'networkidle' });
    await q.evaluate(() => document.fonts.ready);
    const fam = await q.evaluate(() => [...document.fonts].filter(f => f.status === 'loaded').map(f => f.family).join(','));
    const fit = await q.evaluate(() => { const c = document.querySelector('.card').getBoundingClientRect(); return [...document.querySelectorAll('.card > *')].every(e => { const r = e.getBoundingClientRect(); return r.top >= c.top && r.bottom <= c.bottom && r.left >= c.left && r.right <= c.right; }); });
    const f = `${outDir}/payment-methods-${name}-2026-12-15.png`;
    await q.screenshot({ path: f });
    out.push(`${name}: ${W}x${H}（2倍で保存）・フォント ${fam || 'IPAGothic（予備）'}・枠に収まる ${fit} → ${f}`);
    await q.close();
  }
  out.push('使ったマーク: ' + GROUPS.map(g => g[0] + '＝' + g[1].join('・')).join('／'));
  fs.writeFileSync(__dirname + '/payimg_1215.txt', out.join('\n') + '\n'); console.log(out.join('\n'));
  await b.close();
})();
