# -*- coding: utf-8 -*-
"""12/24 10:2x ユーザー「今時点のパフォーマンスどうなの？」: 0〜9時台を12月の平日（12/14 除く）の同じ時間と比べ、商品ごとの利益も出す。途中の数字"""
import json,re,csv,math,datetime,pickle,collections
R='/home/user/LOOana/'; T='2026-12-24'; out=[]; P=out.append
s=json.load(open('shop_h10_raw.json'))['data']; rows=lambda k:s[k]['tableData']['rows']
W=pickle.load(open('/tmp/rep1223w.pkl','rb')); COST=dict(W['COST'])
nm=lambda x: re.sub(r'【[^】]*】','',x).replace('LOOTY','').strip()
G=collections.defaultdict(lambda:[0,0,0.,0.])
for r in rows('p'):
    if not r['product_title']: continue
    z=nm(r['product_title'])
    if 'VIP' in z: continue
    v=r['product_variant_title'] or ''; c=0 if z=='優先配送' else COST.get(z)
    if z=='ナノガラス脱毛パッド': c=740 if ('ブラック' in v or 'ピンク' in v) else 757
    assert c is not None,z
    u=int(r['net_items_sold']); g=float(r['gross_sales'])+float(r['discounts'])
    for i,x in enumerate((int(r['orders']),u,g,u*c)): G[z][i]+=x
o={int(r['hour_of_day']):(int(r['orders']),float(r['gross_sales'])+float(r['discounts'])) for r in rows('o')}
O={(r['day'],int(r['hour_of_day'])):(int(r['orders']),float(r['gross_sales'])+float(r['discounts'])) for r in rows('oy') if r['day']}
for h,v in o.items(): O[(T,h)]=v
sale=sum(v[1] for v in o.values()); gp=sum(v[2]-v[3] for v in G.values()); assert round(sale)==round(sum(v[2] for v in G.values()))
M={}
for l in json.load(open('meta_hour_1201_1224_raw.json'))['data']['data'].split('\n')[1:]:
    m=re.match(r'\s*(\d{4}-\d\d-\d\d),"(\d\d):[^"]*",(\S+)',l); assert m,l
    M[(m[1],int(m[2]))]=[0 if x=='null' else float(x) for x in m[3].split(',')]
A=collections.defaultdict(float); AD=[]
for l in json.load(open('meta_ad_1224_raw.json'))['data']['data'].split('\n')[1:]:
    c=next(csv.reader([l.strip()])); n=re.sub(r'\s*[vV]\d+$','',c[1]).strip(); v=[0 if x=='null' else float(x) for x in c[5:]]
    A[n]+=v[0]; AD.append((c[2],c[3],c[4],v))
