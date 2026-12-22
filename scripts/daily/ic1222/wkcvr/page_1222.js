// 12/22 18時台: 買う割合の案を出す前に「もうあるもの・無いもの」を公開ページで確かめる（iPhone 13・計測とカートの通信は止める・何も押さない・2ページ）
const { chromium, devices } = require('playwright'); const S = process.argv[2];
(async () => { const b = await chromium.launch(); const out = [];
 for (const [n, h] of [['ナノガラス脱毛パッド','washable-reusable-fuzz-remover'],['W固定スマホ車載ホルダー','vacuum-adsorption-car-mobile-phone-folding-360-rotating-suction-cup-bracket']]) {
  const c = await b.newContext({ ...devices['iPhone 13'], deviceScaleFactor: 1 });
  await c.route('**/*', r => { const u = r.request().url(); return /\/cart\/(add|change|update)|facebook|fbevents|google-analytics|googletagmanager|clarity\.ms|monorail|\/api\/collect|tiktok|pinterest|doubleclick/.test(u) ? r.abort() : r.continue(); });
  const p = await c.newPage(); const resp = await p.goto('https://looty-japan.com/products/' + h, { waitUntil: 'domcontentloaded', timeout: 60000 }); await p.waitForTimeout(6000);
  const r = await p.evaluate(() => { const Y = e => e ? Math.round(e.getBoundingClientRect().top + scrollY) : null; const q = s => document.querySelector(s);
   const img = [...document.querySelectorAll('.product__media img, media-gallery img')].find(i => i.offsetParent && i.getBoundingClientRect().width > 80); const ib = img && img.getBoundingClientRect();
   const btn = [...document.querySelectorAll('button[name="add"]')].find(x => x.offsetParent); const t = document.body.innerText; const has = k => { const i = t.indexOf(k); return i < 0 ? null : t.slice(Math.max(0, i - 12), i + 28).replace(/\n/g, ' '); };
   return { H: document.documentElement.scrollHeight, imgW: ib && Math.round(ib.width), imgY: Y(img), titleY: Y(q('.product__title')), priceY: Y(q('.price')), pumperY: Y(q('.pumper_block')), addY: Y(btn), trustY: Y(q('.looty-trust')), jump: !!q('.looty-jump'), rate: !!q('.looty-jump__rate'), kw: Object.fromEntries(['使い方','ステップ','STEP','仕様','サイズ','よくある質問','一般的','比較','ギフト','発送','日以内','返品','残り','限定','写真','レビュー'].map(k => [k, has(k)])) }; });
  out.push(n + ' HTTP ' + resp.status() + ' ' + JSON.stringify(r));
  for (let i = 0; i < 4; i++) { await p.evaluate(y => scrollTo(0, y), i * 640); await p.waitForTimeout(900); await p.screenshot({ path: `${S}/${h.slice(0, 8)}_${i}.png` }); }
  await c.close(); await new Promise(z => setTimeout(z, 12000)); }
 console.log(out.join('\n')); require('fs').writeFileSync(__dirname + '/page_1222.txt', out.join('\n') + '\n'); await b.close(); })();
