// 12/15: まとめ買いの枠で「2個購入」を選んだとき、下の追従バーの「1個購入」・値段が変わるかを見る（カートには入れない・計測の通信は止める）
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
    const bar = async () => p.evaluate(() => { const e = document.querySelector('.looty-jump'); return e ? [...e.querySelectorAll('*')].filter(x => !/^(SCRIPT|STYLE)$/.test(x.tagName) && x.children.length === 0 && (x.innerText || '').trim()).map(x => x.innerText.trim()).join(' | ') : null; });
    const before = await bar();
    // 「2個」を含む選択肢（まとめ買いの枠）を押す
    const opts = await p.evaluate(() => [...document.querySelectorAll('label, button, div, li')].filter(e => /^\s*2(個|本|枚|セット)/.test((e.innerText || '').trim()) && (e.innerText || '').length < 80 && e.offsetParent).slice(0, 5).map(e => e.tagName + '.' + e.className.toString().slice(0, 40) + '｜' + e.innerText.replace(/\s+/g, ' ').slice(0, 40)));
    let clicked = false;
    for (const sel of ['text=/^2(個|本|枚|セット)購入/', 'text=/2(個|本|枚|セット)/']) { try { await p.locator(sel).first().click({ timeout: 3000 }); clicked = true; break; } catch (e) {} }
    await p.waitForTimeout(1500);
    const after = await bar();
    const qty = await p.evaluate(() => { const q = document.querySelector('product-form input[name="quantity"], input[name="quantity"]'); return q ? q.value : null; });
    out.push(`${u.split('/').pop().slice(0, 36)}\n  選択肢: ${JSON.stringify(opts)}\n  押せた: ${clicked}\n  バー（前）: ${before}\n  バー（2個を選んだあと）: ${after}\n  数量の欄: ${qty}`);
    await ctx.close();
  }
  console.log(out.join('\n')); require('fs').writeFileSync(__dirname + '/bundle_bar_1215.txt', out.join('\n') + '\n');
  await b.close();
})();
