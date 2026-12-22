# -*- coding: utf-8 -*-
# 12/22 ユーザー「年末のオークションで cpm 高騰・他で買ってお金がないのでは」: 週ごとに 1注文の売上・個数・来た100人の注文・見せる値段（売上は値引後・12/14 は障害の日で除く）
import json, collections, csv, math
S=json.load(open('shop_h15_raw.json'))['data']; out=[]; P=out.append
n=collections.Counter(); o=collections.Counter(); y=collections.Counter(); q=collections.Counter()
for r in S['sh']['tableData']['rows']: n[r['day']]+=int(r['sessions'])
for r in S['oh']['tableData']['rows']: o[r['day']]+=int(r['orders']); y[r['day']]+=float(r['gross_sales'])+float(r['discounts'])
C=collections.defaultdict(lambda:[0,0,0])
for r in csv.DictReader(open('/home/user/LOOana/data/daily/daily_ad_video.csv')):
    for i,k in enumerate(('cost','imp','link_clicks')): C[r['date']][i]+=float(r[k] or 0)
for a,b in (('2026-12-01','2026-12-07'),('2026-12-08','2026-12-13'),('2026-12-15','2026-12-21'),('2026-12-22','2026-12-22')):
    D=[d for d in n if a<=d<=b]; N=sum(n[d] for d in D); O=sum(o[d] for d in D); Y=sum(y[d] for d in D); c=[sum(C[d][i] for d in D) for i in range(3)]
    P(f"{a[5:]}〜{b[5:]}: 来た100人の注文 {100*O/N:.2f}（{O}/{N}・±{100*math.sqrt(O)/N:.2f}）・1注文の売上 {Y/O:,.0f}円"+(f"・見せる値段 {1000*c[0]/c[1]:,.0f}円・1人呼ぶ値段 {c[0]/c[2]:.0f}円" if c[1] else ''))
open('money_1222.txt','w',encoding='utf-8').write('\n'.join(out)+'\n'); print('\n'.join(out))
