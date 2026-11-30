const { chromium, devices } = require('playwright');
(async () => {
  const b = await chromium.launch();
  const ctx = await b.newContext({ ...devices['iPhone 13'] });
  const page = await ctx.newPage();
  // 計測の通信を止める（Shopify の集計・Meta・Clarity など）
  await page.route('**/*', r => {
    const u = r.request().url();
    if (/monorail|facebook|fbevents|clarity\.ms|google-analytics|googletagmanager|tiktok|\/api\/collect|web-pixels|trekkie|analytics/.test(u)) return r.abort();
    return r.continue();
  });
  const errs = [];
  page.on('pageerror', e => errs.push(e.message.slice(0, 120)));
  const url = process.argv[2];
  await page.goto(url, { waitUntil: 'load', timeout: 60000 });
  await page.waitForTimeout(6000);
  const res = await page.evaluate(() => {
    const H = document.documentElement.scrollHeight, vh = window.innerHeight;
    const pos = sel => { const e = document.querySelector(sel); if (!e) return null; const r = e.getBoundingClientRect(); return +(((r.top + window.scrollY) / H) * 100).toFixed(1); };
    const byText = (t) => { const all = [...document.querySelectorAll('body *')].filter(e => e.children.length < 3 && e.textContent && e.textContent.trim().startsWith(t)); if (!all.length) return null; const r = all[0].getBoundingClientRect(); return +(((r.top + window.scrollY) / H) * 100).toFixed(1); };
    return { H, vh, firstScreen: +((vh / H) * 100).toFixed(1),
      price: pos('.custom-price-wrapper'), lowstock: pos('.low-stock-text'), variants: pos('variant-selects'), bundle: pos('[class*="pumper"], [id*="pumper"], [class*="bundle"]'),
      addToCart: pos('button[name="add"], .product-form__submit'), quickPay: pos('shopify-accelerated-checkout, .shopify-payment-button'),
      description: pos('.product__description'), faq: byText('よくある質問') ?? pos('.accordion'), reviews: pos('#judgeme_product_reviews, .jdgm-review-widget, .jdgm-widget'), related: pos('product-recommendations, .related-products'), footer: pos('footer') };
  });
  console.log(JSON.stringify({ url, ...res, errorsIn6s: errs.length, sampleErrors: [...new Set(errs)].slice(0, 4) }));
  await b.close();
})();
