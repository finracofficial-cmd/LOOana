# -*- coding: utf-8 -*-
"""12/23 08:10 ユーザー「今のパフォは来る人少ないからブレがすごいかまだ。あと今日やるべきことを整理して」
今日 0〜9時台を 12/01〜12/22（12/14 を除く）の同じ時刻と並べる。平日だけとも並べる"""
import json, math, collections, statistics as st, re, csv, datetime
R='/home/user/LOOana/'; S=json.load(open('shop_h09_raw.json'))['data']; T='2026-12-23'; H=9
for k in S: assert not S[k]['parseErrors'], k
out=[]; P=lambda s='': out.append(s); rw=lambda k: S[k]['tableData']['rows']
n,cart,ck,b,o,net=[collections.Counter() for _ in range(6)]; hs={}; ho={}
for r in rw('sh'):
    h=int(r['hour_of_day']); d=r['day']
    if d==T: hs[h]=(int(r['sessions']),int(r['sessions_with_cart_additions']))
    if h<=H: n[d]+=int(r['sessions']); cart[d]+=int(r['sessions_with_cart_additions']); ck[d]+=int(r['sessions_that_reached_checkout']); b[d]+=int(r['sessions_that_completed_checkout'])
for r in rw('oh'):
    h=int(r['hour_of_day']); d=r['day']
    if d==T: ho[h]=int(r['orders'])
    if h<=H: o[d]+=int(r['orders']); net[d]+=float(r['gross_sales'])+float(r['discounts'])
m=collections.defaultdict(lambda:[0,0,0])
for l in json.load(open('meta_hourly_1201_1223_raw.json'))['data']['data'].splitlines()[1:]:
    d,h,rest=l.strip().split(',',2); hh=int(h.strip('"')[:2]); v=[0 if x=='null' else float(x) for x in rest.split(',')]
    if hh<=H:
        for i in range(3): m[d][i]+=v[i]
le=lambda k,mu: sum(math.exp(-mu)*mu**i/math.factorial(i) for i in range(k+1))
days=[d for d in sorted(n) if d<T and d!='2026-12-14']; wd=[d for d in days if datetime.date.fromisoformat(d).weekday()<5]
for nm,ds in (('21日',days),('平日だけ',wd)):
    base=sum(o[d] for d in ds)/sum(n[d] for d in ds); cb=sum(cart[d] for d in ds)/sum(n[d] for d in ds); mu=n[T]*base
    lo=next(k for k in range(200) if le(k,mu)>=.025); hi=next(k for k in range(200) if le(k,mu)>=.975)
    P(f"[{nm} {len(ds)}日と比べる] 今日 0〜9時台: 来訪 {n[T]}・注文 {o[T]}（ふだんの割合 {base:.2%} なら {mu:.1f}・95%の幅 {lo}〜{hi}・この数以下 {le(o[T],mu):.0%}・この数以上 {1-le(o[T]-1,mu) if o[T] else 1:.0%}｜来訪×3% {n[T]*.03:.1f}）・カート {cart[T]}（{n[T]*cb:.1f}・この数以下 {le(cart[T],n[T]*cb):.0%}）・決済画面 {ck[T]}・完了 {b[T]}")
    for lab,f in (('来訪',lambda d:n[d]),('注文',lambda d:o[d]),('来た100人の注文',lambda d:100*o[d]/n[d]),('カートに入れる割合%',lambda d:100*cart[d]/n[d]),('広告費',lambda d:m[d][0]),('売上÷広告費',lambda d:net[d]/m[d][0]),('見せる値段',lambda d:1000*m[d][0]/m[d][1]),('押す割合%',lambda d:100*m[d][2]/m[d][1]),('1人呼ぶ値段',lambda d:m[d][0]/m[d][2])):
        vs=[f(d) for d in ds]; v=f(T); P(f"  {lab}: 今日 {v:,.2f}｜真ん中 {st.median(vs):,.2f}（{min(vs):,.2f}〜{max(vs):,.2f}）・今日より低い日 {sum(x<v for x in vs)}/{len(vs)}｜昨日 {f('2026-12-22'):,.2f}")
