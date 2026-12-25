# -*- coding: utf-8 -*-
"""12/25 ユーザー「1人呼ぶ値段が243円と高い ⇒これ推移は？改善の為には？」: 高見えレザードアポケット（10月の前回・v2）を日ごと・動画ごとに"""
import csv, collections, math
R=[r for r in csv.DictReader(open('data/daily/daily_ad_video.csv',encoding='utf-8')) if 'ドアポケット' in r['campaign']]
f=lambda r,k: float(r[k] or 0)
D=collections.defaultdict(lambda:[0,0,0,0]); A=collections.defaultdict(lambda:[0,0,0,0]); P=collections.defaultdict(lambda:[0,0,0,0])
for r in R:
    v=[f(r,'cost'),f(r,'imp'),f(r,'link_clicks'),f(r,'video_3s')]
    ver='v2' if r['date']>='2026-12-14' else '前回'
    for T,k in ((D,(r['date'],)),(A,(ver,r['ad'][-2:].strip())),(P,(ver,)),(D,(r['date'],r['ad'][-2:].strip()))):
        for i in range(4): T[k][i]+=v[i]
def row(v):
    c,i,k,s=v
    if not k: return f"費{c:,.0f} 表示{i:.0f} クリック0"
    return f"費{c:,.0f}｜CPM {c/i*1000:,.0f}｜1,000回で押す {k/i*1000:.1f}人｜3秒 {s/i:.0%}｜見た人が押す {k/s:.1%}｜{k:.0f}人｜1人 {c/k:.0f}円（±2σ {c/(k+2*math.sqrt(k)):.0f}〜{c/max(k-2*math.sqrt(k),.5):.0f}）"
out=['■ 日ごと（合計）']+[f"{k[0][5:]} {row(D[k])}" for k in sorted(D) if len(k)==1]
out+=['■ 日ごと×動画（v2）']+[f"{k[0][5:]} {k[1]} {row(D[k])}" for k in sorted(D) if len(k)==2 and k[0]>='2026-12-14' and D[k][0]>300]
out+=['■ 動画ごと']+[f"{k} {row(A[k])}" for k in sorted(A)]
out+=['■ 前回↔v2']+[f"{k[0]} {row(P[k])}" for k in P]
# 店のほかの広告の CPM（同じ日）
O=collections.defaultdict(lambda:[0,0,0])
for r in csv.DictReader(open('data/daily/daily_ad_video.csv',encoding='utf-8')):
    if r['date']>='2026-12-14' and 'ドアポケット' not in r['campaign']:
        O[r['date']][0]+=f(r,'cost');O[r['date']][1]+=f(r,'imp');O[r['date']][2]+=f(r,'link_clicks')
out+=['■ 店のほかの広告']+[f"{d[5:]} CPM {v[0]/v[1]*1000:,.0f} 1人 {v[0]/v[2]:.0f}円" for d,v in sorted(O.items())]
open('scripts/daily/ic1225/door/door_trend_1225.txt','w',encoding='utf-8').write('\n'.join(out)+'\n'); print('\n'.join(out))
