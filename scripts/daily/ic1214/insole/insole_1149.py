# -*- coding: utf-8 -*-
"""12/14 11:49 ユーザー「インソールがまた売れた。そこだけ予算増やした方がいい気はする？消化めっちゃしてない？」
入力: meta_insole_1213_1214_1149_raw.json・shop_insole_1213_1214_1149_raw.json・../h09/meta_hourly_1123_1214_raw.json・../../w1213.py（原価・売価）"""
import json, re, math, collections
W = open('../../w1213.py', encoding='utf-8').read()
COST = int(re.search(r"'快適マジックインソール':(\d+)", W).group(1))
B = '52592594340212'
f = lambda s: 0.0 if s in ('null', '', None) else float(s)
m = json.load(open('meta_insole_1213_1214_1149_raw.json'))['data']['data'].splitlines()[1:]
meta = collections.defaultdict(lambda: [0.0] * 5)
for line in m:
    c = next(iter([re.findall(r'"[^"]*"|[^,]+', line.strip())]))
    c = [x.strip('"') for x in c]
    d, ad = c[0], c[4]
    for i, k in enumerate((5, 6, 7, 9, 10)): meta[(d, ad)][i] += f(c[k])
S = json.load(open('shop_insole_1213_1214_1149_raw.json'))['data']
out = []
pr = out.append
sales = collections.defaultdict(lambda: [0, 0, 0.0])   # 日 → 注文・個数・売上（値引後）
tag = collections.defaultdict(lambda: [0, 0, 0.0])
for r in S['a']['tableData']['rows']:
    v = [int(r['orders']), int(r['net_items_sold']), float(r['gross_sales']) + float(r['discounts'])]
    for i in range(3): sales[r['day']][i] += v[i]
    if r['order_utm_content'] == B:
        for i in range(3): tag[r['day']][i] += v[i]
vis = {r['day']: r for r in S['s']['tableData']['rows'] if r['utm_content'] == B}
pr('■ 快適マジックインソール v4-2 広告B（12/13 15:47〜・12/14 は 11:49 の途中）')
tot = [0.0] * 5; T = [0, 0, 0.0]; TT = [0, 0, 0.0]; V = [0, 0, 0, 0]
for d in ('2026-12-13', '2026-12-14'):
    x = meta[(d, B)]; s = sales[d] if d == '2026-12-14' else tag[d]; t = tag[d]
    vv = vis.get(d, {})
    vrow = [int(vv.get(k, 0)) for k in ('sessions', 'sessions_with_cart_additions', 'sessions_that_reached_checkout', 'sessions_that_completed_checkout')]
    gp = s[2] - s[1] * COST
    pr(f"  {d}: 広告費 {x[0]:,.0f}・クリック {x[2]:.0f}・1人 {x[0]/x[2]:.0f}円・Meta カート {x[3]:.0f}・購入 {x[4]:.0f}｜来訪 {vrow[0]}・カート {vrow[1]}・決済画面 {vrow[2]}・購入 {vrow[3]}｜注文 {s[0]}・{s[1]}個（印つき {t[0]}・{t[1]}個）・売上 {s[2]:,.0f}・倍率 {gp/x[0]:.2f}・利益 {gp-x[0]:+,.0f}")
    for i in range(5): tot[i] += x[i]
    for i in range(3): T[i] += s[i]; TT[i] += t[i]
    for i in range(4): V[i] += vrow[i]
gp = T[2] - T[1] * COST; gpt = TT[2] - TT[1] * COST
pr(f"  通算: 広告費 {tot[0]:,.0f}・クリック {tot[2]:.0f}・1人 {tot[0]/tot[2]:.0f}円｜来訪 {V[0]}・カート {V[1]}・購入 {V[3]}")
pr(f"        注文 {T[0]}・{T[1]}個・倍率 {gp/tot[0]:.2f}・利益 {gp-tot[0]:+,.0f}（印つきだけ {TT[0]}・{TT[1]}個・倍率 {gpt/tot[0]:.2f}・利益 {gpt-tot[0]:+,.0f}）")
# 前の出し直し（v3）の割合で、この来訪からこの注文数以上が出る確率
txt = open('../../ic1212/insole_ctr/insole_ctr_1212.txt', encoding='utf-8').read()
def pois_ge(k, lam): return 1 - sum(math.exp(-lam) * lam**i / math.factorial(i) for i in range(k))
for lab, rate in (('v3 1〜2週目', 3.55), ('v3 3〜4週目', 2.40)):
    assert str(rate) in txt, rate
    lam = V[0] * rate / 100
    pr(f"  来訪 {V[0]} で {T[0]}注文以上: {lab}の割合 {rate}% なら見込み {lam:.1f}件・この数以上 {pois_ge(T[0], lam):.1%}")
# 今日の消化の速さ（店全体の過去21日で、11時台までに1日の何割を使うか）
H = json.load(open('../h09/meta_hourly_1123_1214_raw.json'))['data']['data'].splitlines()[1:]
day = collections.defaultdict(lambda: [0.0, 0.0])
for line in H:
    c = [x.strip('"') for x in re.findall(r'"[^"]*"|[^,]+', line.strip())]
    if c[0] >= '2026-12-14': continue
    h = int(c[1][:2]); v = f(c[2])
    day[c[0]][1] += v
    if h <= 10: day[c[0]][0] += v
    elif h == 11: day[c[0]][0] += v * 49 / 60
sh = sorted(a / b for a, b in day.values())
pr(f"■ 店全体で 0時〜11:49 に使う割合（{len(sh)}日）: 真ん中 {sh[len(sh)//2]:.1%}・{sh[0]:.1%}〜{sh[-1]:.1%}")
pr(f"  広告B の今日: {meta[('2026-12-14', B)][0]:,.0f} ÷ 日予算 8,000 ＝ {meta[('2026-12-14', B)][0]/8000:.1%}")
open('insole_1149.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
