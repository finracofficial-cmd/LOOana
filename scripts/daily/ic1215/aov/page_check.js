// 12/15 ユーザー「下の追従バーに口コミまで飛ぶ平均評価を入れたり」→ 今のページに何があるかを先に見る（計測の通信は止める・カートは触らない）
const { chromium, devices } = require('playwright');
const BLOCK = /google-analytics|googletagmanager|facebook|fbevents|doubleclick|clarity\.ms|tiktok|pinterest|monorail|\/api\/collect|web-pixels|trekkie|shopify-perf-kit|analytics/i;
(async () => {
  const b = await chromium.launch();
  const out = [];
  for (const u of process.argv.slice(2)) {
    const ctx = await b.newContext({ ...devices['iPhone 13'] });
    const p = await ctx.newPage();
    await p.route('**/*', r => BLOCK.test(r.request().url()) ? r.abort() : r.continue());
    await p.goto(u, { waitUntil: 'domcontentloaded', timeout: 60000 });
    await p.waitForTimeout(5000);
    await p.evaluate(() => window.scrollTo(0, 2500)); await p.waitForTimeout(1500);
    const r = await p.evaluate(() => {
      const H = document.documentElement.scrollHeight;
      const pos = e => e ? Math.round((e.getBoundingClientRect().top + scrollY) / H * 100) + '%' : null;
      // 画面の下に固定されている要素（追従バー）
      const fixed = [...document.querySelectorAll('body *')].filter(e => { const s = getComputedStyle(e); const r = e.getBoundingClientRect(); return (s.position === 'fixed' || s.position === 'sticky') && r.height > 30 && r.bottom >= innerHeight - 5 && r.width > innerWidth * .8; });
      const bar0 = [...document.querySelectorAll('body *')].filter(e => !/^(SCRIPT|STYLE|TEMPLATE|NOSCRIPT)$/.test(e.tagName) && /商品を選ぶ/.test(e.innerText || '')).sort((a, c) => a.innerText.length - c.innerText.length)[0];
      let bar = bar0; while (bar && bar.parentElement && getComputedStyle(bar).position !== 'fixed' && getComputedStyle(bar).position !== 'sticky') bar = bar.parentElement;
      const kids = bar ? [...bar.querySelectorAll('*')].filter(e => !/^(SCRIPT|STYLE)$/.test(e.tagName) && e.children.length === 0 && (e.innerText || '').trim()).map(e => e.innerText.trim().slice(0, 40)) : [];
      const badge = document.querySelector('.jdgm-prev-badge, .jdgm-widget.jdgm-preview-badge');
      const widget = document.querySelector('#judgeme_product_reviews, .jdgm-review-widget, .jdgm-widget.jdgm-review-widget');
      const avg = document.querySelector('.jdgm-prev-badge[data-average-rating]');
      const shown = document.querySelectorAll('.jdgm-rev').length;
      const verified = document.querySelectorAll('.jdgm-rev[data-verified-buyer="true"]').length;
      return {
        bar: bar && { tag: bar.tagName, cls: bar.className.toString().slice(0, 60), pos: getComputedStyle(bar).position, h: Math.round(bar.getBoundingClientRect().height), w: Math.round(bar.getBoundingClientRect().width), parts: kids, visible: bar.getBoundingClientRect().top < innerHeight },
        topBadge: badge && { pos: pos(badge), text: badge.innerText.replace(/\s+/g, ' ').slice(0, 60), avg: avg && avg.getAttribute('data-average-rating'), n: avg && avg.getAttribute('data-number-of-reviews') },
        widget: widget && { pos: pos(widget), id: widget.id || null }, shownReviews: shown, verified,
        btn: pos(document.querySelector('product-form button[name="add"]')), pageH: H,
      };
    });
    out.push(u.split('/').pop().slice(0, 40) + ' ' + JSON.stringify(r));
    await ctx.close();
  }
  console.log(out.join('\n')); require('fs').writeFileSync(__dirname + '/page_check_1215.txt', out.join('\n') + '\n');
  await b.close();
})();
