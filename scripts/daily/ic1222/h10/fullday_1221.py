# -*- coding: utf-8 -*-
# 12/21 の終日（Meta）: 12/01〜12/20 の19日（12/14 除く）と比べた 見せる値段・押す割合・1人呼ぶ値段。同じ広告セットどうし（12/15〜20）も。12/22 途中の利益も。
import json, re, collections
D = collections.defaultdict(lambda: [0, 0, 0])
for l in json.load(open('meta_hourly_1201_1222_raw.json'))['data']['data'].splitlines():
    m = re.match(r'\s*(\d{4}-\d\d-\d\d),"\d\d:[^"]*",(.*)', l)
    if m:
        for j, x in enumerate(m.group(2).split(',')): D[m.group(1)][j] += float(x) if x != 'null' else 0
B = [d for d in D if d <= '2026-12-20' and d != '2026-12-14']; b = [sum(D[d][j] for d in B) for j in range(3)]; y = D['2026-12-21']
f = lambda a: f"1,000回 {a[0]/a[1]*1000:,.0f}円・押す割合 {a[2]/a[1]:.2%}・1人 {a[0]/a[2]:.0f}円"
out = [f"12/21 終日: 広告費 {y[0]:,.0f}・{f(y)}", f"12/01〜12/20（19日）: {f(b)}"]
cp = sorted(D[d][0]/D[d][1]*1000 for d in B); pc = sorted(D[d][0]/D[d][2] for d in B)
out.append(f"  12/21 の位置: 1,000回 {sum(x < y[0]/y[1]*1000 for x in cp)}/19（{cp[0]:,.0f}〜{cp[-1]:,.0f}）・1人 {sum(x < y[0]/y[2] for x in pc)}/19（{pc[0]:.0f}〜{pc[-1]:.0f}円）")
A = collections.defaultdict(lambda: collections.defaultdict(lambda: [0, 0, 0]))
for l in json.load(open('meta_adset_hourly_1215_1222_raw.json'))['data']['data'].splitlines()[1:]:
    m = re.match(r'\s*(\d{4}-\d\d-\d\d),(.*),"(\d\d):[^"]*",([^,]*),([^,]*),([^,]*)$', l)
    for j, x in enumerate(m.groups()[3:]): A[m.group(2).strip('"')][m.group(1)][j] += float(x) if x != 'null' else 0
P = [f'2026-12-{x}' for x in range(15, 21)]; ec = ek = c = i = k = 0
for n, d in A.items():
    q = [sum(d[x][j] for x in P if x in d) for j in range(3)]; t = d.get('2026-12-21')
    if t and q[1] > 2000 and t[1] > 200: ec += t[1]*q[0]/q[1]; ek += t[1]*q[2]/q[1]; c += t[0]; i += t[1]; k += t[2]
out.append(f"同じ広告セットどうし（12/15〜20 → 12/21 終日）: 見せる値段 ×{c/ec:.2f}・押す割合 ×{k/ek:.2f}・1人呼ぶ値段 ×{(c/k)/(ec/ek):.2f}")
J = json.load(open('shop_h10_raw.json'))['data']['v']['tableData']['rows']
C = [('油膜', 877), ('ソーラー', 1214), ('4-in-1', 2961), ('ワイド水切り', 963), ('ホットビューラー', 961), ('ガラスクロス', 757)]
s = g = 0
for r in J:
    t = r['product_title'] or ''; q = int(r['net_items_sold']); v = float(r['gross_sales']) + float(r['discounts'])
    if not v: continue
    u = (740 if 'ブラック' in r['product_variant_title'] else 757) if 'ナノガラス脱毛' in t else next(x for w, x in C if w in t)
    s += v; g += u * q
ad = D['2026-12-22'][0]
out.append(f"12/22 0〜10時台（途中）: 売上 {s:,.0f}・原価 {g:,.0f}・広告費 {ad:,.0f}・倍率 {(s-g)/ad:.2f}・利益 {s-g-ad:+,.0f}")
open('fullday_1221.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
