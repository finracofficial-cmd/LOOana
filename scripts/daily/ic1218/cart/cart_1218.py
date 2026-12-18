# 12/18 20:40 ユーザー「カートが減った理由を分析せな」
# 着いたページ・端末×入口・広告かどうか で「カートに入れる割合」を3つの期間に分けて比べる。
# A＝11/27〜12/07（下がる前）・B＝12/08〜12/14・C＝12/15〜12/18（12/18 は 20:40 まで）
import json, collections, math
D = json.load(open('shop_cart_2040_raw.json'))['data']
NAME = {
 '/products/washable-reusable-fuzz-remover': 'ナノガラス脱毛パッド',
 '/products/nano-fine-fiber-defogging-and-windproof-window-cleaning-brush': '伸縮ガラスクリーナー',
 '/products/vacuum-adsorption-car-mobile-phone-folding-360-rotating-suction-cup-bracket': 'W固定スマホ車載ホルダー',
 '/products/portable-small-wireless-mini-dust-blower': '4-in-1マルチクリーナー',
 '/products/high-end-nose-massager-white': 'スマートノーズEMS美顔器',
 '/products/soft-silicone-car-squeegee-integrated-windshield-glass-scraper-tool-scratch-free-paint-safe-auto-washing-accessory-for-home-use': 'ワイド水切りワイパー',
 '/products/car-day-and-night-sun-goggles': '2WAY防眩サンバイザー',
 '/products/soft-super-sports-shock-absorption-sweat-absorbent-sockliner-with-massage-function': '快適マジックインソール',
 '/products/car-phone-holder-in-car-dashboard': '360°マルチクリップ車載スマホホルダー',
 '/products/waterproof-film-for-car-rearview-mirror': 'クリアビューレインガードフィルム',
 '/': 'トップページ',
 '/products/crystal-combination-glass-nail-file': 'ナノガラス爪やすり',
}
def win(d):
    return 'A' if d <= '2026-12-07' else ('B' if d <= '2026-12-14' else 'C')
def ptail_le(k, lam):
    s, t = 0.0, math.exp(-lam)
    for i in range(k + 1): s += t; t *= lam / (i + 1)
    return s
P = collections.defaultdict(lambda: collections.defaultdict(lambda: [0, 0, 0, 0]))
T = collections.defaultdict(lambda: [0, 0, 0, 0])
for r in D['dl']['tableData']['rows']:
    w = win(r['day']); p = r['landing_page_path']
    v = [int(r[k]) for k in ('sessions', 'sessions_with_cart_additions', 'sessions_that_reached_checkout', 'sessions_that_completed_checkout')]
    for i in range(4): P[p][w][i] += v[i]; T[w][i] += v[i]
out = []
out.append('■ 店全体（着いたページの上位1,000行＝来訪の約98%）')
for w in 'ABC':
    s, c, ch, b = T[w]
    out.append(f"{w}: 来訪 {s}・カートに入れた {c}（{c/s:.2%}）・決済画面 {ch}・購入 {b}（来訪あたり {b/s:.2%}・カートのうち購入 {b/c:.0%}）")
# 分解: 割合の変化 = 来訪の行き先の分（mix）+ 同じページの中の分
pages = [p for p in P if P[p]['A'][0] >= 150]
rest = lambda w: [T[w][i] - sum(P[p][w][i] for p in pages) for i in range(4)]
def rate(x): return x[1] / x[0] if x[0] else 0
mix = within = 0.0
SA, SC = T['A'][0], T['C'][0]
items = [(p, P[p]['A'], P[p]['C']) for p in pages] + [('（そのほかのページ）', rest('A'), rest('C'))]
for p, a, c in items:
    shA, shC = a[0] / SA, c[0] / SC
    mix += (shC - shA) * rate(a); within += shC * (rate(c) - rate(a))
