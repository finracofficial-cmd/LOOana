// 12/15 ユーザー「novale.jp …深く分析してみて」: 競合の公開ページを iPhone で開き、上から順に何が出ているかを記録する
// 計測の通信は止める・購入しない・カートに入れない・4ページだけ・間をあける
const { chromium, devices } = require('playwright');
const BLOCK = /facebook|fbcdn|google-analytics|googletagmanager|monorail|\/api\/collect|analytics|clarity\.ms|tiktok|doubleclick|pinterest|snapchat|bing\.com|trekkie|web-pixels|line-scdn|tr\.line/;
const URLS = process.argv.length > 3 ? process.argv.slice(3) : ['https://novale.jp/', 'https://novale.jp/products/wide-silicone-squeegee',
              'https://novale.jp/products/leather-headrest-hook', 'https://novale.jp/products/windshield-cleaner'];
const OUT = process.argv[2];
(async () => {
  const b = await chromium.launch();
  const ctx = await b.newContext({ ...devices['iPhone 13'] });
  await ctx.route('**/*', r => BLOCK.test(r.request().url()) ? r.abort() : r.continue());
  const out = [];
  for (const [i, u] of URLS.entries()) {
    const p = await ctx.newPage();
    await p.goto(u, { waitUntil: 'domcontentloaded', timeout: 60000 });
    await p.waitForTimeout(5000);
    // 下までゆっくりスクロール（遅れて出る部品を出す）
    const H0 = await p.evaluate(() => document.documentElement.scrollHeight);
    for (let y = 0; y < H0; y += 700) { await p.evaluate(y => scrollTo(0, y), y); await p.waitForTimeout(150); }
    await p.evaluate(() => scrollTo(0, 0)); await p.waitForTimeout(1000);
    const r = await p.evaluate(() => {
      const H = document.documentElement.scrollHeight;
      const lines = []; const seen = new Set();
      const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
      let n;
      while ((n = walker.nextNode())) {
        const t = n.textContent.replace(/\s+/g, ' ').trim(); if (t.length < 2) continue;
        const el = n.parentElement; if (!el || ['SCRIPT', 'STYLE', 'NOSCRIPT'].includes(el.tagName)) continue;
        const cs = getComputedStyle(el); if (cs.display === 'none' || cs.visibility === 'hidden' || cs.opacity === '0') continue;
        const rc = el.getBoundingClientRect(); if (rc.width === 0 || rc.height === 0) continue;
        const y = Math.round(rc.top + scrollY);
        const k = t.slice(0, 60); if (seen.has(k)) continue; seen.add(k);
        lines.push({ y, pct: Math.round(y / H * 100), fixed: cs.position === 'fixed' || cs.position === 'sticky', t: t.slice(0, 120), c: (el.className || '').toString().slice(0, 40) });
      }
      lines.sort((a, b) => a.y - b.y);
      const fixed = [...document.querySelectorAll('body *')].filter(e => { const s = getComputedStyle(e); return (s.position === 'fixed' || s.position === 'sticky') && e.getBoundingClientRect().height > 20 && s.display !== 'none' && s.visibility !== 'hidden'; })
        .map(e => ({ tag: e.tagName, cls: (e.className || '').toString().slice(0, 50), txt: e.innerText.replace(/\s+/g, ' ').slice(0, 100), top: Math.round(e.getBoundingClientRect().top), h: Math.round(e.getBoundingClientRect().height) }));
      const add = document.querySelector('form[action*="/cart/add"] button[type="submit"], button[name="add"]');
      return { H, addY: add ? Math.round(add.getBoundingClientRect().top + scrollY) : null, addTxt: add ? add.innerText.trim() : null, fixed: fixed.slice(0, 12), lines };
    });
    out.push('==== ' + u + `\n高さ ${r.H}px・カートのボタン ${r.addY}px「${r.addTxt}」\n[固定で出る部品]\n` + r.fixed.map(f => `  ${f.tag}.${f.cls} top${f.top} h${f.h}: ${f.txt}`).join('\n') +
      '\n[上から順の文字]\n' + r.lines.map(l => `  ${String(l.pct).padStart(3)}% ${l.y}${l.fixed ? '(固定)' : ''} ${l.t}`).join('\n'));
    // 画面写真は撮らない（リポジトリに入れないため）
    await p.close();
    await new Promise(res => setTimeout(res, 4000));
  }
  require('fs').writeFileSync(OUT, out.join('\n\n'));
  console.log(out.map(s => s.slice(0, 300)).join('\n\n'));
  await b.close();
})();
