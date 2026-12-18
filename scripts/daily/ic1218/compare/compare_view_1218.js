// 12/18 23時台: まとめ買いの枠に「セール前の価格」を出す設定（Pumper compareToPrice）にした後の見え方を確かめる
// 計測の通信は止める・カートには入れない・2ページだけ
const { chromium, devices } = require('playwright');
const pages = process.argv.slice(2);
(async () => {
  const b = await chromium.launch();
  const ctx = await b.newContext({ ...devices['iPhone 13'] });
  await ctx.route('**/*', r => {
    const u = r.request().url();
    if (/facebook|fbevents|google-analytics|googletagmanager|clarity\.ms|\/monorail|\/api\/collect|trekkie|\/cart\/add|tiktok|doubleclick/.test(u)) return r.abort();
    return r.continue();
  });
  for (const u of pages) {
    const p = await ctx.newPage();
    await p.goto(u, { waitUntil: 'domcontentloaded', timeout: 60000 });
    await p.waitForTimeout(6000);
    const info = await p.evaluate(() => {
      const box = document.querySelector('.pumper_block, [class*="pumper"]');
      if (!box) return { found: false };
      box.scrollIntoView({ block: 'center' });
      return { found: true, text: box.innerText.replace(/\n+/g, ' | ').slice(0, 600),
               strike: [...box.querySelectorAll('s, del, [class*="compare"]')].map(e => e.innerText.trim()).filter(Boolean).slice(0, 8) };
    });
    console.log(u.split('/').pop().slice(0, 30), JSON.stringify(info));
    await p.waitForTimeout(800);
    await p.screenshot({ path: process.env.SHOT + '/' + u.split('/').pop().slice(0, 20) + '.png' });
    await p.close();
    await new Promise(r => setTimeout(r, 5000));
  }
  await b.close();
})();
