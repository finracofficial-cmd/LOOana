# -*- coding: utf-8 -*-
"""12/24 17:10 ユーザー「1630に注文あったのに。cvrに影響がないぞ」: 16:30 の注文が Shopify の CVR に入っているか"""
import json, csv, collections, os
H = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(H + '/shop_1710_raw.json')); D = D.get('data', D)
R = {int(r['hour_of_day']): [int(r[k]) for k in ('sessions', 'sessions_with_cart_additions', 'sessions_that_completed_checkout')] for r in D['h']['tableData']['rows']}
O = {int(r['hour_of_day']): int(r['orders']) for r in D['o']['tableData']['rows']}
s = lambda a, b, i: sum(v[i] for h, v in R.items() if a <= h <= b)
out = []
for a, b in ((0, 15), (16, 16), (0, 17), (13, 16)):
    n, c, k = (s(a, b, i) for i in range(3))
    out.append(f"{a}〜{b}時台: 来た人 {n}・カート {c}（{c/n:.2%}）・買った {k}・CVR {k/n:.2%}・注文 {sum(v for h, v in O.items() if a <= h <= b)}")
n, k = s(0, 17, 0), s(0, 17, 2)
t = D['t']['tableData']['rows'][0]; assert int(t['sessions']) == n and int(t['sessions_that_completed_checkout']) == k
out.append(f"16:30 の1件が無かったら {k-1}/{n} = {(k-1)/n:.2%}（1件で {1/n:.2%} 動く）")
out.append(f"CVR が 3% に届くには {k}+x 件（来た人 {n} のまま）: {n*.03:.1f} 件")
P = collections.defaultdict(lambda: [0, 0, 0])
import datetime
for r in csv.DictReader(open(H + '/../../../../data/daily/daily_sessions_hour.csv')):
    d = datetime.date.fromisoformat(r['date'])
    if '2026-12-01' <= r['date'] <= '2026-12-23' and d.weekday() < 5 and r['date'] != '2026-12-14' and int(r['hour']) <= 16:
        for i, k2 in enumerate(('visits', 'cart', 'buy')): P[r['date']][i] += int(r[k2])
q = [sum(v[i] for v in P.values()) for i in range(3)]
out.append(f"12月の平日 {len(P)}日の 0〜16時台: 来た人 {q[0]/len(P):.0f}/日・カート {q[1]/q[0]:.2%}・CVR {q[2]/q[0]:.2%}・今日より低い日 {sum(v[2]/v[0] < s(0,16,2)/s(0,16,0) for v in P.values())}")
open(H + '/cvr_1710.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
