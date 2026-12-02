// 12/02 インスタショップの商品情報に英語の仕様が出る件: 公開中の商品の説明（/products/<handle>.js の description）に
// 「製品情報」「Processing Technology」「パッキングリスト」「Product Image」などが含まれるか、どこにあるかを調べる（計測の通信は止める・読むだけ）
const { chromium } = require('playwright');
const fs = require('fs');
const BLOCK = /monorail|facebook|google-analytics|googletagmanager|tiktok|clarity\.ms|\/api\/collect|web-pixels|doubleclick/i;
const handles = JSON.parse(fs.readFileSync(__dirname + '/handles.json', 'utf8'));
(async () => {
  const b = await chromium.launch(); const ctx = await b.newContext();
  await ctx.route('**/*', r => BLOCK.test(r.request().url()) ? r.abort() : r.continue());
  const p = await ctx.newPage();
  await p.goto('https://looty-japan.com/', { waitUntil: 'domcontentloaded', timeout: 60000 });
  const out = {};
  for (const h of handles) {
    const j = await p.evaluate(async (h) => { const r = await fetch('/products/' + encodeURIComponent(h) + '.js'); return r.ok ? await r.json() : { error: r.status }; }, h);
    out[h] = j.error ? { error: j.error } : { title: j.title, description: j.description, variants: j.variants.map(v => v.title) };
    await p.waitForTimeout(300);
  }
  fs.writeFileSync(__dirname + '/desc_all_raw.json', JSON.stringify(out));
  await b.close();
})();
