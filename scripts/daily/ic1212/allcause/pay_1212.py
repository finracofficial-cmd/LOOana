# -*- coding: utf-8 -*-
"""12/09〜12/11 に落ちたのは「カードの注文」だけか（カード以外＝PayPay・メルペイ・Paidy は落ちていないか）。
入力: gateway_daily_1113_1212_raw.json（日ごとの注文数と、そのうち Shopify Payments＝カード等の数）・
      ../why_swing/shop_daily_0629_1211_raw.json（決済画面まで来た来訪・買い終えた来訪）"""
import json, math, statistics as st, datetime
g = json.load(open('gateway_daily_1113_1212_raw.json'))['data']
days = sorted({k[1:] for k in g})
T = {d: g['t' + d]['count'] for d in days}; C = {d: g['c' + d]['count'] for d in days}
N = {d: T[d] - C[d] for d in days}
BAD = ['1209', '1210', '1211']
base = [d for d in days if d < '1209']
out = []; pr = out.append
pr('■ 日ごとの注文（カード＝Shopify Payments・カード以外＝PayPay/メルペイ/Paidy）')
for d in days:
    pr(f"  {d[:2]}/{d[2:]} 注文 {T[d]:>3}｜カード {C[d]:>3}｜カード以外 {N[d]:>2}｜カードの割合 {C[d]/T[d]:.1%}{'  ←' if d in BAD else ''}")
bc, bn = sum(C[d] for d in base), sum(N[d] for d in base)
pr(f'\n基準 11/13〜12/08（{len(base)}日）: カード 1日 {bc/len(base):.1f}件・カード以外 {bn/len(base):.1f}件・カードの割合 {bc/(bc+bn):.1%}')
cc, cn = sum(C[d] for d in BAD), sum(N[d] for d in BAD)
pr(f'12/09〜12/11（3日）: カード 1日 {cc/3:.1f}件（基準の ×{cc/3/(bc/len(base)):.2f}）・カード以外 1日 {cn/3:.1f}件（×{cn/3/(bn/len(base)):.2f}）・カードの割合 {cc/(cc+cn):.1%}')
p = bn / (bc + bn); n = cc + cn
z = (cn - n * p) / math.sqrt(n * p * (1 - p))
pr(f'  カード以外の割合が基準どおりなら 3日で {n*p:.1f}件 → 実際 {cn}件（{z:+.1f}σ）')
# 基準の中で、3日ずつ動かしたときのカードの割合のばらつき
sh = []
for i in range(len(base) - 2):
    w = base[i:i + 3]; sh.append(sum(C[x] for x in w) / sum(T[x] for x in w))
pr(f'  基準の中の3日ずつ（{len(sh)}回）のカードの割合: {min(sh):.1%}〜{max(sh):.1%}（12/09〜11 は {cc/(cc+cn):.1%}・これ以下の回 {sum(1 for v in sh if v <= cc/(cc+cn))}回）')
# 決済画面から買い終えた割合（日ごと・166日）
a = json.load(open('../why_swing/shop_daily_0629_1211_raw.json'))['data']['a']['tableData']['rows']
R = [(r['day'], int(r['sessions_that_reached_checkout']), int(r['sessions_that_completed_checkout'])) for r in a]
pr('\n■ 決済画面まで来た人のうち買い終えた割合（前後7日ずつの中央値との比・166日）')
zs = {}
for i, (d, k, c) in enumerate(R):
    win = [x[2] / x[1] for x in R[max(0, i - 7):i] + R[i + 1:i + 8]]
    m = st.median(win); zs[d] = (c - k * m) / math.sqrt(k * m * (1 - m))
    if d >= '2026-12-01': pr(f'  {d[5:]} 決済画面 {k}・買い終えた {c}（{c/k:.1%}・前後の中央値 {m:.1%}・{zs[d]:+.1f}σ）')
low = sorted(zs.items(), key=lambda x: x[1])[:8]
pr('  166日で低かった順: ' + '・'.join(f'{d[5:]}（{v:+.1f}σ）' for d, v in low))
open('pay_1212.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
