// 12/15 ユーザー「最初から数量を2個で選択させることできる？」: まとめ買いの枠（Pumper）の作りを読む（店には保存しない・カートは触らない・計測の通信は止める）
const { chromium, devices } = require('playwright');
(async () => {
  const b = await chromium.launch();
  const c = await b.newContext({ ...devices['iPhone 13'] });
  await c.route('**/*', r => {
    const u = r.request().url();
    if (/facebook|fbevents|google-analytics|googletagmanager|clarity\.ms|monorail|\/api\/collect|tiktok|pinterest|doubleclick/.test(u)) return r.abort();
    return r.continue();
  });
  const p = await c.newPage();
  await p.goto(process.argv[2], { waitUntil: 'domcontentloaded', timeout: 60000 });
  await p.waitForTimeout(6000);
  const info = await p.evaluate(() => {
    const box = document.querySelector('.pumper_block');
    if (!box) return { found: false };
    const inputs = [...box.querySelectorAll('input')].map(i => ({ type: i.type, name: i.name, value: i.value, checked: i.checked, cls: i.className }));
    const opts = [...box.querySelectorAll('[class*="tier"], [class*="option"], label, li')].slice(0, 12).map(e => ({ tag: e.tagName, cls: String(e.className).slice(0, 80), text: e.innerText.replace(/\s+/g, ' ').slice(0, 80), sel: /active|selected|checked/.test(String(e.className)) }));
    const qty = document.querySelector('input[name="quantity"]');
    const attrs = [...box.attributes].map(a => a.name + '=' + a.value.slice(0, 80));
    const scripts = [...document.scripts].map(s => s.src).filter(s => /pumper/i.test(s));
    return { found: true, attrs, inputs, opts, qty: qty ? qty.value : null, scripts, text: box.innerText.replace(/\s+/g, ' ').slice(0, 400), html: box.outerHTML.slice(0, 2500) };
  });
  console.log(JSON.stringify(info, null, 1));
  await b.close();
})();