# 朝の注文がその日の残りを教えるか・ぶれの大きさ
v=[o[d] for d in days]; P(f"0〜9時台の注文 21日: {v} 平均 {st.mean(v):.1f}・標準偏差 {st.pstdev(v):.1f} ↔ 数の少なさだけなら {math.sqrt(st.mean(v)):.1f}")
band={r['date']:int(r['orders']) for r in csv.DictReader(open(R+'data/daily/daily_order_bands.csv'))}
r1=[o[d]/n[d] for d in days if d in band]; r2=[band[d]-o[d] for d in days if d in band]
def corr(a,b_):
    ma,mb=st.mean(a),st.mean(b_); return sum((x-ma)*(y-mb) for x,y in zip(a,b_))/math.sqrt(sum((x-ma)**2 for x in a)*sum((y-mb)**2 for y in b_))
P(f"0〜9時台は1日の注文の {sum(o[d] for d in days if d in band)/sum(band[d] for d in days if d in band):.0%}・朝の買う割合 ↔ 残りの注文の相関 {corr(r1,r2):+.2f}")
P('時間ごと（来訪・カート・注文）: '+' '.join(f"{h}時{hs.get(h,(0,0))[0]}・{hs.get(h,(0,0))[1]}・{ho.get(h,0)}" for h in range(0,11)))
src=open(R+'scripts/product_tabs.py',encoding='utf-8').read(); g={}; exec(src[src.index('COST = {'):src.index('PRICE = {')],g); COST=g['COST']
nmf=lambda t: re.sub(r'【[^】]*】','',t).replace('LOOTY','').replace('️','').strip()
A={}
for r in rw('pv'):
    t=r['product_title']
    if not t or 'VIP' in t or t=='優先配送': continue
    c=COST.get(nmf(t))
    if not isinstance(c,(int,float)): c={'ナノガラス脱毛パッド':757,'クリア仕上げガラスクロス':757}.get(nmf(t)); assert c,(nmf(t),r['product_variant_title'])
    a=A.setdefault(nmf(t),[0,0,0.0,0.0]); u=int(r['net_items_sold']); a[0]+=int(r['orders']); a[1]+=u; a[2]+=float(r['gross_sales'])+float(r['discounts']); a[3]+=c*u
sp=collections.Counter(); ck2=collections.Counter(); ads=[]
for l in json.load(open('meta_ad_1223_raw.json'))['data']['data'].splitlines()[1:]:
    q=next(csv.reader([l.strip()])); k=re.sub(r'\s*v\d+$','',q[1],flags=re.I); f=lambda x:0 if x=='null' else float(x)
    sp[k]+=f(q[5]); ck2[k]+=f(q[7]); ads.append((q[2],q[3],f(q[5]),f(q[6]),f(q[7]),f(q[8])))
P(); P('商品ごと（今日 10:2x まで・途中）: 注文｜個数｜売上｜広告費｜クリック｜利益')
Z=[]
for k in set(A)|set(sp):
    a=A.get(k,[0,0,0,0]); gp=a[2]-a[3]; Z.append((gp-sp.get(k,0),k,a,gp))
for pr,k,a,gp in sorted(Z,key=lambda x:-x[0]): P(f"  {k}｜{a[0]}｜{a[1]}｜{a[2]:,.0f}｜{sp.get(k,0):,.0f}｜{ck2[k]:.0f}｜{pr:+,.0f}")
TG=sum(z[3] for z in Z); TS=sum(sp.values()); P(f"  合計 注文 {sum(ho.values())}・粗利 {TG:,.0f}・広告費 {TS:,.0f}・倍率 {TG/TS:.2f}・利益 {TG-TS:+,.0f}")
P('印つきの注文: '+str([(r['order_utm_campaign'],r['order_utm_content'],r['orders']) for r in rw('ut')]))
P('OS: '+str([(r['session_device_os'],r['sessions'],r['sessions_with_cart_additions'],r['sessions_that_completed_checkout']) for r in rw('os')]))
P('新しい広告: '+' / '.join(f"{a[0]} {a[1]} {a[2]:.0f}円・表示{a[3]:.0f}・{a[4]:.0f}クリック" for a in ads if a[0] in ('電動スピンスクラバー','快適マジックインソール v4-2','高見えレザードアポケットv2','伸縮ガラスクリーナー')))
open('today_h09_1223.txt','w',encoding='utf-8').write('\n'.join(out)+'\n'); print('\n'.join(out))
