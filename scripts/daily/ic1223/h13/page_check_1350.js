// 12/23 13:5x: 今日のカートに入れる割合が低い＋14件とも1個 → 来訪の多い2ページで、まとめ買いの枠と「カートに追加する」が動くかを1回ずつ確かめる。
// 計測の通信は止める・カートへの送信は中身だけ読んで止める（お店のカートには入れない）・店には何も保存しない。
const { chromium, devices } = require('playwright');
const IG = 'Mozilla/5.0 (iPhone; CPU iPhone OS 18_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Mobile/22B83 Instagram 359.0.0.59.89 (iPhone14,5; iOS 18_1; ja_JP; ja; scale=3.00; 1170x2532; 665236765)';
const BLOCK = /monorail|facebook\.com\/tr|connect\.facebook\.net|fbevents|google-analytics|googletagmanager|analytics\.tiktok|tiktok|clarity\.ms|\/api\/collect|web-pixels|wpm@|provesrc|doubleclick|pinterest/;
(async () => {
  const b = await chromium.launch(); const out = [];
  for (const [nm, H] of [['W固定スマホ車載ホルダー', 'vacuum-adsorption-car-mobile-phone-folding-360-rotating-suction-cup-bracket'], ['ナノガラス脱毛パッド', 'washable-reusable-fuzz-remover']]) {
    const c = await b.newContext({ ...devices['iPhone 13'], userAgent: IG });
    const adds = []; let n429 = 0;
    await c.route('**/*', r => {
      const u = r.request().url();
      if (/\/cart\/add/.test(u)) { adds.push((r.request().postData() || '').slice(0, 600)); return r.abort(); }
      if (BLOCK.test(u)) return r.abort();
      return r.continue();
    });
    const p = await c.newPage(); const errs = {};
    p.on('pageerror', e => { const k = String(e).slice(0, 70); errs[k] = (errs[k] || 0) + 1; });
    p.on('response', r => { if (r.status() === 429) n429++; });
    let line = `■ ${nm}（Instagram のアプリ内の名乗り・iPhone 13 の大きさ）: `;
    try {
      const resp = await p.goto('https://looty-japan.com/products/' + H, { waitUntil: 'domcontentloaded', timeout: 60000 });
      await p.waitForTimeout(6000);
      const box0 = (await p.evaluate(() => (document.querySelector('.pumper_block') || {}).innerText || '')).replace(/\s+/g, ' ').slice(0, 200);
      const btn = p.locator('button[name="add"]:visible').first();
      const bt = await btn.innerText().catch(() => ''); const dis = await btn.isDisabled().catch(() => null);
      await btn.scrollIntoViewIfNeeded(); await btn.click({ timeout: 8000 }).catch(e => { line += ' [1個のクリック失敗 ' + String(e).slice(0, 60) + ']'; });
      await p.waitForTimeout(2500); const a1 = adds.length;
      const t = p.locator('.pumper_block .basic-tier-mount__left', { hasText: '2個購入' }).first();
      let tierOk = true;
      await t.scrollIntoViewIfNeeded().catch(() => { tierOk = false; }); await t.click({ timeout: 8000 }).catch(e => { tierOk = false; });
      await p.waitForTimeout(1500);
      await btn.scrollIntoViewIfNeeded().catch(() => {}); await btn.click({ timeout: 8000 }).catch(e => { line += ' [2個のクリック失敗 ' + String(e).slice(0, 60) + ']'; });
      await p.waitForTimeout(2500);
      line += `HTTP ${resp.status()}・429 が ${n429}件・まとめ買いの枠「${box0}」\n  ボタン「${bt.trim().slice(0, 14)}」押せない状態=${dis}・1個のまま押す → カートへの送信 ${a1}回・「2個購入」を選べた=${tierOk} → 押す → 送信 計${adds.length}回\n  送信の中身: ` + adds.map(x => decodeURIComponent(x).replace(/\s+/g, ' ').slice(0, 260)).join(' ／ ') + `\n  スクリプトのエラー: ${JSON.stringify(errs).slice(0, 300)}`;
    } catch (e) { line += 'ERR ' + String(e).slice(0, 200); }
    out.push(line); await c.close(); await new Promise(z => setTimeout(z, 9000));
  }
  console.log(out.join('\n')); require('fs').writeFileSync(__dirname + '/page_check_1350.txt', out.join('\n') + '\n'); await b.close();
})();
