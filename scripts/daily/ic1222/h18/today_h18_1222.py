# -*- coding: utf-8 -*-
"""12/22 18:25 ユーザー「今時点でみてみて。」（下は元の h15 の説明）
ユーザー「追加した3本は新規の広告セットじゃなくて良かった？／やるべきことを整理／今日のパフォーマンス最悪／ガラスクリーナーは結構やばい？1番売れてない？」
今日 0〜17時台を 12/01〜12/21 の同じ時刻と並べる＋商品ごと（今日・2日・7日・30日）"""
import json, math, collections, statistics as st, re, csv
R='/home/user/LOOana/'; S=json.load(open('shop_h18_raw.json'))['data']; T='2026-12-22'
out=[]; P=lambda s='': out.append(s)
rw=lambda k: S[k]['tableData']['rows']
H=17
n=collections.Counter(); cart=collections.Counter(); ck=collections.Counter(); b=collections.Counter(); o=collections.Counter(); net=collections.Counter(); hourS=collections.defaultdict(dict); hourO=collections.defaultdict(dict)
for r in rw('sh'):
    h=int(r['hour_of_day']); d=r['day']; hourS[d][h]=(int(r['sessions']),int(r['sessions_with_cart_additions']))
    if h<=H: n[d]+=int(r['sessions']); cart[d]+=int(r['sessions_with_cart_additions']); ck[d]+=int(r['sessions_that_reached_checkout']); b[d]+=int(r['sessions_that_completed_checkout'])
for r in rw('oh'):
    h=int(r['hour_of_day']); d=r['day']; hourO[d][h]=int(r['orders'])
    if h<=H: o[d]+=int(r['orders']); net[d]+=float(r['gross_sales'])+float(r['discounts'])
m=collections.defaultdict(lambda:[0,0,0])
def addm(f,only=None):
    for l in json.load(open(f))['data']['data'].splitlines()[1:]:
        d,h,rest=l.strip().split(',',2); hh=int(h.strip('"')[:2]); v=[0 if x=='null' else float(x) for x in rest.split(',')]
        if only and d!=only: continue
        if not only and d==T: continue
        if hh<=H:
            for i in range(3): m[d][i]+=v[i]
addm('../h14/meta_hourly_1201_1222_raw.json'); addm('meta_hourly_today_1827_raw.json',T)
le=lambda k,mu: sum(math.exp(-mu)*mu**i/math.factorial(i) for i in range(k+1))
days=[d for d in sorted(n) if d<T and d!='2026-12-14']
base=sum(o[d] for d in days)/sum(n[d] for d in days); cb=sum(cart[d] for d in days)/sum(n[d] for d in days)
P(f"今日 0〜17時台: 来訪 {n[T]}・注文 {o[T]}（見込み {n[T]*base:.1f}・この数以下 {le(o[T],n[T]*base):.1%}｜来訪×3% {n[T]*.03:.1f}）・カート {cart[T]}（見込み {n[T]*cb:.1f}・{le(cart[T],n[T]*cb):.1%}）・決済画面 {ck[T]}→買った {b[T]}")
for nm,f in (('来訪',lambda d:n[d]),('注文',lambda d:o[d]),('来た100人の注文',lambda d:100*o[d]/n[d]),('カートに入れる割合%',lambda d:100*cart[d]/n[d]),('広告費',lambda d:m[d][0]),('売上÷広告費',lambda d:net[d]/m[d][0]),('1人呼ぶ値段',lambda d:m[d][0]/m[d][2]),('見せる値段',lambda d:m[d][0]/m[d][1]*1000),('押す割合%',lambda d:100*m[d][2]/m[d][1])):
    vs=[f(d) for d in days]; v=f(T); P(f"  {nm}: 今日 {v:,.2f}｜20日の真ん中 {st.median(vs):,.2f}（{min(vs):,.2f}〜{max(vs):,.2f}）・今日より低い日 {sum(x<v for x in vs)}/{len(vs)}")
P('  時間ごと（来訪・カート・注文）: '+' '.join(f"{h}時{hourS[T].get(h,(0,0))[0]}・{hourS[T].get(h,(0,0))[1]}・{hourO[T].get(h,0)}" for h in range(0,19)))
src=open(R+'scripts/product_tabs.py',encoding='utf-8').read(); g={}; exec(src[src.index('COST = {'):src.index('PRICE = {')],g); COST=g['COST']
nmf=lambda t: re.sub(r'【[^】]*】','',t).replace('LOOTY','').replace('️','').strip()
A=collections.OrderedDict()
for r in rw('pv'):
    t=r['product_title']
    if not t or 'VIP' in t or t=='優先配送': continue
    c=COST.get(nmf(t)); 
    if not isinstance(c,(int,float)): c={'ナノガラス脱毛パッド':757,'クリア仕上げガラスクロス':757}.get(nmf(t)); assert c,(nmf(t),r['product_variant_title'])
    a=A.setdefault(nmf(t),[0,0,0.0,0.0]); a[0]+=int(r['orders']); u=int(r['net_items_sold']); a[1]+=u; a[2]+=float(r['gross_sales'])+float(r['discounts']); a[3]+=c*u
sp=collections.Counter(); ck2=collections.Counter()
for l in json.load(open('meta_ad_1222_1827_raw.json'))['data']['data'].splitlines()[1:]:
    q=next(csv.reader([l.strip()])); k=re.sub(r'\s*v\d+$','',q[1],flags=re.I); sp[k]+=float(q[5]); ck2[k]+=0 if q[7]=='null' else float(q[7])
P(); P('商品ごと（今日 18:27まで・途中）: 注文｜個数｜売上｜広告費｜1人呼ぶ値段｜粗利÷広告費｜利益')
Z=[]
for k in set(A)|set(sp):
    a=A.get(k,[0,0,0,0]); gp=a[2]-a[3]; s=sp.get(k,0); Z.append((gp-s,k,a,s,gp))
for pr,k,a,s,gp in sorted(Z,key=lambda x:-x[0]):
    P(f"  {k}｜{a[0]}｜{a[1]}｜{a[2]:,.0f}｜{s:,.0f}｜{(s/ck2[k] if ck2[k] else 0):.0f}円｜{(gp/s if s else 0):.2f}｜{pr:+,.0f}")
TG=sum(z[4] for z in Z); TS=sum(z[3] for z in Z); P(f"  合計 注文 {sum(int(r['orders']) for r in rw('oh') if r['day']==T)}・粗利 {TG:,.0f}・広告費 {TS:,.0f}・倍率 {TG/TS:.2f}・利益 {TG-TS:+,.0f}")
ct=[(r['orders'],float(r['gross_sales'])+float(r['discounts'])) for r in rw('ut') if r['order_utm_campaign']=='6966272711008']; P(f"  カタログ全部（テスト）印つき {ct}")
# 売れた個数の順位（7日 12/15〜21・30日 11/22〜12/21）
units=collections.defaultdict(lambda: collections.Counter())
rd=csv.DictReader(open(R+'data/daily/daily_sales.csv')); cols=rd.fieldnames
P(); P(str(cols))
rows=list(rd)
open('today_h18_1222.txt','w',encoding='utf-8').write('\n'.join(out)+'\n'); print('\n'.join(out)); print(rows[-1])
