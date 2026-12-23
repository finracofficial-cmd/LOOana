# -*- coding: utf-8 -*-
"""12/23 21:13 ユーザー「12時以降のパフォーマンスは？りえきこみ」: 12時から 21:13 までを、商品の原価で利益まで出す。平日どうし・同じ時間（12〜20時台）とも比べる。途中の数字。広告費は Meta 21:12 の取り込み。"""
import json,csv,re,math,datetime,pickle,collections
R='/home/user/LOOana/'; H19=R+'scripts/daily/ic1223/h19b/'; out=[]; P=out.append; T='2026-12-23'
s=json.load(open('shop_2113_raw.json'))['data']; rows=lambda d,k:d[k]['tableData']['rows']
W=pickle.load(open('/tmp/rep1222w.pkl','rb')); COST=dict(W['COST'])
nm=lambda x: re.sub(r'【[^】]*】','',x).replace('LOOTY','').strip()
def goods(rs):
    G=collections.defaultdict(lambda:[0,0,0.,0.])
    for r in rs:
        if not r['product_title']: continue
        z=nm(r['product_title'])
        if 'VIP' in z: continue
        v=r['product_variant_title'] or ''; g=float(r['gross_sales'])+float(r['discounts']); u=int(r['net_items_sold'])
        c=0 if z=='優先配送' else COST.get(z)
        if z=='ナノガラス脱毛パッド': c=740 if ('ブラック' in v or 'ピンク' in v) else 757
        assert c is not None,z
        G[z][0]+=int(r['orders']); G[z][1]+=u; G[z][2]+=g; G[z][3]+=u*c
    return G
# 広告費: 商品×時間
CH=collections.defaultdict(lambda:[0.,0.,0.])
for l in json.load(open('meta_camphour_2112_raw.json'))['data']['data'].split('\n')[1:]:
    m=re.match(r'\s*2026-12-23,(.+),"(\d\d):[^"]*",([^,]+),([^,]+),([^,]+)$',l); assert m,l
    z=re.sub(r'\s*[vV]\d+$','',m[1].strip('"')).strip()
    for i,x in enumerate(m.groups()[2:]): CH[(z,int(m[2]))][i]+=0 if x=='null' else float(x)
tot=[float(x) for x in json.load(open('meta_total_2112_raw.json'))['data']['data'].split('\n')[1].split(',')[1:]]
hs=sum(v[0] for v in CH.values()); P(f'広告費: 時間×商品の合計 {hs:,.0f}（こちらが新しい）・日の合計 {tot[0]:,.0f}（21:04 の写し）'); assert 0<=hs-tot[0]<3000; tot[0]=hs
am=sum(v[0] for (z,h),v in CH.items() if h<12); pm=tot[0]-am
G=goods([r for r in rows(s,'p12') if r['day']==T]); GA=goods(rows(s,'p0'))
sl=sum(v[2] for v in G.values()); gp=sum(v[2]-v[3] for v in G.values()); sa=sum(v[2] for v in GA.values()); ga=sum(v[2]-v[3] for v in GA.values())
o={int(r['hour_of_day']):r for r in rows(s,'o')}; od=lambda a,b: sum(int(r['orders']) for h,r in o.items() if a<=h<b)
net=lambda a,b: sum(float(r['gross_sales'])+float(r['discounts']) for h,r in o.items() if a<=h<b)
assert round(sl)==round(net(12,24)) and round(sa)==round(net(0,24)), (sl,net(12,24),sa,net(0,24))
P('① 時間｜注文｜個数｜売上｜粗利｜広告費｜倍率｜利益｜1件売る広告費｜1注文の粗利')
def line(lb,n,u,S,g,c): P(f'  {lb}｜{n}｜{u}｜{S:,.0f}｜{g:,.0f}｜{c:,.0f}｜{g/c:.2f}｜{g-c:+,.0f}｜{c/n:,.0f}｜{g/n:,.0f}')
un=lambda D: sum(v[1] for z,v in D.items() if z!='優先配送')
line('0〜11時台',od(0,12),un(GA)-un(G),sa-sl,ga-gp,am); line('12時〜21:13',od(12,24),un(G),sl,gp,pm); line('1日',od(0,24),un(GA),sa,ga,tot[0])
# 12月の平日15日の同じ時間（12〜20時台・粗利率73.6%で置いた目安どうし）
SS={(r['date'],int(r['hour'])):[int(r[k]) for k in ('visits','cart','checkout','buy')] for r in csv.DictReader(open(R+'data/daily/daily_sessions_hour.csv'))}
K=('sessions','sessions_with_cart_additions','sessions_that_reached_checkout','sessions_that_completed_checkout')
for r in rows(s,'h'): SS[(T,int(r['hour_of_day']))]=[int(r[k]) for k in K]
O={(r['day'],int(r['hour_of_day'])):(int(r['orders']),float(r['gross_sales'])+float(r['discounts'])) for r in rows(json.load(open(H19+'shop_oh_1201_1223_raw.json'))['data'],'oh') if r['day'] and r['day']!=T}
for h,r in o.items(): O[(T,h)]=(int(r['orders']),float(r['gross_sales'])+float(r['discounts']))
M={}
for l in json.load(open(H19+'meta_hour_1201_1223_raw.json'))['data']['data'].split('\n')[1:]:
    m=re.match(r'\s*(\d{4}-\d\d-\d\d),"(\d\d):[^"]*",(\S+)',l)
    if m and m[1]!=T: M[(m[1],int(m[2]))]=[0 if x=='null' else float(x) for x in m[3].split(',')][:3]
