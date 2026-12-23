# -*- coding: utf-8 -*-
"""12/23 09:4x ユーザー「ここ3日のおすひとのりつやcvrは？」: 押す割合（Meta）と買う割合（Shopify・来訪あたりの注文）を日ごと・商品ごとに。12/23 は 9:40 まで"""
import json, csv, collections, math, re
S=json.load(open('shop_rate3_raw.json'))['data']
for k in S: assert not S[k]['parseErrors'], k
rw=lambda k: S[k]['tableData']['rows']; out=[]
def P(s=''): out.append(s); print(s)
le=lambda k,mu: sum(math.exp(-mu)*mu**i/math.factorial(i) for i in range(k+1))
M=collections.defaultdict(lambda: collections.defaultdict(lambda:[0,0,0,0])); ID={}
for l in json.load(open('meta_camp_1215_1223_raw.json'))['data']['data'].splitlines()[1:]:
    q=next(csv.reader([l.strip()])); v=[0 if x=='null' else float(x) for x in q[3:7]]; ID[q[2]]=q[1]
    for i in range(4): M[q[0]][q[2]][i]+=v[i]
C=collections.defaultdict(lambda: collections.defaultdict(lambda:[0,0,0]))
for r in rw('c'):
    for i,f in enumerate(('sessions','sessions_with_cart_additions','sessions_that_completed_checkout')): C[r['day']][r['utm_campaign']][i]+=int(r[f])
s={r['day']:[int(r[f]) for f in ('sessions','sessions_with_cart_additions','sessions_that_reached_checkout','sessions_that_completed_checkout')] for r in rw('d')}
o={r['day']:int(r['orders']) for r in rw('o')}
P('■ 日ごと: 押す割合（1,000回で押す人）・3秒まで見た・見た人が押す（カタログ除く）｜来訪・カートに入れる割合・カートのあと注文・来た100人の注文・注文')
WD='月火水木金土日'; import datetime
for d in sorted(M):
    t=[sum(M[d][c][i] for c in M[d]) for i in range(4)]; u=[sum(M[d][c][i] for c in M[d] if c!='6966272711008') for i in range(4)]
    P(f"  {d[5:]}（{WD[datetime.date.fromisoformat(d).weekday()]}）: {1000*t[2]/t[1]:.1f}人・{u[3]/u[1]:.1%}・{u[2]/u[3]:.2%}・見せる値段 {t[0]/t[1]*1000:,.0f}・1人 {t[0]/t[2]:.0f}円｜{s[d][0]:,}人・{s[d][1]/s[d][0]:.2%}・{o[d]/s[d][1]:.0%}・{100*o[d]/s[d][0]:.2f}件・{o[d]}件")
W=['2026-12-15','2026-12-16','2026-12-17','2026-12-18']; E=['2026-12-19','2026-12-20']; N=['2026-12-21','2026-12-22']; T=['2026-12-23']
wd12=[d for d in s if '2026-12-01'<=d<='2026-12-18' and d!='2026-12-14' and datetime.date.fromisoformat(d).weekday()<5]
P(); 
for nm,ds in (('12月の平日 12/01〜18',wd12),('先週の平日',W),('土日',E),('12/21〜22',N),('12/23 途中',T)):
    a=[sum(s[d][i] for d in ds) for i in range(4)]; b=sum(o[d] for d in ds); m=''
    if all(d in M for d in ds):
        t=[sum(M[d][c][i] for d in ds for c in M[d]) for i in range(4)]; m=f"押す {1000*t[2]/t[1]:.1f}人・"
    P(f"  {nm}: {m}カート {a[1]/a[0]:.2%}・決済画面 {a[2]/a[0]:.2%}・来た100人の注文 {100*b/a[0]:.2f}件（{a[0]}人・{b}件）")
P(); P('■ 商品（キャンペーン）ごと: 押す人/1,000回 先週平日→土日→12/21〜22→今日｜その広告から来た100人の購入（印つきの来訪）先週平日→土日→12/21〜22｜カート')
def mm(c,ds): return [sum(M[d][c][i] for d in ds if c in M[d]) for i in range(4)]
def cc(c,ds): return [sum(C[d][c][i] for d in ds if c in C[d]) for i in range(3)]
rows=[]
for c in ID:
    n=mm(c,N)
    if n[1]<1000: continue
    w,e,t=mm(c,W),mm(c,E),mm(c,T); r=lambda x: f"{1000*x[2]/x[1]:.1f}" if x[1]>=300 else '—'
    cw,ce,cn,ct=cc(c,W),cc(c,E),cc(c,N),cc(c,T); b=lambda x: f"{100*x[2]/x[0]:.2f}件（{x[2]}/{x[0]}）" if x[0]>=20 else f"—（{x[2]}/{x[0]}）"
    base=[w[i]+e[i] for i in range(4)]; exp=n[1]*base[2]/base[1] if base[1] else 0
    cb=[cw[i]+ce[i] for i in range(3)]; ex2=cn[0]*cb[2]/cb[0] if cb[0] else 0
    rows.append((-n[0],f"  {ID[c]}: {r(w)}→{r(e)}→{r(n)}→{r(t)}（前の6日の割合なら {exp:.0f}クリック → {n[2]:.0f}・z {(n[2]-exp)/math.sqrt(exp) if exp else 0:+.1f}）｜{b(cw)}→{b(ce)}→{b(cn)}・今日 {ct[2]}/{ct[0]}（見込み {ex2:.1f} → {cn[2]}・以下 {le(cn[2],ex2):.0%}）｜カート {cn[1]}/{cn[0]}"))
for _,l in sorted(rows): P(l)
P(); P('今日の時間ごと 来訪・カート・完了: '+' '.join(f"{r['hour_of_day']}時{r['sessions']}・{r['sessions_with_cart_additions']}・{r['sessions_that_completed_checkout']}" for r in rw('h')))
# 顔ぶれをそろえた押す割合（12/21〜22 の表示の割合で、土日・先週平日の広告ごとの割合を当てる）
keys=[c for c in ID if mm(c,N)[1]>=300 and mm(c,E)[1]>=300 and mm(c,W)[1]>=300]; tn=sum(mm(c,N)[1] for c in keys)
f=lambda ds: 1000*sum(mm(c,N)[1]/tn*mm(c,ds)[2]/mm(c,ds)[1] for c in keys)
P(f"同じ広告どうし（{len(keys)}本・表示の割合をそろえた）1,000回で押す人: 先週平日 {f(W):.1f}・土日 {f(E):.1f}・12/21〜22 {f(N):.1f}・今日 {1000*sum(mm(c,N)[1]/tn*mm(c,T)[2]/mm(c,T)[1] for c in keys if mm(c,T)[1]):.1f}")
open('rate3_1223.txt','w',encoding='utf-8').write('\n'.join(out)+'\n')
