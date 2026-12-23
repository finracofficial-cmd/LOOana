# -*- coding: utf-8 -*-
"""12/23 21:04 ユーザー「今時点のパフォーマンスどうなんだい？」: 20時台まで入れて、午前と午後に分けて12月の平日の同じ時間と比べる。途中の数字。広告費は Meta の取り込み（21:04 の写し）まで。"""
import json,csv,re,math,datetime,pickle,collections
R='/home/user/LOOana/'; H19=R+'scripts/daily/ic1223/h19b/'; out=[]; P=out.append; T='2026-12-23'
s=json.load(open('shop_2104_raw.json'))['data']; rows=lambda d,k:d[k]['tableData']['rows']
SS={(r['date'],int(r['hour'])):[int(r[k]) for k in ('visits','cart','checkout','buy')] for r in csv.DictReader(open(R+'data/daily/daily_sessions_hour.csv'))}
K=('sessions','sessions_with_cart_additions','sessions_that_reached_checkout','sessions_that_completed_checkout')
for r in rows(s,'h'): SS[(T,int(r['hour_of_day']))]=[int(r[k]) for k in K]
O={}
for r in rows(json.load(open(H19+'shop_oh_1201_1223_raw.json'))['data'],'oh'):
    if r['day'] and r['day']!=T: O[(r['day'],int(r['hour_of_day']))]=(int(r['orders']),float(r['gross_sales'])+float(r['discounts']),int(r['net_items_sold']))
for r in rows(s,'o'): O[(T,int(r['hour_of_day']))]=(int(r['orders']),float(r['gross_sales'])+float(r['discounts']),int(r['net_items_sold']))
M={}
for f in (H19+'meta_hour_1201_1223_raw.json','meta_hour_2104_raw.json'):
    for l in json.load(open(f))['data']['data'].split('\n')[1:]:
        m=re.match(r'\s*(\d{4}-\d\d-\d\d),"(\d\d):[^"]*",(\S+)',l)
        if m: M[(m[1],int(m[2]))]=[0 if x=='null' else float(x) for x in m[3].split(',')]
WD=[f'2026-12-{d:02d}' for d in range(1,23) if d!=14 and datetime.date(2026,12,d).weekday()<5]; n=len(WD)
def le(k,m): return sum(math.exp(-m+i*math.log(m)-math.lgamma(i+1)) for i in range(k+1))
ge=lambda k,m: 1-le(k-1,m) if k else 1
def B(ds,hs):
    f=lambda D,z:[sum(D.get((d,h),[0]*4)[i] for d in ds for h in hs) for i in range(z)]
    return f(SS,4),f(O,3),f(M,3)
a=.736
P(f'① 時間のかたまり（12月の平日{n}日の同じ時間と比べた）')
for lb,hs in (('0〜11時台',range(12)),('12〜20時台',range(12,21)),('　12〜15時台',range(12,16)),('　16〜20時台',range(16,21)),('0〜20時台 通し',range(21))):
    x,xo,xm=B(WD,hs); y,yo,ym=B([T],hs); e=y[0]*xo[0]/x[0]; ec=y[0]*x[1]/x[0]
    q=le(yo[0],e) if yo[0]<e else ge(yo[0],e); qc=le(y[1],ec) if y[1]<ec else ge(y[1],ec)
    P(f"  {lb}: 来た人 {y[0]}（平日 {x[0]/n:.0f}）｜カート {y[1]/y[0]:.1%}（{x[1]/x[0]:.1%}・{y[1]} ↔ {ec:.1f}・{qc:.1%}）｜CVR {y[3]/y[0]:.2%}（{x[3]/x[0]:.2%}）｜注文 {yo[0]} ↔ 見込み {e:.1f}（{q:.0%}）・平日 {xo[0]/n:.1f}｜個数/注文 {yo[2]/yo[0]:.2f}（{xo[2]/xo[0]:.2f}）｜1注文 {yo[1]/yo[0]:,.0f}円（{xo[1]/xo[0]:,.0f}）")
    lo=[sum(SS.get((d,h),[0]*4)[0] for h in hs) and sum(SS[(d,h)][1] for h in hs if (d,h) in SS)/sum(SS[(d,h)][0] for h in hs if (d,h) in SS) for d in WD]
    P(f"      カート率が今日より低い平日 {sum(v<y[1]/y[0] for v in lo)}/{n}日（{min(lo):.1%}〜{max(lo):.1%}）")
