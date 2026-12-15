// 12/15 ③ 追従バーの「★ 口コミ◯件 ›」を、公開ページに仮で入れて確かめる（③の部分だけ差し込む・店には保存しない・計測の通信は止める・カートは触らない）
// 使い方: node rate_check.js <snippet.liquid> <出力フォルダ> <url...>
const fs = require('fs');
const { chromium, devices } = require('playwright');
const [snip, outDir, ...urls] = process.argv.slice(2);
const src = fs.readFileSync(snip, 'utf8');
const part = src.slice(src.indexOf('{%- comment -%} ③'), src.lastIndexOf('{%- endif -%}')).replace(/\{%-? comment -?%\}[\s\S]*?\{%-? endcomment -?%\}/g, '');
if (/\{%|\{\{/.test(part)) throw new Error('Liquid が残っている');
const BLOCK = /google-analytics|googletagmanager|facebook|fbevents|doubleclick|clarity\.ms|tiktok|pinterest|monorail|\/api\/collect|web-pixels|trekkie|shopify-perf-kit|analytics/i;
(async () => {
  const b = await chromium.launch();
  const out = [];
  for (const [i, u] of urls.entries()) for (const dev of ['iPhone 13', 'iPhone SE']) {
    const ctx = await b.newContext({ ...devices[dev] });
    const p = await ctx.newPage();
    const errs = []; p.on('pageerror', e => errs.push(String(e.message).slice(0, 60)));
    await p.route('**/*', r => BLOCK.test(r.request().url()) ? r.abort() : r.continue());
    await p.goto(u, { waitUntil: 'domcontentloaded', timeout: 60000 });
    await p.waitForTimeout(5000);
    await p.evaluate(() => window.scrollTo(0, 3200)); await p.waitForTimeout(800);
    const h0 = await p.evaluate(() => Math.round(document.querySelector('.looty-jump').getBoundingClientRect().height));
    const e0 = errs.length;
    await p.evaluate(html => { const box = document.createElement('div'); box.innerHTML = html; [...box.childNodes].forEach(n => { if (n.tagName === 'SCRIPT') { const s = document.createElement('script'); s.textContent = n.textContent; document.body.appendChild(s); } else document.body.appendChild(n); }); }, part);
    await p.waitForTimeout(1500);
    const m = await p.evaluate(() => {
      const bar = document.querySelector('.looty-jump'), a = bar && bar.querySelector('.looty-jump__rate');
      const badge = document.querySelector('.jdgm-prev-badge[data-average-rating]');
      const info = bar.querySelector('.looty-jump__info').getBoundingClientRect(), br = bar.getBoundingClientRect();
      return { count: document.querySelectorAll('.looty-jump__rate').length, text: a && a.innerText, badge: badge && (badge.getAttribute('data-average-rating') + '・' + badge.getAttribute('data-number-of-reviews') + '件'),
        barH: Math.round(br.height), infoW: Math.round(info.width), rateW: a && Math.round(a.getBoundingClientRect().width), fits: a && a.getBoundingClientRect().right <= info.right + 1 };
    });
    await p.screenshot({ path: `${outDir}/bar_${i}_${dev.replace(/\s/g, '')}.png`, clip: { x: 0, y: p.viewportSize().height - 110, width: p.viewportSize().width, height: 110 } });
    // 押すと口コミ欄へ移るか
    if (m.count) { await p.click('.looty-jump__rate'); await p.waitForTimeout(2500); }
    const after = await p.evaluate(() => { const t = document.getElementById('judgeme_product_reviews'); return t && Math.round(t.getBoundingClientRect().top); });
    out.push(`==== ${dev} ${u.split('/').pop().slice(0, 36)}\n  ${JSON.stringify(m)}\n  バーの高さ 入れる前 ${h0}px → 後 ${m.barH}px・押したあと口コミ欄の上端は画面の上から ${after}px・エラー 前 ${e0} → 後 ${errs.length}（増えた分: ${JSON.stringify([...new Set(errs.slice(e0))])}）`);
    await ctx.close();
  }
  fs.writeFileSync(__dirname + '/rate_check_1215.txt', out.join('\n') + '\n'); console.log(out.join('\n'));
  await b.close();
})();