ca=sum(A.values()); ch=sum(v[0] for (d,h),v in M.items() if d==T); c=max(ca,ch); N=sum(v[0] for v in o.values())
P(f'① 0時〜10:2x（途中）: 注文 {N}・個数 {sum(v[1] for z,v in G.items() if z!="優先配送")}・売上 {sale:,.0f}・粗利 {gp:,.0f}・広告費 {c:,.0f}（広告別 {ca:,.0f}／時間別 {ch:,.0f}）・倍率 {gp/c:.2f}・利益 {gp-c:+,.0f}・1件売る広告費 {c/N:,.0f}・1注文の粗利 {gp/N:,.0f}')
K=('sessions','sessions_with_cart_additions','sessions_that_reached_checkout','sessions_that_completed_checkout')
SS={(r['date'],int(r['hour'])):[int(r[k]) for k in ('visits','cart','checkout','buy')] for r in csv.DictReader(open(R+'data/daily/daily_sessions_hour.csv'))}
for r in rows('h'): SS[(T,int(r['hour_of_day']))]=[int(r[k]) for k in K]
WD=[f'2026-12-{d:02d}' for d in range(1,24) if d!=14 and datetime.date(2026,12,d).weekday()<5]
le=lambda k,m: sum(math.exp(-m+i*math.log(m)-math.lgamma(i+1)) for i in range(k+1))
a=W.get('GR',.736)
def cmp(lb,hr):
    S=lambda D,ds,i: sum(D.get((d,h),[0]*4)[i] for d in ds for h in hr)
    n=len(WD); v,k,q,b=[S(SS,[T],i) for i in range(4)]; V,C,Q,B=[S(SS,WD,i) for i in range(4)]; x,X=S(O,[T],0),S(O,WD,0); rv,RV=S(O,[T],1),S(O,WD,1)
    m1,mw=[S(M,[T],i) for i in range(3)],[S(M,WD,i) for i in range(3)]; e=v*X/V; day=lambda f: sorted(f(d) for d in WD)
    rk=lambda f: f'{sum(y<f(T) for y in day(f))}/{n}'
    P(f'② {lb}（12月の平日{n}日の同じ時間: 平均〔今日より低い日〕）')
    P(f'  来た人 {v}（{V/n:.0f}・{rk(lambda d:S(SS,[d],0))}）｜カート {k}＝{k/v:.2%}（{C/V:.2%}・{rk(lambda d:S(SS,[d],1)/S(SS,[d],0))}）見込み {v*C/V:.1f}｜決済画面 {q} → 買った {b}＝{b/max(q,1):.0%}（{B/Q:.0%}）｜CVR {b/v:.2%}（{B/V:.2%}・{rk(lambda d:S(SS,[d],3)/S(SS,[d],0))}）')
    P(f'  注文 {x}（{X/n:.1f}・{rk(lambda d:S(O,[d],0))}）・今日の人数からの見込み {e:.1f}・この数以下 {le(x,e):.0%}・以上 {1-le(x-1,e):.0%}')
    P(f'  広告費 {m1[0]:,.0f}（{mw[0]/n:,.0f}）｜CPM {1000*m1[0]/m1[1]:,.0f}（{1000*mw[0]/mw[1]:,.0f}・{rk(lambda d:S(M,[d],0)/S(M,[d],1))}）｜CTR {m1[2]/m1[1]:.2%}（{mw[2]/mw[1]:.2%}）｜1人 {m1[0]/m1[2]:.0f}円（{mw[0]/mw[2]:.0f}・{rk(lambda d:S(M,[d],0)/S(M,[d],2))}）｜売上÷広告費 {rv/m1[0]:.2f}（{RV/mw[0]:.2f}・{rk(lambda d:S(O,[d],1)/S(M,[d],0))}）｜1件売る広告費 {m1[0]/max(x,1):,.0f}（{mw[0]/X:,.0f}）')
    y='2026-12-23'; P(f'  昨日の同じ時間: 来た人 {S(SS,[y],0)}・カート {S(SS,[y],1)/S(SS,[y],0):.2%}・注文 {S(O,[y],0)}・売上 {S(O,[y],1):,.0f}・広告費 {S(M,[y],0):,.0f}・売上÷広告費 {S(O,[y],1)/S(M,[y],0):.2f}')
cmp('0〜9時台',range(0,10)); cmp('0〜5時台',range(0,6)); cmp('6〜9時台',range(6,10))
P('  時間ごと 来た人/カート/買った/注文/広告費: '+'・'.join(f"{h}時 {SS[(T,h)][0]}/{SS[(T,h)][1]}/{SS[(T,h)][3]}/{O.get((T,h),(0,0))[0]}/{M.get((T,h),[0])[0]:,.0f}" for h in range(0,11) if (T,h) in SS))
P('③ 商品｜注文｜個数｜粗利｜広告費｜倍率｜利益')
for z in sorted(set(A)|set(G),key=lambda z:A.get(z,0)-(G[z][2]-G[z][3] if z in G else 0)):
    g=G[z] if z in G else [0,0,0,0]; k=A.get(z,0); f=g[2]-g[3]
    P(f"  {z}｜{g[0]}｜{g[1]}｜{f:,.0f}｜{k:,.0f}｜{f/k if k else 0:.2f}｜{f-k:+,.0f}")
P('④ 広告｜広告費｜表示｜クリック｜1人｜CPM｜3秒まで見た｜見た人が押す｜Meta のカート｜購入')
for st,ad,i,v in sorted(AD,key=lambda t:-t[3][0]):
    if v[0]<300: continue
    P(f"  {st} {ad}｜{v[0]:,.0f}｜{v[1]:.0f}｜{v[2]:.0f}｜{v[0]/v[2] if v[2] else 0:.0f}円｜{1000*v[0]/v[1]:,.0f}｜{v[3]/v[1]:.0%}｜{v[2]/v[3] if v[3] else 0:.1%}｜{v[4]:.0f}｜{v[5]:.0f}")
open('today_h10_1224.txt','w',encoding='utf-8').write('\n'.join(out)+'\n'); print('\n'.join(out))