for lb,hs in (('0〜11時台',range(12)),('12〜19時台',range(12,20)),('0〜19時台',range(20))):
    x,xo,xm=B(WD,hs); y,yo,ym=B([T],hs)
    P(f"  広告 {lb}: 広告費 {ym[0]:,.0f}（{xm[0]/n:,.0f}）・CPM {1000*ym[0]/ym[1]:,.0f}（{1000*xm[0]/xm[1]:,.0f}）・CTR {ym[2]/ym[1]:.2%}（{xm[2]/xm[1]:.2%}）・1人 {ym[0]/ym[2]:.0f}円（{xm[0]/xm[2]:.0f}）・1件売る広告費 {ym[0]/yo[0]:,.0f}円（{xm[0]/xo[0]:,.0f}）・利益の目安 {yo[1]*a-ym[0]:+,.0f}（{(xo[1]*a-xm[0])/n:+,.0f}）")
# 午前がふだん並みだったら
x,xo,xm=B(WD,range(12)); y,yo,ym=B([T],range(12)); e=y[0]*xo[0]/x[0]; add=(e-yo[0])*xo[1]/xo[0]*a
P(f'  午前（0〜11時台）が平日の割合で買われていたら: 注文 +{e-yo[0]:.1f}件・粗利 {add:+,.0f}円（目安）')
# ② 商品
W=pickle.load(open('/tmp/rep1222w.pkl','rb')); COST=dict(W['COST'])
nm=lambda x: re.sub(r'【[^】]*】','',x).replace('LOOTY','').strip()
G=collections.defaultdict(lambda:[0,0,0.,0.])
for r in rows(s,'p'):
    if not r['product_title']: continue
    z=nm(r['product_title']); g=float(r['gross_sales'])+float(r['discounts']); u=int(r['net_items_sold'])
    if 'VIP' in z: continue
    c=0 if z=='優先配送' else COST.get(z)
    if z=='ナノガラス脱毛パッド': c=740 if r['product_variant_title'] in ('マットブラック','ピンク') else 757
    assert c is not None,z
    G[z][0]+=int(r['orders']); G[z][1]+=u; G[z][2]+=g; G[z][3]+=u*c
AD=collections.defaultdict(float); CL=collections.Counter()
for l in json.load(open('meta_ad_2104_raw.json'))['data']['data'].split('\n')[1:]:
    p=[v.strip().strip('"') for v in l.strip().split(',')]; z=re.sub(r'\s*[vV]\d+$','',p[1]).strip(); f=lambda v:0 if v=='null' else float(v)
    AD[z]+=f(p[5]); CL[z]+=f(p[7])
AT=float(json.load(open('meta_total_2104_raw.json'))['data']['data'].split('\n')[1].split(',')[1])
gp=sum(v[2]-v[3] for v in G.values()); od=sum(int(r['orders']) for r in rows(s,'o')); sl=sum(float(r['gross_sales'])+float(r['discounts']) for r in rows(s,'o'))
assert round(sl)==round(sum(v[2] for v in G.values())) and abs(sum(AD.values())-AT)<30, (sl,sum(AD.values()),AT)
P(f'② 21:04 まで: 注文 {od}・売上 {sl:,.0f}・粗利 {gp:,.0f}・広告費 {AT:,.0f}（少し遅れ）・倍率 {gp/AT:.2f}・利益 {gp-AT:+,.0f}')
P('  商品｜個数｜粗利｜広告費｜倍率｜利益｜押した人')
for z in sorted(set(G)|set(AD),key=lambda z:(G[z][2]-G[z][3])-AD[z]):
    v=G[z]; g=v[2]-v[3]
    if AD[z]<1 and not v[1]: continue
    P(f"  {z}｜{v[1]}｜{g:,.0f}｜{AD[z]:,.0f}｜{(f'{g/AD[z]:.2f}') if AD[z] else '-'}｜{g-AD[z]:+,.0f}｜{CL[z]:.0f}")
open('now_2104.txt','w',encoding='utf-8').write('\n'.join(out)+'\n'); print('\n'.join(out))
# ③ この3日: 弱い時間は毎日同じか（来た人からの見込み＝12月の平日の同じ時間のカート率・注文の割合）
P('③ この3日の時間のかたまり: カート（見込み）・注文（見込み）')
for d in ('2026-12-21','2026-12-22',T):
    q=[]
    for lb,hs in (('0〜8',range(9)),('9〜11',range(9,12)),('12〜15',range(12,16)),('16〜19',range(16,20)),('20〜23',range(20,24))):
        w=[x for x in WD if x not in ('2026-12-21','2026-12-22')]
        x,xo,_=B(w,hs); y,yo,_=B([d],hs)
        if d==T and lb=='20〜23': continue
        e=y[0]*xo[0]/x[0]; q.append(f"{lb}時 カート {y[1]}（{y[0]*x[1]/x[0]:.1f}）注文 {yo[0]}（{e:.1f}）")
    P(f'  {d[5:]}: '+'｜'.join(q))
open('now_2104.txt','w',encoding='utf-8').write('\n'.join(out)+'\n'); print('\n'.join(out[-4:]))
