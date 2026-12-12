# -*- coding: utf-8 -*-
"""12/09・12/11 の落ち込みが1日のどの時間に寄っているか（テーマの更新 12/09 11:30 の前後も）。
入力: ../h18/shop_hourly_1120_1212_h18_raw.json（来訪・カート・決済・購入の時間別・UTC 表記）"""
import json, datetime, collections
d = json.load(open('../h18/shop_hourly_1120_1212_h18_raw.json'))['data']
H = {}
for r in d['s']['tableData']['rows']:
    t = datetime.datetime.fromisoformat(r['hour'].replace('Z', '+00:00')) + datetime.timedelta(hours=9)
    H[(t.date().isoformat(), t.hour)] = [int(r[k] or 0) for k in ('sessions', 'sessions_with_cart_additions', 'sessions_that_reached_checkout', 'sessions_that_completed_checkout')]
BASE = sorted({k[0] for k in H if '2026-11-27' <= k[0] <= '2026-12-08'})
blocks = [(0, 8, '0〜8時台'), (9, 11, '9〜11時台'), (12, 17, '12〜17時台'), (18, 21, '18〜21時台'), (22, 23, '22〜23時台')]
out = []
for d0 in ['2026-12-09', '2026-12-10', '2026-12-11', '2026-12-12']:
    out.append(f'■ {d0}（基準 11/27〜12/08 の同じ時間との比）')
    for a, b, n in blocks:
        cur = [sum(H.get((d0, h), [0, 0, 0, 0])[i] for h in range(a, b + 1)) for i in range(4)]
        if cur[0] == 0: continue
        bs = [sum(H.get((x, h), [0, 0, 0, 0])[i] for x in BASE for h in range(a, b + 1)) for i in range(4)]
        cart = (cur[1] / cur[0]) / (bs[1] / bs[0]); comp = (cur[3] / max(cur[2], 1)) / (bs[3] / bs[2]); buy = (cur[3] / cur[0]) / (bs[3] / bs[0])
        out.append(f'  {n:<9} 来訪 {cur[0]:>4}・カート {cur[1]:>3}（×{cart:.2f}）・決済画面 {cur[2]:>3}・購入 {cur[3]:>3}（決済の完了 ×{comp:.2f}・来訪あたり ×{buy:.2f}）')
open('hour_1212.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
print('\n'.join(out))
