// 12/15 安心の4項目を「まとめ買いの訴求」と「質問欄」の間に入れるため、その2つの要素の作りを3ページで調べる（店には何も書かない）
const { chromium, devices } = require('playwright');
const urls = process.argv.slice(2);
const BLOCK = /google-analytics|googletagmanager|facebook|fbevents|doubleclick|clarity\.ms|tiktok|pinterest|monorail|\/api\/collect|web-pixels|trekkie|shopify-perf-kit|analytics/i;
(async () => {
  const b = await chromium.launch();
  const ctx = await b.newContext({ ...devices['iPhone 13'] });
  await ctx.route('**/*', r => BLOCK.test(r.request().url()) ? r.abort() : r.continue());
  for (const u of urls) {
    const p = await ctx.newPage();
    await p.goto(u, { waitUntil: 'domcontentloaded', timeout: 60000 });
    await p.waitForTimeout(4000);
    const info = await p.evaluate(() => {
      const desc = el => { if (!el) return null; const r = el.getBoundingClientRect(); return `${el.tagName}.${[...el.classList].join('.')}#${el.id} top${Math.round(r.top + scrollY)} h${Math.round(r.height)}`; };
      const chain = el => { const out = []; while (el && el !== document.body && out.length < 8) { out.push(desc(el)); el = el.parentElement; } return out; };
      const find = re => { const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT); let n; while ((n = w.nextNode())) { if (re.test(n.textContent)) return n.parentElement; } return null; };
      const bulk = find(/まとめ買いがおトク/);
      const qa = find(/^\s*✅/);
      const cont = document.querySelector('.product__info-container');
      const kids = cont ? [...cont.children].map(desc) : [];
      const btn = document.querySelector('product-form button[name="add"]');
      const cs = btn ? getComputedStyle(btn) : null;
      const bodyCs = getComputedStyle(document.body);
      return { bulk: chain(bulk), qa: chain(qa), kids, btnColor: cs && [cs.backgroundColor, cs.color, cs.borderRadius], body: [bodyCs.backgroundColor, bodyCs.color, bodyCs.fontFamily.slice(0, 80)], vars: ['--color-base-accent-1', '--color-base-text', '--color-base-background-1', '--color-button'].map(v => v + '=' + getComputedStyle(document.documentElement).getPropertyValue(v)) };
    });
    console.log('====', u.split('/products/')[1].slice(0, 50));
    console.log(JSON.stringify(info, null, 1));
    await p.close();
    await new Promise(r => setTimeout(r, 4000));
  }
  await b.close();
})();
