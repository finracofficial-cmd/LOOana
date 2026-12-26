# -*- coding: utf-8 -*-
"""12/26 17:02 ユーザー「昨日の良さと今の悪さのギャップがすごいのよ。なんでなん」「クリスマス前後、年末ってこんなecくずれるの？」
12/25（終日の記録）と 12/26（17:01 の取得・途中）を 0〜16時台どうしで比べ、日ごとの差がどれくらい珍しいかを 11/02〜12/24 で見る"""
import csv,collections,math
Y=[(45,3,3),(27,2,2),(20,2,0),(18,1,1),(25,3,3),(27,0,0),(53,5,3),(58,4,3),(62,3,2),(82,8,7),(76,4,2),(71,2,2),(92,6,1),(52,5,1),(48,2,1),(48,5,2),(44,2,1)]
T=[(38,2,1),(39,0,0),(26,1,0),(19,2,1),(17,2,2),(39,2,0),(70,6,5),(82,1,0),(105,6,3),(127,5,3),(101,6,2),(114,2,2),(85,2,2),(93,2,2),(89,2,2),(87,3,0),(73,2,1)]
out=[]; p=out.append
D=collections.defaultdict(lambda:[0,0,0])
for r in csv.DictReader(open('data/daily/daily_sessions_hour.csv')):
    if int(r['hour'])<=16:
        for i,k in enumerate(('visits','cart','buy')): D[r['date']][i]+=int(r[k])
D.pop('2026-12-14',None)
y=[sum(a[i] for a in Y) for i in range(3)]; t=[sum(a[i] for a in T) for i in range(3)]
def f(v): return f"来訪 {v[0]}・カート {v[1]}（{v[1]/v[0]:.1%}）・買った {v[2]}（{v[2]/v[0]:.2%}）"
p('12/25 0〜16時台 '+f(y)); p('12/26 0〜16時台 '+f(t))
days=sorted(D); a=[sum(D[d][i] for d in days if d>='2026-11-24') for i in range(3)]
r0=a[2]/a[0]; c0=a[1]/a[0]; p(f"ふだん（11/24〜12/24・12/14 除く {sum(d>='2026-11-24' for d in days)}日）カート {c0:.1%}・買った {r0:.2%}")
le=lambda k,m: sum(math.exp(-m)*m**i/math.factorial(i) for i in range(k+1))
for n,v in (('12/25',y),('12/26',t)):
    m=v[0]*r0; p(f"{n}: ふだんの割合なら {m:.1f}件 → {v[2]}件（この数以上 {1-le(v[2]-1,m):.0%}・以下 {le(v[2],m):.1%}）")
rate=[(D[d][2]/D[d][0],d) for d in days]
p(f"買う割合の並び（{len(rate)}日）: 12/25 より高い日 {sum(x>y[2]/y[0] for x,_ in rate)}日・12/26 より低い日 {sum(x<t[2]/t[0] for x,_ in rate)}日")
import datetime
R=[]
for d in days:
    q=(datetime.date.fromisoformat(d)-datetime.timedelta(1)).isoformat()
    if q in D: R.append((D[d][2]/D[d][0]/(D[q][2]/D[q][0]),d))
R.sort(); g=(t[2]/t[0])/(y[2]/y[0])
p(f"前の日からの変わり方: 今日 ×{g:.2f}。過去 {len(R)}組で これより大きく落ちた日 {sum(x<=g for x,_ in R)}・いちばん落ちた5つ "+'・'.join(f"{d[5:]} ×{x:.2f}" for x,d in R[:5]))
p(f"買った数の差 {y[2]}→{t[2]}。昨日の割合が今日の来訪で続いていたら {t[0]*y[2]/y[0]:.0f}件。差 {t[0]*y[2]/y[0]-t[2]:.0f}件のうち、昨日がふだんより上だった分 {t[0]*(y[2]/y[0]-r0):.0f}・今日がふだんより下の分 {t[0]*r0-t[2]:.0f}")
p(f"1人呼ぶ値段 126→95円（0〜15時台）。166日の計算（12/12・傾き0.44）だと、この安さの分の買う割合は ×{(95/126)**.44:.2f}")
p(f"外の資料（Criteo 日本 2025年・10月=100・注文数）: 12/24〜25 約130 → 12/26〜28 約83〜88 ＝ ×{83/130:.2f}〜{88/130:.2f}")
open('scripts/daily/ic1226/gap/gap_1702.txt','w').write('\n'.join(out)+'\n'); print('\n'.join(out))
