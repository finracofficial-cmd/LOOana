// 12/18 夕方: ナノガラス脱毛パッド・スマートノーズEMS美顔器・伸縮ガラスクリーナーの公開ページで、
// まとめ買いの枠の「最初に選ばれている段」と値段・追従バー・ボタンを見る。
// 店には何も保存しない・カートは押さない・計測の通信は止める。ページは4回まで（ナノだけ Instagram の名乗りでも1回）。
const { chromium, devices } = require('playwright');
const IG = 'Mozilla/5.0 (iPhone; CPU iPhone OS 18_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Mobile/22B83 Instagram 359.0.0.59.89 (iPhone14,5; iOS 18_1; ja_JP; ja; scale=3.00; 1170x2532; 665236765)';
const PAGES = [
  ['ナノガラス脱毛パッド（Safari）', 'washable-reusable-fuzz-remover', {}],
  ['ナノガラス脱毛パッド（Instagram のアプリ内）', 'washable-reusable-fuzz-remover', { userAgent: IG }],
  ['スマートノーズEMS美顔器（Safari）', 'high-end-nose-massager-white', {}],
  ['伸縮ガラスクリーナー（Safari）', 'nano-fine-fiber-defogging-and-windproof-window-cleaning-brush', {}],
];
(async () => {
  const b = await chromium.launch();
  const out = [];
  for (const [nm, handle, extra] of PAGES) {
    const c = await b.newContext({ ...devices['iPhone 13'], ...extra });
    await c.route('**/*', r => {
      const u = r.request().url();
      if (/facebook|fbevents|google-analytics|googletagmanager|clarity\.ms|monorail|\/api\/collect|tiktok|pinterest|doubleclick/.test(u)) return r.abort();
      if (/\/cart\/add/.test(u)) return r.abort();
      return r.continue();
    });
    const p = await c.newPage();
    const errs = [];
    p.on('pageerror', e => errs.push(String(e).slice(0, 80)));
    const resp = await p.goto('https://looty-japan.com/products/' + handle + '?_c=' + Date.now(), { waitUntil: 'domcontentloaded', timeout: 60000 });
    await p.waitForTimeout(8000);
    const r = await p.evaluate(() => {
      const radios = [...document.querySelectorAll('.pumper_block .basic-tier-radio')].map((e, i) => {
        const card = e.closest('.basic-tier-mount');
        return (i + 1) + '段目 ' + (/--selected/.test(e.className) ? '●選ばれている' : '○') + ' ' + (card ? card.innerText.replace(/\s+/g, ' ').slice(0, 70) : '');
      });
      const btn = [...document.querySelectorAll('button[name="add"], form[action*="/cart/add"] button[type="submit"]')].find(x => x.offsetParent);
      let btnInfo = null;
      if (btn) {
        btn.scrollIntoView({ block: 'center' });
        const rc = btn.getBoundingClientRect();
        const top = document.elementFromPoint(rc.left + rc.width / 2, rc.top + rc.height / 2);
        btnInfo = { text: btn.innerText.replace(/\s+/g, ' ').slice(0, 30), disabled: btn.disabled, covered: !(top === btn || btn.contains(top)), y: Math.round(rc.top + window.scrollY), pageH: document.documentElement.scrollHeight };
      }
      const price = document.querySelector('.price__sale .price-item--sale, .price .price-item');
      const bar = document.getElementById('looty-jump');
      const trust = document.querySelector('.looty-trust');
      const rv = document.querySelector('.looty-jump__rate, [class*="looty-jump__rv"], .looty-jump-rate');
      const sold = /売り切れ|在庫切れ/.test((document.querySelector('.product-form__buttons') || document.body).innerText.slice(0, 400));
      return { radios, btnInfo, price: price ? price.innerText.replace(/\s+/g, ' ') : null, bar: bar ? bar.innerText.replace(/\s+/g, ' ').slice(0, 100) : null,
               trustY: trust ? Math.round(trust.getBoundingClientRect().top + window.scrollY) : null, sold, title: document.title.slice(0, 40) };
    });
    out.push(`■ ${nm}  HTTP ${resp.status()}  エラー ${errs.length}\n  値段の表示: ${r.price}\n  ` + r.radios.join('\n  ') + `\n  ボタン: ${JSON.stringify(r.btnInfo)}\n  追従バー: ${r.bar}\n  安心の4項目の位置(y): ${r.trustY}・売り切れの表示: ${r.sold}`);
    await c.close();
    await new Promise(z => setTimeout(z, 6000));
  }
  console.log(out.join('\n'));
  require('fs').writeFileSync(__dirname + '/tier_check_1218.txt', out.join('\n') + '\n');
  await b.close();
})();
