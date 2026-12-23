// 12/23 13:4x: 今日は14注文とも1個 → 「2個購入」を先に選んでから「カートに追加する」を押し、2個で送られるかを1ページだけ確かめる。
// 計測の通信は止める・カートへの送信は中身だけ読んで止める（お店のカートには入れない）・店には何も保存しない。
const { chromium, devices } = require('playwright');
const IG = 'Mozilla/5.0 (iPhone; CPU iPhone OS 18_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Mobile/22B83 Instagram 359.0.0.59.89 (iPhone14,5; iOS 18_1; ja_JP; ja; scale=3.00; 1170x2532; 665236765)';
const BLOCK = /monorail|facebook\.com\/tr|connect\.facebook\.net|fbevents|google-analytics|googletagmanager|analytics\.tiktok|tiktok|clarity\.ms|\/api\/collect|web-pixels|wpm@|provesrc|doubleclick|pinterest/;
(async () => {
  const b = await chromium.launch(); const out = [];
  const [nm, H] = ['伸縮ガラスクリーナー', 'nano-fine-fiber-defogging-and-windproof-window-cleaning-brush'];
  const c = await b.newContext({ ...devices['iPhone 13'], userAgent: IG });
  const adds = []; let n429 = 0;
  await c.route('**/*', r => {
    const u = r.request().url();
    if (/\/cart\/add/.test(u)) { adds.push((r.request().postData() || '').slice(0, 600)); return r.abort(); }
    if (BLOCK.test(u)) return r.abort();
    return r.continue();
  });
  const p = await c.newPage();
  p.on('response', r => { if (r.status() === 429) n429++; });
  let line = `■ ${nm}（Instagram のアプリ内の名乗り・iPhone 13 の大きさ）: `;
  try {
    const resp = await p.goto('https://looty-japan.com/products/' + H, { waitUntil: 'domcontentloaded', timeout: 60000 });
    await p.waitForTimeout(6000);
    const t = p.locator('.pumper_block').getByText('2個購入', { exact: false }).first();
    let tierOk = true, how = 'click';
    await t.scrollIntoViewIfNeeded({ timeout: 8000 }).catch(() => { tierOk = false; });
    await t.click({ timeout: 8000 }).catch(() => { tierOk = false; });
    await p.waitForTimeout(1500);
    const box = (await p.evaluate(() => (document.querySelector('.pumper_block') || {}).innerText || '')).replace(/\s+/g, ' ').slice(0, 160);
    const btn = p.locator('button[name="add"]:visible').first();
    const bt = await btn.innerText().catch(() => '');
    await btn.scrollIntoViewIfNeeded().catch(() => {}); let addOk = true;
    await btn.click({ timeout: 8000 }).catch(() => { addOk = false; });
    await p.waitForTimeout(3000);
    const first = adds.length ? decodeURIComponent(adds[0]).replace(/\s+/g, ' ').slice(0, 420) : '(送信なし)';
    line += `HTTP ${resp.status()}・429 が ${n429}件\n  「2個購入」を選べた=${tierOk}・ボタン「${bt.trim().slice(0, 14)}」を押せた=${addOk}・カートへの送信 ${adds.length}回\n  最初の送信の中身: ${first}\n  枠の文: ${box}`;
  } catch (e) { line += 'ERR ' + String(e).slice(0, 200); }
  out.push(line); await c.close();
  console.log(out.join('\n')); require('fs').writeFileSync(__dirname + '/page_check_2tier.txt', out.join('\n') + '\n'); await b.close();
})();
