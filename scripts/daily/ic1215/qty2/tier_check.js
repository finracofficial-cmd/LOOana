// 12/15 17:5x 「デフォルト2個」に変えたあとの公開ページ: どの段が選ばれているか・追従バーの表示・テーマの数量欄（店には保存しない・カートは触らない・計測の通信は止める）
const { chromium, devices } = require('playwright');
(async () => {
  const b = await chromium.launch();
  const c = await b.newContext({ ...devices['iPhone 13'] });
  await c.route('**/*', r => {
    const u = r.request().url();
    if (/facebook|fbevents|google-analytics|googletagmanager|clarity\.ms|monorail|\/api\/collect|tiktok|pinterest|doubleclick/.test(u)) return r.abort();
    return r.continue();
  });
  const out = [];
  for (const url of process.argv.slice(2)) {
    const p = await c.newPage();
    await p.goto(url + '?_c=' + Date.now(), { waitUntil: 'domcontentloaded', timeout: 60000 });
    await p.waitForTimeout(7000);
    const r = await p.evaluate(() => {
      const radios = [...document.querySelectorAll('.pumper_block .basic-tier-radio')].map((e, i) => {
        const card = e.closest('.basic-tier-mount');
        return (i + 1) + '段目 ' + (/--selected/.test(e.className) ? '●選ばれている' : '○') + ' ' + (card ? card.querySelector('.basic-tier-mount__header').innerText.replace(/\s+/g, ' ') : '');
      });
      const q = document.querySelector('form[action*="/cart/add"] input[name="quantity"]');
      const bar = document.getElementById('looty-jump');
      return { radios, themeQty: q ? q.value : null, bar: bar ? bar.innerText.replace(/\s+/g, ' ').slice(0, 120) : null };
    });
    out.push(url.split('/products/')[1].slice(0, 30) + '\n  ' + r.radios.join('\n  ') + '\n  テーマの数量欄: ' + r.themeQty + '\n  追従バー: ' + r.bar);
    await p.close();
  }
  console.log(out.join('\n'));
  require('fs').writeFileSync(__dirname + '/tier_check_1215.txt', out.join('\n') + '\n');
  await b.close();
})();
