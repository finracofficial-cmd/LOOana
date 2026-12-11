# -*- coding: utf-8 -*-
"""12/11 09時台: カートに入れる割合が下がったのはいつからか（6時間ごと・Shopify の来訪の時間別）。比べる相手は 11/20〜12/07 の同じ時間帯"""
import json, datetime, collections, math
S = json.load(open('shop_hourly_1120_1211_h10_raw.json'))['data']
j = lambda z: datetime.datetime.fromisoformat(z.replace('Z', '+00:00')) + datetime.timedelta(hours=9)
B = collections.defaultdict(lambda: [0, 0, 0])
for r in S['v']['tableData']['rows']:
    t = j(r['hour']); blk = t.hour // 6
    x = B[(t.date().isoformat(), blk)]; x[0] += int(r['sessions']); x[1] += int(r['sessions_with_cart_additions']); x[2] += int(r['sessions_that_completed_checkout'])
base = collections.defaultdict(lambda: [0, 0, 0])
for (d, b), x in B.items():
    if '2026-11-20' <= d <= '2026-12-07':
        for i in range(3): base[b][i] += x[i]
out = []
lab = {0: '0〜5時台', 1: '6〜11時台', 2: '12〜17時台', 3: '18〜23時台'}
out.append('■ 6時間ごとの カートに入れる割合・来訪あたり購入（11/20〜12/07 の同じ時間帯の割合と、その割合ならこの数以下になる確率）')
for d in ('2026-12-08', '2026-12-09', '2026-12-10', '2026-12-11'):
    for b in range(4):
        x = B.get((d, b))
        if not x or not x[0]: continue
        pc = base[b][1] / base[b][0]; po = base[b][2] / base[b][0]
        lam = x[0] * pc; p = sum(math.exp(-lam + k * math.log(lam) - math.lgamma(k + 1)) for k in range(x[1] + 1))
        out.append(f"  {d[5:]} {lab[b]}: 来訪 {x[0]}・カート {x[1]}（{x[1]/x[0]:.1%}｜ふだん {pc:.1%}・この数以下 {p:.1%}）・購入 {x[2]}（{x[2]/x[0]:.2%}｜ふだん {po:.2%}）")
open('cart_blocks_h10_1211.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
# 昨夜 18時台から続けて低い3つの時間帯を合わせる
sel = [('2026-12-10', 3), ('2026-12-11', 0), ('2026-12-11', 1)]
v = sum(B[k][0] for k in sel); c = sum(B[k][1] for k in sel); lam = sum(B[k][0] * base[k[1]][1] / base[k[1]][0] for k in sel)
p = sum(math.exp(-lam + k * math.log(lam) - math.lgamma(k + 1)) for k in range(c + 1))
s_ = f'  合わせて（12/10 18時台〜12/11 11:3x）: 来訪 {v}・カート {c}（{c/v:.1%}）｜ふだんの割合なら {lam:.1f}・この数以下 {p:.2%}'
open('cart_blocks_h10_1211.txt', 'a', encoding='utf-8').write(s_ + '\n'); print(s_)
