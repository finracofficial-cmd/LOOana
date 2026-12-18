// 12/18 21時台: 商品ページの上から 2,300px（画像の下〜「カートに追加する」まで）を縦長に写す。計測の通信は止め、何も押さない。
const { chromium, devices } = require('playwright');
const SHOT = '/tmp/claude-0/-home-user-LOOana/91ae6ee3-db77-5228-ad52-aeac6ce2aa54/scratchpad/audit1218';
(async () => {
  const b = await chromium.launch();
  const ctx = await b.newContext({ ...devices['iPhone 13'], deviceScaleFactor: 1 });
  await ctx.route(/(facebook\.net|facebook\.com\/tr|monorail|\/api\/collect|analytics|clarity\.ms|googletagmanager|google-analytics|tiktok|doubleclick)/, r => r.abort());
  await ctx.route(/\/cart\/add/, r => r.abort());
  const p = await ctx.newPage();
  await p.goto('https://looty-japan.com' + process.argv[2], { waitUntil: 'load', timeout: 60000 });
  await p.waitForTimeout(4000);
  await p.addStyleTag({ content: '.looty-jump{display:none!important}' });   // 下の固定バーは写さない（位置の確認のため）
  await p.screenshot({ path: `${SHOT}/${process.argv[3]}_a.png`, fullPage: true, clip: { x: 0, y: 480, width: 390, height: 1000 } });
  await p.screenshot({ path: `${SHOT}/${process.argv[3]}_b.png`, fullPage: true, clip: { x: 0, y: 1480, width: 390, height: 1000 } });
  const t = await p.evaluate(() => {
    const out = []; const seen = new Set();
    for (const e of document.querySelectorAll('main *')) {
      if (e.offsetParent === null || e.children.length > 0) continue;
      const tx = (e.innerText || '').trim().replace(/\s+/g, ' '); if (!tx || tx.length > 80 || seen.has(tx)) continue;
      const y = Math.round(e.getBoundingClientRect().top + scrollY); if (y < 480 || y > 2500) continue;
      seen.add(tx); out.push(y + ' ' + tx);
    }
    return out.slice(0, 80);
  });
  console.log(t.join('\n'));
  await b.close();
})();
