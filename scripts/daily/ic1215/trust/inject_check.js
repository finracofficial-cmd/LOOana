// 12/15 安心の4項目のコードを、公開ページに仮で入れて確かめる（店には保存しない・計測の通信は止める・カートは触らない）
// 使い方: node inject_check.js <snippet.liquid> <出力フォルダ> <url> [url...]
const fs = require('fs');
const { chromium, devices } = require('playwright');
const [snip, outDir, ...urls] = process.argv.slice(2);
let src = fs.readFileSync(snip, 'utf8')
  .replace(/\{%-? comment -?%\}[\s\S]*?\{%-? endcomment -?%\}/g, '')
  .replace(/\{%-? if template\.name == 'product' -?%\}/, '')
  .replace(/\{%-? endif -?%\}\s*$/, '')
  .replace(/\{%-? for type in shop\.enabled_payment_types -?%\}[\s\S]*?\{%-? endfor -?%\}/, '<span data-fill-pay></span>')
  // Shopify の支払いアイコン（payment_type_svg_tag）: 同じアイコン集の SVG（PAYICONS のフォルダ）を、class を付けてそのまま入れる
  .replace(/\{%-? unless shop\.enabled_payment_types contains '(\w+)' -?%\}\{\{ '\1' \| payment_type_svg_tag: class: '([^']+)' \}\}\{%-? endunless -?%\}/g,
    (_, name, cls) => fs.readFileSync(`${process.env.PAYICONS}/${name}.svg`, 'utf8').trim().replace('<svg ', `<svg class="${cls}" `));
