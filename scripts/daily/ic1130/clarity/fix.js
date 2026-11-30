// 公開ページを確認用ブラウザで開き、HTML の中のタイマーの <script> だけを取り除いた場合のエラー数を比べる（お店には何も保存しない・計測の通信は止める）
const { chromium, devices } = require('playwright');
const RE = /<script>\s*\(function \(\) \{\s*let duration = 20 \* 60;[\s\S]*?<\/script>/g;
async function run(url, strip) {
  const b = await chromium.launch(); const ctx = await b.newContext({ ...devices['iPhone 13'] }); const page = await ctx.newPage();
  let removed = 0;
  await page.route('**/*', async r => {
    const u = r.request().url();
    if (/monorail|facebook|fbevents|clarity\.ms|google-analytics|googletagmanager|tiktok|\/api\/collect|web-pixels|trekkie|analytics/.test(u)) return r.abort();
    if (strip && r.request().resourceType() === 'document') {
      const resp = await r.fetch(); let body = await resp.text(); body = body.replace(RE, () => { removed++; return ''; });
      return r.fulfill({ response: resp, body });
    }
    return r.continue();
  });
  const errs = []; page.on('pageerror', e => errs.push(e.message.slice(0, 80)));
  await page.goto(url, { waitUntil: 'load', timeout: 60000 }); await page.waitForTimeout(10000);
  const ok = await page.evaluate(() => ({ addBtn: !!document.querySelector('button[name="add"]'), low: !!document.querySelector('.low-stock-text') }));
  await b.close();
  const c = {}; errs.forEach(e => c[e] = (c[e] || 0) + 1);
  return { strip, removed, errors10s: errs.length, kinds: c, ...ok };
}
(async () => { for (const u of process.argv.slice(2)) { console.log(u.replace('https://looty-japan.com', ''), JSON.stringify(await run(u, false))); console.log(u.replace('https://looty-japan.com', ''), JSON.stringify(await run(u, true))); } })();
