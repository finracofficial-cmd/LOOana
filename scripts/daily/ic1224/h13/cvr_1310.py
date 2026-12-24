# -*- coding: utf-8 -*-
"""12/24 13時すぎ ユーザー「shopifyのcvr3っておかしいきがする。12時台は80人くらいきて3人買ってた」
Shopify の CVR（買った来訪÷来訪）を時間ごとに並べ、12月の平日の同じ 0〜12時台と比べる。"""
import json, csv, collections, datetime, os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
D = json.load(open('shop_1310_raw.json')); D = D.get('data', D)
R = {int(r['hour_of_day']): [int(r[k]) for k in ('sessions','sessions_with_cart_additions','sessions_that_reached_checkout','sessions_that_completed_checkout')] for r in D['h']['tableData']['rows']}
out = []
S = lambda a, b: [sum(R[h][i] for h in range(a, b + 1)) for i in range(4)]
for n, a, b in (('0時台', 0, 0), ('1〜5時台', 1, 5), ('6〜10時台', 6, 10), ('11時台', 11, 11), ('12時台', 12, 12), ('0〜12時台', 0, 12)):
    v = S(a, b); out.append(f"{n}: 来た人 {v[0]}・カート {v[1]}・買った {v[3]}・CVR {v[3]/v[0]:.2%}")
W = collections.defaultdict(lambda: [0, 0, 0, 0]); H12 = collections.defaultdict(lambda: [0, 0])
for r in csv.DictReader(open('../../../../data/daily/daily_sessions_hour.csv', encoding='utf-8')):
    d = r['date']; h = int(r['hour'])
    if d < '2026-12-01' or d == '2026-12-14' or datetime.date.fromisoformat(d).weekday() > 4: continue
    if h <= 12:
        for i, k in enumerate(('visits', 'cart', 'checkout', 'buy')): W[d][i] += int(r[k])
    if h == 12: H12[d][0] += int(r['visits']); H12[d][1] += int(r['buy'])
t = [sum(v[i] for v in W.values()) for i in range(4)]
c = sorted(v[3] / v[0] for v in W.values()); v = S(0, 12)
out.append(f"12月の平日 {len(W)}日の 0〜12時台: 来た人 {t[0]/len(W):.0f}/日・カート {t[1]/t[0]:.2%}・CVR {t[3]/t[0]:.2%}（日ごと {c[0]:.2%}〜{c[-1]:.2%}・今日より低い日 {sum(x < v[3]/v[0] for x in c)}/{len(c)}）")
a = sum(x[0] for x in H12.values()); b = sum(x[1] for x in H12.values())
out.append(f"12月の平日の 12時台だけ: 来た人 {a/len(H12):.0f}/日・買った {b/len(H12):.1f}/日・CVR {b/a:.2%}（日ごとの買った人数 {sorted(x[1] for x in H12.values())}）")
o = sum(int(r['orders']) for r in D['o']['tableData']['rows']); out.append(f"注文 {o}件（買った来訪は {v[3]}）")
open('cvr_1310.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