if (/\{%|\{\{/.test(src)) throw new Error('Liquid が残っている');
const BLOCK = /google-analytics|googletagmanager|facebook|fbevents|doubleclick|clarity\.ms|tiktok|pinterest|monorail|\/api\/collect|web-pixels|trekkie|shopify-perf-kit|analytics/i;
(async () => {
  const b = await chromium.launch();
  const out = [];
  for (const [i, u] of urls.entries()) {
    for (const dev of ['iPhone 13', 'iPhone SE']) {
      if (dev === 'iPhone SE' && i > 0) continue;
      const ctx = await b.newContext({ ...devices[dev] });
      await ctx.route('**/*', r => BLOCK.test(r.request().url()) ? r.abort() : r.continue());
      const p = await ctx.newPage();
      const errs = [];
      p.on('pageerror', e => errs.push(String(e.message).slice(0, 80)));
      await p.goto(u, { waitUntil: 'domcontentloaded', timeout: 60000 });
      await p.waitForTimeout(4000);
      const before = errs.length;
      const ov0 = await p.evaluate(() => { const w = innerWidth; const wide = [...document.querySelectorAll('body *')].filter(e => e.getBoundingClientRect().right > w + 1).slice(0, 3).map(e => e.tagName + '.' + [...e.classList].slice(0, 2).join('.')); return { over: document.documentElement.scrollWidth > w, wide }; });
      const btnTop0 = await p.evaluate(() => { const e = document.querySelector('product-form button[name="add"]'); return e && Math.round(e.getBoundingClientRect().top + scrollY); });
      const r = await p.evaluate(html => {
        // お店に入っている版があれば先に外す（12/15 16:07 に本番に入った。新しい文言を確かめるとき用）
        document.querySelectorAll('.looty-trust, #looty-trust-tpl, #looty-pay-extra, [data-looty-pay]').forEach(e => e.remove());
        const box = document.createElement('div'); box.innerHTML = html;
        // template・style はそのまま、script は動かすために作り直す
        [...box.childNodes].forEach(n => {
          if (n.tagName === 'SCRIPT') { const s = document.createElement('script'); s.textContent = n.textContent; document.body.appendChild(s); }
          else document.body.appendChild(n);
        });
        // 2回目を動かしても1つのままか
        const s2 = document.createElement('script'); s2.textContent = [...box.querySelectorAll('script')].map(x => x.textContent).join('') || ''; 
        const tpl = document.getElementById('looty-trust-tpl');
        const fill = tpl && tpl.content.querySelector('[data-fill-pay]');
        return { tpl: !!tpl, fill: !!fill };
      }, src);
      // 支払いマーク: テーマのフッターと同じもの（Liquid の payment_type_svg_tag が出すもの）を写す
      await p.evaluate(() => {
        const blk = document.querySelector('.looty-trust');
        const slot = blk && blk.querySelector('[data-fill-pay]');
        const icons = [...document.querySelectorAll('.list-payment svg, .footer__payment svg')].filter(x => !x.closest('[data-looty-pay]'));
        if (slot) { icons.forEach(s => { const c = s.cloneNode(true); c.setAttribute('class', 'looty-trust__payicon'); slot.parentNode.insertBefore(c, slot); }); slot.remove(); }
      });
      await p.evaluate(() => { const t = document.getElementById('looty-trust-tpl'); /* もう一度入れようとしても増えない */ const n = document.querySelectorAll('.looty-trust').length; window.__n1 = n; });
      await p.waitForTimeout(800);
      const m = await p.evaluate(() => {
        const blks = document.querySelectorAll('.looty-trust');
        const blk = blks[0]; if (!blk) return { count: 0 };
        const rr = blk.getBoundingClientRect();
        const prev = blk.previousElementSibling, next = blk.nextElementSibling;
        const btn = document.querySelector('product-form button[name="add"]');
        const cards = [...blk.querySelectorAll('.looty-trust__card')].map(c => Math.round(c.getBoundingClientRect().height));
        return { count: blks.length, top: Math.round(rr.top + scrollY), h: Math.round(rr.height), w: Math.round(rr.width),
          prev: prev && (prev.className + '｜' + prev.innerText.replace(/\s+/g, ' ').slice(0, 30)),
          next: next && (next.className + '｜' + next.innerText.replace(/\s+/g, ' ').slice(0, 20)),
          btnTop: btn && Math.round(btn.getBoundingClientRect().top + scrollY), cards, pay: blk.querySelectorAll('.looty-trust__payicon').length,
          pageH: document.documentElement.scrollHeight, overflowX: document.documentElement.scrollWidth > innerWidth };
      });
      m.btnTop0 = btnTop0; m.overflowBefore = ov0; m.errsBefore = before; m.errsAfter = errs.length; m.errs = [...new Set(errs)];
      out.push(`==== ${dev} ${u.split('/products/')[1].slice(0, 40)}\n` + JSON.stringify(m));
      if (m.count) {
        const blk = await p.$('.looty-trust');
        await blk.scrollIntoViewIfNeeded();
        await p.waitForTimeout(400);
        const bb = await blk.boundingBox();
        await p.screenshot({ path: `${outDir}/trust_${i}_${dev.replace(/\s/g, '')}.png`, clip: { x: 0, y: Math.max(0, bb.y - 140), width: p.viewportSize().width, height: Math.min(bb.height + 220, 900) } });
      }
      const foot = await p.evaluate(() => { const ul = document.querySelector('.footer .list-payment') || document.querySelector('.list-payment'); if (!ul) return null; const r = ul.getBoundingClientRect(); return { items: ul.children.length, added: ul.querySelectorAll('[data-looty-pay]').length, names: [...ul.querySelectorAll('svg title')].map(t => t.textContent), h: Math.round(r.height), w: Math.round(r.width), svgH: (ul.querySelector('svg') || {}).getBoundingClientRect ? Math.round(ul.querySelector('svg').getBoundingClientRect().height) : null }; });
      fs.appendFileSync(__dirname + '/inject_check_1215.txt', '');
      out.push('  フッター: ' + JSON.stringify(foot));
      if (foot) { const r2 = await p.evaluate(() => { const ul = document.querySelector('.footer .list-payment') || document.querySelector('.list-payment'); const r = ul.getBoundingClientRect(); return { y: r.top + scrollY, h: r.height }; }); await p.screenshot({ fullPage: true, path: `${outDir}/footer_${i}_${dev.replace(/\s/g, '')}.png`, clip: { x: 0, y: Math.max(0, r2.y - 60), width: p.viewportSize().width, height: r2.h + 140 } }); }
      await ctx.close();
      await new Promise(r => setTimeout(r, 4000));
    }
  }
  fs.writeFileSync(__dirname + '/inject_check_1215.txt', out.join('\n') + '\n');
  console.log(out.join('\n'));
  await b.close();
})();
