// 12/15 ③ 第3版のパソコン・タブレット版（ユーザー「PCやタブレットにも出してもいいんじゃない」）。第3版（タブ型のボタン・枠が見える間はバーを隠す・口コミ欄では隠さない）も同じ形で確かめる。第2版: 追従バーが「上（★と同時）で出る・カートに追加するが見えている間は隠れる・口コミ欄で隠れる・その下でまた出る」かを確かめる
// 公開ページに③の部分だけ仮で差し込む（店には保存しない・計測の通信は止める・カートは触らない）
// 使い方: node rate_check2.js <snippet.liquid> <出力フォルダ> <url...>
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
  for (const [i, u] of urls.entries()) for (const dev of ['パソコン', 'iPad Mini']) {
    const ctx = await b.newContext(dev === 'パソコン' ? { viewport: { width: 1440, height: 900 } } : { ...devices[dev] });
    const p = await ctx.newPage();
    const errs = []; p.on('pageerror', e => errs.push(String(e.message).slice(0, 60)));
    await p.route('**/*', r => BLOCK.test(r.request().url()) ? r.abort() : r.continue());
    await p.goto(u, { waitUntil: 'domcontentloaded', timeout: 60000 });
    await p.waitForTimeout(5000);
    const shownAtTopBefore = await p.evaluate(() => { const r = document.getElementById('looty-jump').getBoundingClientRect(); return r.top < window.innerHeight - 5; });
    const e0 = errs.length;
    // 本番にはもう③の第2版（12/15 17:15 にユーザーが入れた）が入っているので、確認用ブラウザの中だけで止めてから新しい版を差し込む
    await p.evaluate(() => {
      document.querySelectorAll('.looty-jump__rate').forEach(e => e.remove());
      const bar = document.getElementById('looty-jump');
      if (bar) { bar.classList.remove('looty-jump--rv'); new MutationObserver(() => { if (bar.classList.contains('looty-jump--rv')) bar.classList.remove('looty-jump--rv'); }).observe(bar, { attributes: true, attributeFilter: ['class'] }); }
    });
    await p.evaluate(html => { const box = document.createElement('div'); box.innerHTML = html; [...box.childNodes].forEach(n => { if (n.tagName === 'SCRIPT') { const s = document.createElement('script'); s.textContent = n.textContent; document.body.appendChild(s); } else document.body.appendChild(n); }); }, part);
    await p.waitForTimeout(1500);
    const state = async (label, how) => {
      await p.evaluate(how); await p.waitForTimeout(900);
      return p.evaluate(l => {
        const bar = document.getElementById('looty-jump'), r = bar.getBoundingClientRect();
        const add = document.querySelector('product-form form[action*="/cart/add"] button[name="add"]') || document.querySelector('button.product-form__submit');
        const ar = add && add.getBoundingClientRect(), w = document.getElementById('judgeme_product_reviews').getBoundingClientRect();
        const badge = document.querySelector('.jdgm-prev-badge'), br = badge && badge.getBoundingClientRect();
        const box = document.querySelector('.pumper_block'), xr = box && box.getBoundingClientRect();
        const tab = document.querySelector('.looty-jump__rate'), tr = tab && tab.getBoundingClientRect(), tabOn = tab && getComputedStyle(tab).visibility === 'visible' && tr.top < window.innerHeight - 5;
        const vis = x => x && x.bottom > 0 && x.top < window.innerHeight;
        return `${l}: バー ${r.top < window.innerHeight - 5 ? '出ている' : '隠れている'}（${bar.className.replace('looty-jump', '').trim() || '—'}）・上の★ ${vis(br) ? '画面内' : '画面外'}・カートに追加する ${vis(ar) ? '画面内' : '画面外'}・口コミ欄 ${vis(w) ? '画面内' : '画面外'}・まとめ買いの枠 ${vis(xr) ? '画面内' : '画面外'}・ボタン ${tabOn ? '見える（幅' + Math.round(tr.width) + 'px・左' + Math.round(tr.left) + '〜右' + Math.round(tr.right) + '／画面' + window.innerWidth + '）' : '見えない'}`;
      }, label);
    };
    const lines = [];
    lines.push(await state('① ページのいちばん上', () => window.scrollTo(0, 0)));
    await p.screenshot({ path: `${outDir}/top_${i}_${dev.replace(/\s/g, '')}.png` });
    lines.push(await state('①b まとめ買いの枠が下から入ってきた', () => { const x = document.querySelector('.pumper_block'); if (x) window.scrollTo(0, x.getBoundingClientRect().top + window.pageYOffset - window.innerHeight * 0.8); }));
    lines.push(await state('①c まとめ買いの枠がまるごと見える', () => { const x = document.querySelector('.pumper_block'); if (x) window.scrollTo(0, x.getBoundingClientRect().top + window.pageYOffset - 20); }));
    lines.push(await state('② 「カートに追加する」が見える位置', () => { const a = document.querySelector('product-form form[action*="/cart/add"] button[name="add"]') || document.querySelector('button.product-form__submit'); a.scrollIntoView({ block: 'center' }); }));
    lines.push(await state('③ ページの真ん中', () => window.scrollTo(0, document.documentElement.scrollHeight * 0.5)));
    lines.push(await state('④ 口コミ欄の頭', () => { const w = document.getElementById('judgeme_product_reviews'); window.scrollTo(0, w.getBoundingClientRect().top + window.pageYOffset - 12); }));
    await p.screenshot({ path: `${outDir}/reviews_${i}_${dev.replace(/\s/g, '')}.png`, clip: { x: 0, y: p.viewportSize().height - 140, width: p.viewportSize().width, height: 140 } });
    lines.push(await state('⑤ 口コミ欄の最後のあたり', () => { const w = document.getElementById('judgeme_product_reviews'); window.scrollTo(0, w.getBoundingClientRect().bottom + window.pageYOffset - window.innerHeight * 0.5); }));
    lines.push(await state('⑥ ページのいちばん下', () => window.scrollTo(0, document.documentElement.scrollHeight)));
    // 真ん中から★のリンクを押す
    await p.evaluate(() => window.scrollTo(0, document.documentElement.scrollHeight * 0.5)); await p.waitForTimeout(900);
    await p.screenshot({ path: `${outDir}/mid_${i}_${dev.replace(/\s/g, '')}.png`, clip: { x: 0, y: p.viewportSize().height - 140, width: p.viewportSize().width, height: 140 } });
    const hasLink = await p.$('.looty-jump__rate');
    if (hasLink) { await p.click('.looty-jump__rate'); await p.waitForTimeout(2500); }
    lines.push(await state('⑦ 真ん中で「口コミ◯件 ›」を押したあと', () => 0));
    const rate = await p.evaluate(() => { const a = document.querySelector('.looty-jump__rate'); return a ? a.innerText.replace(/\s+/g, ' ') : 'なし'; });
    out.push(`==== ${dev} ${u.split('/').pop().slice(0, 40)}・バーの★: ${rate}・入れる前のいちばん上でバーは ${shownAtTopBefore ? '出ていた' : '隠れていた'}\n  ` + lines.join('\n  ') + `\n  エラー 入れる前 ${e0} → 後 ${errs.length}（増えた分: ${JSON.stringify([...new Set(errs.slice(e0))])}）`);
    await ctx.close();
  }
  fs.writeFileSync(__dirname + '/rate_check4_1215.txt', out.join('\n') + '\n'); console.log(out.join('\n'));
  await b.close();
})();
