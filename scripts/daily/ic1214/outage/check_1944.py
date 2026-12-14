# -*- coding: utf-8 -*-
"""12/14 19:44 ユーザー「復旧した？」。Meta の時間別（今日）と、Shopify の広告から来た来訪（utm_medium=paid）・注文を過去7日の同じ時間と並べる。
入力: meta_hourly_today_1944_raw.json・shop_paid_hourly_1207_1214_1944_raw.json（時刻は UTC 表記）"""
import json, datetime, collections
m = json.load(open('meta_hourly_today_1944_raw.json'))['data']['data'].splitlines()[1:]
M = {}
for line in m:
    d, rest = line.strip().split(',', 1)
    hh, rest = rest.split('",', 1)
    M[int(hh.strip('"')[:2])] = float(rest.split(',')[0] or 0)
d = json.load(open('shop_paid_hourly_1207_1214_1944_raw.json', encoding='utf-8'))['data']
S = collections.defaultdict(dict); O = collections.defaultdict(dict)
for k, D in (('s', S), ('o', O)):
    for r in d[k]['tableData']['rows']:
        t = datetime.datetime.fromisoformat(r['hour'].replace('Z', '+00:00')) + datetime.timedelta(hours=9)
        D[t.date().isoformat()][t.hour] = r
T = '2026-12-14'; P = [x for x in sorted(S) if '2026-12-07' <= x < T]
out = [f"Meta の今日の広告費（19:44 の取得）: 0〜12時台の合計 {sum(v for h, v in M.items() if h <= 12):,.0f}・13時台から後は全部 0（14時台は行なし）"]
out.append('時間 | Meta 広告費 | 広告から来た来訪（過去7日） | 注文（過去7日）')
for h in range(11, 20):
    ps = [int(S[x][h]['sessions']) for x in P]; po = [int(O[x][h]['orders']) for x in P]
    out.append(f"{h:2d}時台 | {M.get(h, 0):,.0f} | {S[T][h]['sessions']}（{min(ps)}〜{max(ps)}） | {O[T][h]['orders']}（{min(po)}〜{max(po)}）")
open('check_1944.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
