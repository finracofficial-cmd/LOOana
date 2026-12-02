# -*- coding: utf-8 -*-
"""12/02 ユーザー「ガラスクリーナーはそれぞれの広告セットに新CRいれる？」
入力: ad_daily_0907_1201_raw.json（Meta・日×広告）・direct_glass_1530_raw.json（直読: 広告セット・広告・動画）"""
import json, math, os, datetime
D = os.path.dirname(os.path.abspath(__file__)) + '/'
rows = json.load(open(D + 'ad_daily_0907_1201_raw.json', encoding='utf-8'))['data']['data'].split('\n')[1:]
data = {}
for r in rows:
    c = r.strip().replace('"', '').split(',')
    data.setdefault(c[1], {})[c[0]] = (float(c[2]), int(c[3]), int(c[4] or 0), int(c[5]) if c[5] not in ('', 'null') else 0)
NAME = {'52565416390412': '主 の広告A（動画 7680122223658831125.mp4・9/7〜）', '52585513475212': '主 の広告B（11/14〜）', '52574893796212': 'sabu の広告A（動画 7686441602679672085.mp4・10/9〜）'}
span = lambda d0, n: [(datetime.date.fromisoformat(d0) + datetime.timedelta(i)).isoformat() for i in range(n)]
agg = lambda r, ds: [sum(r.get(d, (0, 0, 0, 0))[i] for d in ds) for i in range(4)]
LAST = span('2026-11-18', 14)
L = []; P = L.append
P('■ 広告ごと: いちばん良かった14日（クリック 500以上・直近の窓より前）↔ 直近14日（11/18〜12/01）。幅は ±2σ')
for aid, nm in NAME.items():
    r = data[aid]; days = sorted(r)
    b = agg(r, LAST)
    s = f'  {nm}\n    直近14日: 広告費 {b[0]:,.0f}（1日 {b[0]/14:,.0f}）・クリック率 {b[2]/b[1]*100:.2f}%・クリック1回 {b[0]/b[2]:.0f}円・CPM {b[0]/b[1]*1000:,.0f}・Meta の購入 {b[3]}（1万円あたり {b[3]/b[0]*1e4:.2f}）'
    best = None
    for d0 in days:
        w = span(d0, 14)
        if w[-1] >= LAST[0] or not all(d in r for d in w): continue
        x = agg(r, w)
        if x[2] >= 500 and (best is None or x[2] / x[1] > best[1][2] / best[1][1]): best = (w, x)
    if best:
        x = best[1]; ratio = (b[2] / b[1]) / (x[2] / x[1]); se = math.sqrt(1 / x[2] + 1 / b[2])
        s += f'\n    いちばん良かった14日（{best[0][0][5:]}〜{best[0][-1][5:]}）: クリック率 {x[2]/x[1]*100:.2f}%・クリック1回 {x[0]/x[2]:.0f}円・購入 1万円あたり {x[3]/x[0]*1e4:.2f}｜直近 ÷ いちばん良かった時 ＝ {ratio:.2f}（幅 {ratio*math.exp(-2*se):.2f}〜{ratio*math.exp(2*se):.2f}）' + ('｜★ 基準3に当たる' if ratio * math.exp(2 * se) < 0.75 else '｜基準3には当たらない')
    else:
        s += '\n    比べられる14日が無い'
    P(s)
tot = [sum(agg(data[a], LAST)[i] for a in NAME) for i in range(4)]
P(f'■ 直近14日の取り分（広告費）: ' + '・'.join(f'{NAME[a][:9]} {agg(data[a], LAST)[0]/tot[0]*100:.0f}%' for a in NAME))
for lab, ds in (('10/9〜11/16', [d for d in span('2026-10-09', 39)]), ('11/18〜12/01', LAST)):
    a, s2 = agg(data['52565416390412'], ds), agg(data['52574893796212'], ds)
    P(f'  {lab}: 主A クリック率 {a[2]/a[1]*100:.2f}%・クリック1回 {a[0]/a[2]:.0f}円・購入/1万円 {a[3]/a[0]*1e4:.2f}｜sabuA {s2[2]/s2[1]*100:.2f}%・{s2[0]/s2[2]:.0f}円・{s2[3]/s2[0]*1e4:.2f}')
open(D + 'glass_cr_1202.txt', 'w', encoding='utf-8').write('\n'.join(L) + '\n'); print('\n'.join(L))
