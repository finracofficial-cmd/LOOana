# -*- coding: utf-8 -*-
"""12/14 13:5x ユーザー「ここ1〜2時間 Meta がダウンしてるので広告止まってると思う」
広告から来た来訪（utm_medium=paid）と注文を、時間ごとに過去7日の同じ時間と並べる。入力: shop_paid_hourly_1207_1214_1353_raw.json（時刻は UTC 表記）"""
import json, datetime, collections, statistics as st
d = json.load(open('shop_paid_hourly_1207_1214_1353_raw.json'))['data']
J = datetime.timedelta(hours=9)
def jst(s): return datetime.datetime.strptime(s, '%Y-%m-%dT%H:%M:%SZ') + J
S = {}; O = {}
for r in d['s']['tableData']['rows']:
    t = jst(r['hour']); S[(t.date().isoformat(), t.hour)] = int(r['sessions'])
for r in d['o']['tableData']['rows']:
    t = jst(r['hour']); O[(t.date().isoformat(), t.hour)] = int(r['orders'])
T = '2026-12-14'
past = [f'2026-12-{x:02d}' for x in range(7, 14)]
out = []; pr = out.append
pr('時間（日本時間）| 今日 広告からの来訪 | 過去7日の同じ時間（最小〜最大・真ん中）| 今日 注文 | 過去7日 注文（最小〜最大）')
for h in range(8, 14):
    ps = [S[(p, h)] for p in past]; po = [O[(p, h)] for p in past]
    note = '（13:53 までの53分）' if h == 13 else ''
    pr(f'{h:2d}時台{note}: 来訪 {S[(T, h)]:3d} | {min(ps)}〜{max(ps)}・{st.median(ps):.0f} | 注文 {O[(T, h)]} | {min(po)}〜{max(po)}')
open('outage_1353.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
