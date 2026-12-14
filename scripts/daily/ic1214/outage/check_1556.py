# -*- coding: utf-8 -*-
"""12/14 15:56 ユーザー「いま復活したかな？広告」。広告から来た来訪（utm_medium=paid）と注文を時間別に、過去7日の同じ時間と並べる。
入力: shop_paid_hourly_1207_1214_1556_raw.json（s＝広告からの来訪・時間別／o＝注文・時間別。時刻は UTC 表記）"""
import json, datetime, collections
d = json.load(open('shop_paid_hourly_1207_1214_1556_raw.json', encoding='utf-8'))['data']
S = collections.defaultdict(dict); O = collections.defaultdict(dict)
for k, D in (('s', S), ('o', O)):
    for r in d[k]['tableData']['rows']:
        t = datetime.datetime.fromisoformat(r['hour'].replace('Z', '+00:00')) + datetime.timedelta(hours=9)
        D[t.date().isoformat()][t.hour] = r
today = '2026-12-14'; past = [x for x in sorted(S) if x < today and x >= '2026-12-07']
out = ['12/14 広告から来た来訪（utm_medium=paid）・注文・時間別（15時台は 15:56 まで）']
for h in range(10, 16):
    ps = [int(S[x][h]['sessions']) for x in past if h in S[x]]
    po = [int(O[x][h]['orders']) for x in past if h in O[x]]
    out.append(f"{h:2d}時台 来訪 {S[today][h]['sessions']}（過去7日 {min(ps)}〜{max(ps)}）・カート {S[today][h]['sessions_with_cart_additions']}・注文 {O[today][h]['orders']}（過去7日 {min(po)}〜{max(po)}）")
open('check_1556.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
