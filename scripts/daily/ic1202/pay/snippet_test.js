// 12/02 渡すコード（data/drafts/payment-methods-snippet-2026-12-02.liquid）の <template>・<style>・<script> をそのまま公開ページに入れて動くか見る。
// Liquid の部分（支払いマークの繰り返し）は、同じ payment_type_svg_tag が出しているフッターのマークで置き換える（iPhone 13・計測は止める・お店には保存しない）
const { chromium, devices } = require('playwright'); const fs = require('fs');
const BLOCK = /monorail|facebook\.com\/tr|connect\.facebook\.net|google-analytics|googletagmanager|analytics\.tiktok|clarity\.ms|\/api\/collect|web-pixels|wpm@|provesrc|doubleclick/i;
const SRC = fs.readFileSync('/home/user/LOOana/data/drafts/payment-methods-snippet-2026-12-02.liquid', 'utf8');
const tpl = SRC.slice(SRC.indexOf('<template'), SRC.indexOf('</template>') + 11);
const css = SRC.slice(SRC.indexOf('<style>') + 7, SRC.indexOf('</style>'));
const js = SRC.slice(SRC.indexOf('<script>') + 8, SRC.indexOf('</script>'));
const PAGES = ['nano-fine-fiber-defogging-and-windproof-window-cleaning-brush', 'car-day-and-night-sun-goggles', 'soft-silicone-car-squeegee-integrated-windshield-glass-scraper-tool-scratch-free-paint-safe-auto-washing-accessory-for-home-use', 'washable-reusable-fuzz-remover', 'portable-small-wireless-mini-dust-blower', 'crystal-combination-glass-nail-file'];
(async () => {
  const b = await chromium.launch();
  for (const h of PAGES) {
    const ctx = await b.newContext({ ...devices['iPhone 13'], locale: 'ja-JP' });
    await ctx.route('**/*', r => BLOCK.test(r.request().url()) ? r.abort() : r.continue());
    const p = await ctx.newPage(); const errs = []; p.on('pageerror', e => errs.push(String(e).slice(0, 80)));
    await p.goto('https://looty-japan.com/products/' + h, { waitUntil: 'load', timeout: 60000 }); await p.waitForTimeout(3500);
    const r = await p.evaluate(({ tpl, css, js }) => {
      const want = ['Visa', 'Mastercard', 'JCB', 'American Express', 'Apple Pay', 'Google Pay'];
      const icons = want.map(w => [...document.querySelectorAll('.footer__payment svg')].find(s => (s.querySelector('title') || {}).textContent === w)).filter(Boolean).map(s => s.outerHTML).join('');
      const t = tpl.replace(/\{%-[\s\S]*?endfor -%\}/, icons).replace(/\{%-[^%]*-%\}/g, '');
      document.body.insertAdjacentHTML('beforeend', t + '<style>' + css + '</style>');
      const btn = document.querySelector('product-form button[name="add"]'); const before = Math.round(btn.getBoundingClientRect().top + scrollY);
      (new Function(js))(); (new Function(js))();
      const el = document.querySelectorAll('.looty-pay'); const prev = el[0] && el[0].previousElementSibling, next = el[0] && el[0].nextElementSibling;
      return { count: el.length, before, after: Math.round(btn.getBoundingClientRect().top + scrollY), prev: prev && (prev.innerText || prev.className).replace(/\s+/g, ' ').slice(0, 25), next: next && (next.innerText || '').replace(/\s+/g, ' ').slice(0, 25), svgs: el[0] ? el[0].querySelectorAll('svg').length : 0 };
    }, { tpl, css, js });
    console.log(h.slice(0, 30), JSON.stringify(r), errs.length ? 'pageerror ' + errs.length : '');
    await ctx.close();
  }
  await b.close();
})();
