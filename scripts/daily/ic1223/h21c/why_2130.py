# -*- coding: utf-8 -*-
"""12/23 21時台 ユーザー「なんでよくなったんだ？やっぱクリスマスだったから？」: 午前が悪かった日は昼からどうなったか・この4日の時間帯ごとの CVR（保存済みの来訪の時間別だけ）"""
import csv,collections,statistics as st,json,math
D=collections.defaultdict(dict)
for r in csv.DictReader(open('/home/user/LOOana/data/daily/daily_sessions_hour.csv')): D[r['date']][int(r['hour'])]=[int(r[k]) for k in ('visits','cart','checkout','buy')]
for r in json.load(open('shop_2124_raw.json'))['data']['h']['tableData']['rows']: D['2026-12-23'][int(r['hour_of_day'])]=[int(r[k]) for k in ('sessions','sessions_with_cart_additions','sessions_that_reached_checkout','sessions_that_completed_checkout')]
out=[]; P=out.append
s=lambda d,a,b:[sum(D[d].get(h,[0]*4)[i] for h in range(a,b)) for i in range(4)]
days=[d for d in sorted(D) if d not in ('2026-12-14','2026-12-23')]
X=[]
for d in days:
    a,b=s(d,0,12),s(d,12,21)
    if a[0]>200 and b[0]>200: X.append((a[3]/a[0],b[3]/b[0],d))
X.sort(); n=len(X)//4; m=st.mean
P(f'① {len(X)}日（11/02〜12/22）を午前の CVR で並べた: 午前が悪かった {n}日 午前 {m(x[0] for x in X[:n]):.2%} → 昼〜夜（12〜20時台）{m(x[1] for x in X[:n]):.2%}／良かった {n}日 {m(x[0] for x in X[-n:]):.2%} → {m(x[1] for x in X[-n:]):.2%}／全部の日の昼〜夜 {m(x[1] for x in X):.2%}')
ax,bx=[x[0] for x in X],[x[1] for x in X]; r=sum((a-m(ax))*(b-m(bx)) for a,b in zip(ax,bx))/math.sqrt(sum((a-m(ax))**2 for a in ax)*sum((b-m(bx))**2 for b in bx)); P(f'   相関 {r:+.2f}')
P('② 日｜0〜11時台｜12〜15時台｜16〜19時台｜20時から（CVR・人数）')
for d in ('2026-12-19','2026-12-20','2026-12-21','2026-12-22','2026-12-23'):
    P(f"  {d[5:]}｜"+'｜'.join(f'{v[3]/v[0]:.2%}（{v[3]}/{v[0]}）' for v in (s(d,0,12),s(d,12,16),s(d,16,20),s(d,20,24))))
open('why_2130.txt','w',encoding='utf-8').write('\n'.join(out)+'\n'); print('\n'.join(out))
