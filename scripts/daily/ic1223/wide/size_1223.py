# -*- coding: utf-8 -*-
# 広告セットを小さくすると効率は落ちるか: 同じ広告セットどうし（週ごと・その週の全体の 購入/1万円 で割った比）・10/05〜12/20
import csv,collections,datetime as dt,math
R='/home/user/LOOana/'; out=[]
def P(s=''): out.append(s); print(s)
W=[(dt.date(2026,10,5)+dt.timedelta(7*i)).isoformat() for i in range(11)]
wk=lambda d: (dt.date.fromisoformat(d)-dt.timedelta(dt.date.fromisoformat(d).weekday())).isoformat()
SP=collections.defaultdict(collections.Counter); PU=collections.defaultdict(collections.Counter); DN=collections.defaultdict(lambda:collections.defaultdict(set))
for r in csv.DictReader(open(R+'data/daily/daily_ad_video.csv')):
    w=wk(r['date'])
    if w in W and 'カタログ' not in r['campaign'] and r['date']!='2026-12-14':
        k=(r['campaign'],r['adset']); SP[w][k]+=float(r['cost']); PU[w][k]+=int(float(r['purchases'] or 0)); DN[w][k].add(r['date'])
RT={w:sum(PU[w].values())/sum(SP[w].values()) for w in W}
def pday(w,k): return SP[w][k]/len(DN[w][k])
P('■ ④ 同じ広告セットで、1日1万円未満の週と1万円以上の週の両方があるもの（それぞれ2週以上・5日以上動いた週だけ）')
tot=[[0,0.],[0,0.]]; n=0; up=0
ks={k for w in W for k in SP[w]}
for k in sorted(ks):
    ww=[w for w in W if len(DN[w][k])>=5]
    lo=[w for w in ww if pday(w,k)<10000]; hi=[w for w in ww if pday(w,k)>=10000]
    if len(lo)<2 or len(hi)<2: continue
    f=lambda x:(sum(PU[w][k] for w in x),sum(SP[w][k]*RT[w] for w in x))
    a,b=f(lo),f(hi); n+=1; up+=a[0]/a[1]>=b[0]/b[1]
    P(f"  {k[0]}／{k[1]}: 1万円未満 {len(lo)}週 ×{a[0]/a[1]:.2f}（{a[0]}件）｜1万円以上 {len(hi)}週 ×{b[0]/b[1]:.2f}（{b[0]}件）")
    # 同じ広告セットの「大きい週」の実力で、小さい週の見込みを出す
    tot[0][0]+=a[0]; tot[0][1]+=a[1]*b[0]/b[1]
P(f"  合計: 小さい週の購入 {tot[0][0]}件 ↔ 大きい週の実力なら {tot[0][1]:.0f}件（×{tot[0][0]/tot[0][1]:.2f}・±{2/math.sqrt(tot[0][0]):.0%}）｜小さい週のほうが良かった {up}/{n}本")
P(); P('■ ⑤ 1万円未満の週だけ: 出して2週以内／それより後')
for t,f in (('2週以内',lambda a:a<14),('それより後',lambda a:a>=14)):
    F={}
    for w in W:
        for k in SP[w]: pass
    a=[0,0.]
    first={}
    for r in csv.DictReader(open(R+'data/daily/daily_ad_video.csv')): 
        k=(r['campaign'],r['adset']); first[k]=min(first.get(k,'9'),r['date'])
    for w in W:
        for k in SP[w]:
            if SP[w][k]<5000 or pday(w,k)>=10000: continue
            if f((dt.date.fromisoformat(w)-dt.date.fromisoformat(first[k])).days): a[0]+=PU[w][k]; a[1]+=SP[w][k]*RT[w]
    P(f"  {t}: ×{a[0]/a[1]:.2f}（{a[0]}件・±{2/math.sqrt(a[0]):.0%}）")
P(); P('■ ⑥ 1割動いたら1日いくらか（7日 12/16〜22 の土台: 利益 51,643・広告費 157,025・粗利 208,668／日。ほかは同じと置いた計算）')
pr,ad=51643,157025; gp=pr+ad
P(f"  買う割合・カート・1注文の粗利が1割上がる: +{gp*.1:,.0f}円/日｜1人呼ぶ値段が1割下がる: +{gp*(1/.9-1):,.0f}円/日｜広告費だけ1割増やす（倍率そのまま）: +{pr*.1:,.0f}円/日")
P(f"  1人呼ぶ値段 106 → 95円: +{gp*(106/95-1):,.0f}円/日")
P(f"  広告費のかからない注文が1日1件増える: +{gp*7/364:,.0f}円前後（1注文の粗利・7日 364注文）")
open('size_1223.txt','w',encoding='utf-8').write('\n'.join(out)+'\n')
