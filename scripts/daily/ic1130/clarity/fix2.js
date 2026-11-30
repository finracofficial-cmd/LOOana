// 20分タイマーの script だけ除いたとき、見えている15分タイマー（#persistent-timer）が動き続けるか
const { chromium, devices } = require('playwright');
const RE = /<script>\s*\(function \(\) \{\s*let duration = 20 \* 60;[\s\S]*?<\/script>/g;
(async () => {
  for (const strip of [false, true]) {
    const b = await chromium.launch(); const ctx = await b.newContext({ ...devices['iPhone 13'] }); const page = await ctx.newPage(); let removed = 0;
    await page.route('**/*', async r => {
      if (/monorail|facebook|fbevents|clarity\.ms|google-analytics|googletagmanager|tiktok|\/api\/collect|web-pixels|trekkie|analytics/.test(r.request().url())) return r.abort();
      if (strip && r.request().resourceType() === 'document') { const resp = await r.fetch(); const body = (await resp.text()).replace(RE, () => { removed++; return ''; }); return r.fulfill({ response: resp, body }); }
      return r.continue();
    });
    const errs = []; page.on('pageerror', e => errs.push(e.message));
    await page.goto(process.argv[2], { waitUntil: 'load', timeout: 60000 }); await page.waitForTimeout(4000);
    const t1 = await page.textContent('#persistent-timer'); await page.waitForTimeout(3000); const t2 = await page.textContent('#persistent-timer');
    const bar = await page.textContent('.mini-timer-bar');
    console.log(JSON.stringify({ strip, removed, visibleTimer: [t1, t2], bar: bar.trim().replace(/\s+/g, ' '), errors: errs.length }));
    await b.close();
  }
})();
