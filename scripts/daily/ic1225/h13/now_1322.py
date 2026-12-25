# -*- coding: utf-8 -*-
"""12/25 13:22 ユーザー「いま時点のパフォーマンスは？」。途中の数字。比べるのは 12月の平日の同じ時間（0〜12時台）"""
import json,re,csv,math,datetime,pickle,collections
R='/home/user/LOOana/'; out=[]; P=out.append
s=json.load(open('shop_1322_raw.json'))['data']; rows=lambda k:s[k]['tableData']['rows']
W=pickle.load(open('/tmp/rep1224w.pkl','rb')); COST=dict(W['COST'])
src=open(R+'scripts/product_tabs.py',encoding='utf-8').read(); PC=eval(re.search(r'^COST = (\{.*?\})',src,re.S|re.M)[1])
nm=lambda x: re.sub(r'【[^】]*】','',x).replace('LOOTY','').strip()
COST.update({k:v for k,v in PC.items() if k not in COST}); COST['ナノガラス脱毛パッド']=749; COST['優先配送']=0
G=collections.defaultdict(lambda:[0,0,0.])
for r in rows('p'):
    if not r['product_title']: continue
    z=nm(r['product_title'])
    if 'VIP' in z: continue
    for i,x in enumerate((int(r['orders']),int(r['net_items_sold']),float(r['gross_sales'])+float(r['discounts']))): G[z][i]+=x
AD=collections.defaultdict(lambda:[0.,0,0]); per=[]
for l in json.load(open('meta_ad_1322_raw.json'))['data']['data'].split('\n')[1:]:
    if not l.strip(): continue
    c=next(csv.reader([l.strip()])); v=[0 if x=='null' else float(x) for x in c[4:8]]; per.append((c[0],c[1],c[2],c[3],*v))
    AD[c[0]][0]+=v[0]; AD[c[0]][1]+=v[1]; AD[c[0]][2]+=v[2]
spend=sum(x[0] for x in AD.values())
base=lambda c: re.sub(r'(２|\s*[vV]\d+)$','',c.strip()).strip()
A2=collections.defaultdict(float)
MAP={'ナノガラス脱毛パッド２':'ナノガラス脱毛パッド'}
for c,v in AD.items(): A2[MAP.get(c,base(c))]+=v[0]
sale=sum(v[2] for v in G.values()); cogs=0
for z,v in G.items():
    assert z in COST,z; v.append(v[1]*COST[z]); cogs+=v[3]
o=sum(int(r['orders']) for r in rows('so')); S2=sum(float(r['gross_sales'])+float(r['discounts']) for r in rows('so'))
gp=sale-cogs; P(f"0時〜13:2x 注文 {o}・個数 {sum(v[1] for v in G.values())}・売上 {sale:,.0f}（時間別の合計 {S2:,.0f}）・粗利 {gp:,.0f}・広告費 {spend:,.0f}・倍率 {gp/spend:.2f}・利益 {gp-spend:+,.0f}")
im=sum(v[1] for v in AD.values()); ck=sum(v[2] for v in AD.values())
P(f"広告: 1人呼ぶ値段 {spend/ck:.0f}円・CPM {spend/im*1000:,.0f}・CTR {ck/im:.2%}・1件売る広告費 {spend/o:,.0f}")
# 来訪: 平日の同じ時間
H={}
for r in csv.DictReader(open(R+'data/daily/daily_sessions_hour.csv')): H[(r['date'],int(r['hour']))]=[int(r[k]) for k in ('visits','cart','checkout','buy')]
T={int(r['hour_of_day']):[int(r[k]) for k in ('sessions','sessions_with_cart_additions','sessions_that_reached_checkout','sessions_that_completed_checkout')] for r in rows('h')}
days=[d for d in sorted({k[0] for k in H}) if '2026-12-01'<=d<='2026-12-24' and datetime.date.fromisoformat(d).weekday()<5 and d!='2026-12-14']
le=lambda k,m: sum(math.exp(-m)*m**i/math.factorial(i) for i in range(k+1))
for a,b in ((0,12),(0,9),(10,12)):
    t=[sum(T.get(h,[0]*4)[i] for h in range(a,b+1)) for i in range(4)]
    w=[[sum(H.get((d,h),[0]*4)[i] for h in range(a,b+1)) for i in range(4)] for d in days]; q=[sum(x[i] for x in w) for i in range(4)]
    m=t[0]*q[3]/q[0]; pr=le(t[3],m) if t[3]<m else 1-le(t[3]-1,m)
    P(f"{a}〜{b}時台 来訪 {t[0]}・カート {t[1]/t[0]:.1%}・CVR {t[3]/t[0]:.2%}（{t[3]}件）｜平日{len(days)}日 {q[0]/len(days):.0f}人・{q[1]/q[0]:.1%}・{q[3]/q[0]:.2%}・見込み {m:.1f}件・{'この数以下' if t[3]<m else 'この数以上'} {pr:.0%}・CVR が今日より低い日 {sum(x[3]/x[0]<t[3]/t[0] for x in w)}/{len(days)}")
P('商品（自分の広告費だけ・カタログは別行）: 注文｜個数｜売上｜広告費｜倍率｜利益')
R2=[]
for z in set(G)|set(A2):
    v=G.get(z,[0,0,0.,0.]); a=A2.get(z,0); g=v[2]-v[3]; R2.append((g-a,z,v,a,g))
for d,z,v,a,g in sorted(R2,reverse=True): P(f"  {z}｜{v[0]}｜{v[1]}｜{v[2]:,.0f}｜{a:,.0f}｜{(f'{g/a:.2f}' if a else '—')}｜{d:+,.0f}")
P('広告1本ずつ: 広告費｜クリック｜1人｜CPM｜CTR')
for c,ads,ad,i,cost,im,ck,v3 in sorted(per,key=lambda x:-x[4]): P(f"  {c}/{ads} {ad} {cost:,.0f}｜{ck:.0f}｜{cost/ck if ck else 0:.0f}円｜{cost/im*1000 if im else 0:,.0f}｜{ck/im if im else 0:.1%}｜見た人が押す {ck/v3 if v3 else 0:.1%}")
open('now_1322.txt','w',encoding='utf-8').write('\n'.join(out)+'\n'); print('\n'.join(out[:36]))
