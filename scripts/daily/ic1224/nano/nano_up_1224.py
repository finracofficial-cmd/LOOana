# -*- coding: utf-8 -*-
"""12/24 00時台 ユーザー「ナノガラスあげないの？効率良いじゃん」: 日ごとの倍率と、よく売れた翌日・その後3日。原価は 1個 754円で置いた目安"""
import csv,collections,statistics as st
G=collections.defaultdict(float);U=collections.defaultdict(float)
for x in csv.DictReader(open('data/daily/daily_sales.csv',encoding='utf-8')):
    if x['name']=='ナノガラス脱毛パッド': G[x['date']]+=float(x['gross'])-float(x['disc']); U[x['date']]+=round(float(x['gross'])/3980)
A=collections.defaultdict(lambda:collections.defaultdict(lambda:[0,0,0]))
for x in csv.DictReader(open('data/daily/daily_ad_video.csv',encoding='utf-8')):
    if 'ナノガラス脱毛パッド' in x['campaign']:
        a=A[x['date']][x['adset']]; a[0]+=float(x['cost']);a[1]+=float(x['imp']);a[2]+=float(x['link_clicks'])
D=[d for d in sorted(G) if '2026-11-04'<=d<='2026-12-23' and d!='2026-12-14']
C={d:sum(a[0] for a in A[d].values()) for d in D}; P={d:G[d]-U[d]*754 for d in D}
out=[]
for d in D:
    if d>='2026-12-07': out.append(f"{d} {int(U[d])}個 広告費 {C[d]:,.0f} 倍率 {P[d]/C[d]:.2f} 利益 {P[d]-C[d]:+,.0f}｜"+'・'.join(f"{n[-5:]} {a[0]:,.0f}/{a[0]/a[2]:.0f}円" for n,a in A[d].items() if a[2]))
def r(ds): return sum(P[x] for x in ds)/sum(C[x] for x in ds)
hi=[i for i,d in enumerate(D[:-1]) if P[d]/C[d]>=1.9]; lo=[i for i,d in enumerate(D[:-1]) if P[d]/C[d]<1.25]
for nm,s in (('1.9 以上の日',hi),('1.25 未満の日',lo),('全部',range(len(D)-1))):
    s=list(s); nx=[P[D[i+1]]/C[D[i+1]] for i in s]; n3=[r(D[i+1:i+4]) for i in s if i+3<len(D)]
    out.append(f"{nm} {len(s)}日: 翌日 真ん中 {st.median(nx):.2f}（1.5 以上 {sum(v>=1.5 for v in nx)}）｜その後3日 真ん中 {st.median(n3):.2f}（{len(n3)}）")
for a,b in (('2026-12-16','2026-12-22'),('2026-12-17','2026-12-23'),('2026-12-21','2026-12-23'),('2026-12-22','2026-12-23')):
    s=[d for d in D if a<=d<=b]; out.append(f"{a[5:]}〜{b[5:]} 倍率 {r(s):.2f}・利益/日 {sum(P[x]-C[x] for x in s)/len(s):+,.0f}・広告費/日 {sum(C[x] for x in s)/len(s):,.0f}")
# 上げた場合の差（日予算 20,000 → 24,000）
for m in (1.10,1.35,1.5): out.append(f"+4,000円の効き目: 倍率 {m} なら {4000*(m-1):+,.0f}円/日")
open('scripts/daily/ic1224/nano/nano_up_1224.txt','w',encoding='utf-8').write('\n'.join(out)+'\n'); print('\n'.join(out))