out.append(f"A→C の差 {rate(T['C'])-rate(T['A']):+.2%} ＝ 来訪の行き先が変わった分 {mix:+.2%} ＋ 同じページの中で下がった分 {within:+.2%}")
out.append('\n■ ページごと（来訪｜カート｜割合）A → B → C・C の見込み（A の割合なら）とこの数以下の確率・下がった分への寄与')
rows = []
for p in sorted(pages, key=lambda p: -P[p]['C'][0]):
    a, b, c = P[p]['A'], P[p]['B'], P[p]['C']
    lam = c[0] * rate(a)
    contrib = c[1] - lam
    rows.append((contrib, p))
    out.append(f"{NAME.get(p, p[:50])}: A {a[0]}｜{a[1]}｜{rate(a):.1%} → B {b[0]}｜{b[1]}｜{rate(b):.1%} → C {c[0]}｜{c[1]}｜{rate(c):.1%}"
               f"（見込み {lam:.1f}・以下 {ptail_le(c[1], lam):.1%}・差 {contrib:+.1f}）"
               f"・カートのうち購入 A {a[3]/a[1] if a[1] else 0:.0%} → C {c[3]/c[1] if c[1] else 0:.0%}")
tot_gap = sum(x[0] for x in rows)
out.append(f"上の{len(rows)}ページの C の差の合計 {tot_gap:+.1f}件（来訪 {sum(P[p]['C'][0] for p in pages)}）")
# 日ごと（主なページ）
out.append('\n■ 日ごとのカートに入れる割合（主な5ページ・来訪｜カート）')
key = ['/products/washable-reusable-fuzz-remover', '/products/nano-fine-fiber-defogging-and-windproof-window-cleaning-brush',
       '/products/high-end-nose-massager-white', '/products/vacuum-adsorption-car-mobile-phone-folding-360-rotating-suction-cup-bracket',
       '/products/portable-small-wireless-mini-dust-blower']
dd = collections.defaultdict(dict)
for r in D['dl']['tableData']['rows']:
    if r['landing_page_path'] in key:
        dd[r['day']][r['landing_page_path']] = (int(r['sessions']), int(r['sessions_with_cart_additions']))
out.append('日 ｜ ' + ' ｜ '.join(NAME[k] for k in key))
for d in sorted(dd):
    if d < '2026-12-04': continue
    out.append(d[5:] + ' ｜ ' + ' ｜ '.join((f"{dd[d][k][0]}・{dd[d][k][1]}（{dd[d][k][1]/dd[d][k][0]:.1%}）" if k in dd[d] and dd[d][k][0] else '—') for k in key))
# 端末×入口
out.append('\n■ 端末×入口（来訪｜カート｜割合）A → B → C')
OS = {}
for w in 'ABC':
    for r in D['os' + w]['tableData']['rows']:
        k = (r['session_device_os'], r['referrer_name'])
        OS.setdefault(k, {})[w] = (int(r['sessions']), int(r['sessions_with_cart_additions']))
for k, v in sorted(OS.items(), key=lambda kv: -kv[1].get('C', (0, 0))[0])[:9]:
    def f(w): s, c = v.get(w, (0, 0)); return f"{s}｜{c}｜{(c/s if s else 0):.1%}"
    a = v.get('A', (0, 0)); c = v.get('C', (0, 0)); lam = c[0] * (a[1] / a[0] if a[0] else 0)
    out.append(f"{k[0]}・{k[1] or '入口なし'}: A {f('A')} → B {f('B')} → C {f('C')}（見込み {lam:.1f}・以下 {ptail_le(c[1], lam):.1%}）")
# 広告かどうか
out.append('\n■ 広告から来た人（paid）とそれ以外（日ごと・来訪｜カート｜割合）')
M = collections.defaultdict(lambda: collections.defaultdict(lambda: [0, 0]))
for r in D['nr']['tableData']['rows']:
    k = 'paid' if r['utm_medium'] == 'paid' else 'other'
    M[r['day']][k][0] += int(r['sessions']); M[r['day']][k][1] += int(r['sessions_with_cart_additions'])
for d in sorted(M):
    if d < '2026-12-04': continue
    p, o = M[d]['paid'], M[d]['other']
    out.append(f"{d[5:]} 広告 {p[0]}｜{p[1]}｜{p[1]/p[0]:.1%}　それ以外 {o[0]}｜{o[1]}｜{(o[1]/o[0] if o[0] else 0):.1%}")
for w in 'ABC':
    ps = [M[d]['paid'] for d in M if win(d) == w]; os_ = [M[d]['other'] for d in M if win(d) == w]
    out.append(f"{w}: 広告 {sum(x[1] for x in ps)/sum(x[0] for x in ps):.2%}（来訪 {sum(x[0] for x in ps)}）・それ以外 {sum(x[1] for x in os_)/sum(x[0] for x in os_):.2%}（来訪 {sum(x[0] for x in os_)}）")
open('cart_1218.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