for (z,h),v in CH.items(): M[(T,h)]=[x+y for x,y in zip(M.get((T,h),[0,0,0]),v)]
WD=[f'2026-12-{d:02d}' for d in range(1,23) if d!=14 and datetime.date(2026,12,d).weekday()<5]; n=len(WD); hr=range(12,21); a=.736
le=lambda k,m: sum(math.exp(-m+i*math.log(m)-math.lgamma(i+1)) for i in range(k+1))
S=lambda D,ds,i: sum(D.get((d,h),[0]*4)[i] for d in ds for h in hr)
v,c,b=[S(SS,[T],i) for i in (0,1,3)]; V,C,Bu=[S(SS,WD,i) for i in (0,1,3)]; N,NW=S(O,[T],0),S(O,WD,0); R1,RW=S(O,[T],1),S(O,WD,1)
m1,mw=[S(M,[T],i) for i in range(3)],[S(M,WD,i) for i in range(3)]; e=v*NW/V
pr=sorted((sum(O.get((d,h),(0,0))[1] for h in hr)*a-sum(M.get((d,h),[0]*3)[0] for h in hr),d[5:]) for d in WD); today=R1*a-m1[0]
P(f'② 12〜20時台（{n}日の平日の平均と比べた）'); 
P(f'  来た人 {v}（{V/n:.0f}）｜カート {c/v:.1%}（{C/V:.1%}）｜CVR {b/v:.2%}（{Bu/V:.2%}）｜注文 {N}（{NW/n:.1f}・今日の人数からの見込み {e:.1f}・この数以上 {1-le(N-1,e):.0%}）')
P(f'  広告費 {m1[0]:,.0f}（{mw[0]/n:,.0f}）｜CPM {1000*m1[0]/m1[1]:,.0f}（{1000*mw[0]/mw[1]:,.0f}）｜CTR {m1[2]/m1[1]:.2%}（{mw[2]/mw[1]:.2%}）｜1人 {m1[0]/m1[2]:.0f}円（{mw[0]/mw[2]:.0f}）｜1件売る広告費 {m1[0]/N:,.0f}（{mw[0]/NW:,.0f}）')
P(f'  利益の目安（粗利率73.6%どうし） {today:+,.0f}（平均 {sum(x for x,_ in pr)/n:+,.0f}・今日より低い日 {sum(x<today for x,_ in pr)}/{n}）｜倍率 {R1*a/m1[0]:.2f}（{RW*a/mw[0]:.2f}）')
P('  日ごと: '+'・'.join(f'{d} {x/1e4:+.1f}万' for x,d in sorted(pr,key=lambda t:t[1])))
P('③ 商品（12時から）｜個数｜粗利｜広告費｜倍率｜利益｜0〜11時台の利益｜1日の利益')
cp=lambda z,a_,b_: sum(CH.get((z,h),[0])[0] for h in range(a_,b_))
Z={z for z,_ in CH}|set(G)|set(GA); f=lambda D,z: D[z][2]-D[z][3] if z in D else 0
for z in sorted(Z,key=lambda z:cp(z,12,24)-f(G,z)):
    k,g,g0=cp(z,12,24),f(G,z),f(GA,z)-f(G,z)
    if k<1 and not g and not g0: continue
    P(f"  {z}｜{G[z][1] if z in G else 0}｜{g:,.0f}｜{k:,.0f}｜{(f'{g/k:.2f}') if k>=1 else '-'}｜{g-k:+,.0f}｜{g0-cp(z,0,12):+,.0f}｜{f(GA,z)-cp(z,0,24):+,.0f}")
open('pm_2113.txt','w',encoding='utf-8').write('\n'.join(out)+'\n'); print('\n'.join(out))
# 21:14:59 の1件（ワイド水切りワイパー 1個・#34486）を足した場合
w=3980-COST['ワイド水切りワイパー']; g2,ga2=gp+w,ga+w
P(f'④ 21:14 の1件（ワイド水切りワイパー・粗利 {w:,.0f}）を足すと: 12時から {od(12,24)+1}注文・利益 {g2-pm:+,.0f}・倍率 {g2/pm:.2f}／1日 {od(0,24)+1}注文・利益 {ga2-tot[0]:+,.0f}・倍率 {ga2/tot[0]:.2f}')
open('pm_2113.txt','w',encoding='utf-8').write('\n'.join(out)+'\n'); print(out[-1])
