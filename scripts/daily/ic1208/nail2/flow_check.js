// 12/08 00:3x ナノガラス爪やすり: 12/06 19時台からカート0 → 実際の買い方の流れを1つずつ試す（計測の通信は止める・お店には保存されない）
const { chromium, devices } = require('playwright');
const BLOCK = /facebook|fbcdn|connect\.facebook|google-analytics|googletagmanager|monorail|\/api\/collect|analytics|clarity\.ms|tiktok|doubleclick|pinterest|snapchat|bing\.com|trekkie|web-pixels/;
const PAGE = 'https://looty-japan.com/products/crystal-combination-glass-nail-file?utm_source=facebook&utm_medium=paid&utm_campaign=52589489886412&utm_content=52589490013212';
const IGUA = 'Mozilla/5.0 (iPhone; CPU iPhone OS 18_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Mobile/15E148 Instagram 357.0.0.0.0 (iPhone14,5; iOS 18_1; ja_JP; ja; scale=3.00; 1170x2532; 0)';
async function run(name, ua, flow) {
  const b = await chromium.launch();
  const ctx = await b.newContext({ ...devices['iPhone 13'], ...(ua ? { userAgent: ua } : {}) });
  await ctx.route('**/*', r => { const u = new URL(r.request().url()); const k = u.hostname + u.pathname; return (r.request().resourceType() !== 'document' && BLOCK.test(k)) ? r.abort() : r.continue(); });
  const p = await ctx.newPage(); const errs = [], net = [];
  p.on('pageerror', e => errs.push(String(e).slice(0, 160)));
  p.on('response', async r => { const u = r.url(); if (/\/cart\/(add|change|update)/.test(u)) { let t=''; try { t = (await r.text()).slice(0, 200); } catch(e){} net.push([r.status(), u.replace('https://looty-japan.com',''), t]); } });
  await p.goto(PAGE, { waitUntil: 'domcontentloaded', timeout: 60000 });
  await p.waitForTimeout(5000);
  const st = await p.evaluate(() => {
    const f = document.querySelector('form[action*="/cart/add"] [name="id"]');
    const checked = [...document.querySelectorAll('input[type=radio]:checked')].map(i => (i.name||'') + '=' + (i.value||''));
    const btns = [...document.querySelectorAll('button')].filter(x => /カートに追加|購入|売り切れ/.test(x.innerText)).map(x => [x.innerText.trim().slice(0,30), x.disabled, x.offsetParent !== null]);
    return { formId: f ? f.value : null, checked, btns, sel: [...document.querySelectorAll('select')].map(s => s.name + '=' + s.value) };
  });
  let res = null;
  try { res = await flow(p); } catch (e) { res = 'flow error: ' + String(e).slice(0, 200); }
  await p.waitForTimeout(3000);
  const cart = await p.evaluate(async () => { const r = await fetch('/cart.js'); const j = await r.json(); return j.items.map(i => [i.variant_id, i.variant_title, i.quantity, i.final_line_price]); });
  console.log(`\n=== ${name} ===`); console.log('state', JSON.stringify(st)); console.log('flow', JSON.stringify(res)); console.log('cart', JSON.stringify(cart)); console.log('net', JSON.stringify(net)); console.log('errors', errs.length, JSON.stringify(errs.slice(0, 6)));
  await p.screenshot({ path: __dirname + '/' + name + '.png', fullPage: false });
  await b.close();
}
(async () => {
  const clickAdd = async p => { const btn = p.locator('product-form button[name="add"]').first(); await btn.scrollIntoViewIfNeeded(); await btn.click({ timeout: 10000 }); return 'clicked add'; };
  await run('A_safari_default', null, clickAdd);
  await run('B_ig_default', IGUA, clickAdd);
  await run('C_ig_2pcs', IGUA, async p => {
    const opt = p.getByText('2個購入', { exact: false }).first(); await opt.scrollIntoViewIfNeeded(); await opt.click({ timeout: 10000 }); await p.waitForTimeout(1500);
    const st = await p.evaluate(() => { const f = document.querySelector('form[action*="/cart/add"] [name="id"]'); const q = document.querySelector('form[action*="/cart/add"] [name="quantity"]'); return { id: f && f.value, qty: q && q.value }; });
    await clickAdd(p); return ['selected 2個', st];
  });
  await run('D_ig_black_click', IGUA, async p => {
    const sw = p.getByText('ブラック', { exact: true }).first(); await sw.scrollIntoViewIfNeeded(); await sw.click({ timeout: 10000 }); await p.waitForTimeout(1500);
    const st = await p.evaluate(() => { const f = document.querySelector('form[action*="/cart/add"] [name="id"]'); return f && f.value; });
    await clickAdd(p); return ['clicked ブラック', st];
  });
})();
