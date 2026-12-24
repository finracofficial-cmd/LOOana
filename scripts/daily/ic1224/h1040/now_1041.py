# -*- coding: utf-8 -*-
"""12/24 10:41 ユーザー「10時40分時点のパフォーマンスを整理して、いままで悪かった理由も推察して」。途中の数字。比べるのは 0〜9時台（12月の平日・12/14 除く）"""
import json,re,csv,math,datetime,pickle,collections
R='/home/user/LOOana/'; T='2026-12-24'; out=[]; P=out.append
g_=lambda f:(lambda x:x.get('data',x))(json.load(open(f)))
s=g_('shop_1041_raw.json'); old=g_('../h10/shop_h10_raw.json'); rows=lambda k,q=None:(q or s)[k]['tableData']['rows']
W=pickle.load(open('/tmp/rep1223w.pkl','rb')); COST=dict(W['COST'])
import sys; sys.path.insert(0,R+'scripts')
src=open(R+'scripts/product_tabs.py',encoding='utf-8').read(); PC=eval(re.search(r'^COST = (\{.*?\})',src,re.S|re.M)[1])
nm=lambda x: re.sub(r'【[^】]*】','',x).replace('LOOTY','').strip()
G=collections.defaultdict(lambda:[0,0,0.,0.])
for r in rows('p'):
    if not r['product_title']: continue
    z=nm(r['product_title'])
    if 'VIP' in z: continue
    v=r['product_variant_title'] or ''; c=0 if z=='優先配送' else COST.get(z,PC.get(z))
    if z=='ナノガラス脱毛パッド': c=740 if ('ブラック' in v or 'ピンク' in v) else 757
    assert c is not None,z
    u=int(r['net_items_sold']); g=float(r['gross_sales'])+float(r['discounts'])
    for i,x in enumerate((int(r['orders']),u,g,u*c)): G[z][i]+=x
o={int(r['hour_of_day']):(int(r['orders']),float(r['gross_sales'])+float(r['discounts'])) for r in rows('o')}
O={(r['day'],int(r['hour_of_day'])):(int(r['orders']),float(r['gross_sales'])+float(r['discounts'])) for r in rows('oy',old) if r['day'] and r['day']!=T}
for h,v in o.items(): O[(T,h)]=v
sale=sum(v[1] for v in o.values()); gp=sum(v[2]-v[3] for v in G.values()); assert round(sale)==round(sum(v[2] for v in G.values())),(sale,sum(v[2] for v in G.values()))
M={}
for l in json.load(open('../h10/meta_hour_1201_1224_raw.json'))['data']['data'].split('\n')[1:]:
    m=re.match(r'\s*(\d{4}-\d\d-\d\d),"(\d\d):[^"]*",(\S+)',l); M[(m[1],int(m[2]))]=[0 if x=='null' else float(x) for x in m[3].split(',')][:3]
for l in json.load(open('meta_hour_1041_raw.json'))['data']['data'].split('\n')[1:]:
    m=re.search(r'"(\d\d):[^"]*",(\S+)',l); assert m,l
    M[(T,int(m[1]))]=[0 if x=='null' else float(x) for x in m[2].split(',')][:3]
A=collections.defaultdict(float); AD=[]
for l in json.load(open('meta_ad_1041_raw.json'))['data']['data'].split('\n')[1:]:
    c=next(csv.reader([l.strip()])); n=re.sub(r'\s*[vV]\d+$','',c[0]).strip(); v=[0 if x=='null' else float(x) for x in c[3:]]
    A[n]+=v[0]; AD.append((c[0],c[1],c[2],v))
ca=sum(A.values()); ch=sum(v[0] for (d,h),v in M.items() if d==T); c=max(ca,ch); N=sum(v[0] for v in o.values()); n2=sum(v[1] for z,v in G.items() if z!='優先配送')
P(f'① 0時〜10:41（途中）: 注文 {N}・個数 {n2}・売上 {sale:,.0f}・粗利 {gp:,.0f}・広告費 {c:,.0f}（広告別 {ca:,.0f}）・倍率 {gp/c:.2f}・利益 {gp-c:+,.0f}・1件売る広告費 {c/N:,.0f}・1注文の粗利 {gp/N:,.0f}')
K=('sessions','sessions_with_cart_additions','sessions_that_reached_checkout','sessions_that_completed_checkout')
SS={(r['date'],int(r['hour'])):[int(r[k]) for k in ('visits','cart','checkout','buy')] for r in csv.DictReader(open(R+'data/daily/daily_sessions_hour.csv'))}
for r in rows('h'): SS[(T,int(r['hour_of_day']))]=[int(r[k]) for k in K]
WD=[f'2026-12-{d:02d}' for d in range(1,24) if d!=14 and datetime.date(2026,12,d).weekday()<5]; a=W.get('GR',.736)
le=lambda k,m: sum(math.exp(-m+i*math.log(m)-math.lgamma(i+1)) for i in range(k+1))
S=lambda D,ds,i,hr: sum(D.get((d,h),[0]*4)[i] for d in ds for h in hr)
def line(lb,ds,hr):
    n=len(ds); v,k,q,b=[S(SS,ds,i,hr) for i in range(4)]; x,rv=S(O,ds,0,hr),S(O,ds,1,hr); m=[S(M,ds,i,hr) for i in range(3)]
    P(f'  {lb}: 来た人 {v/n:.0f}｜カート {k/v:.2%}｜CVR {b/v:.2%}｜注文 {x/n:.1f}｜売上 {rv/n:,.0f}｜広告費 {m[0]/n:,.0f}｜CPM {1000*m[0]/m[1]:,.0f}｜CTR {m[2]/m[1]:.2%}｜1人 {m[0]/m[2]:.0f}円｜1件売る広告費 {m[0]/x:,.0f}｜倍率の目安 {rv*a/m[0]:.2f}｜利益の目安 {(rv*a-m[0])/n:+,.0f}')
    return v,b,x
for lb,hr in (('0〜9時台',range(10)),('0〜5時台',range(6)),('6〜9時台',range(6,10))):
    P('② '+lb); t=line('今日',[T],hr); w=line(f'12月の平日{len(WD)}日の平均',WD,hr); line('12/21〜23 の平均',['2026-12-21','2026-12-22','2026-12-23'],hr); line('昨日',['2026-12-23'],hr)
    e=t[0]*w[2]/w[0]; P(f'  今日の人数からの注文の見込み {e:.1f} → {t[2]}（この数以下 {le(t[2],e):.0%}・以上 {1-le(t[2]-1,e):.0%}）')
P('  時間ごと 来た人/カート/買った/注文: '+'・'.join(f"{h}時 {SS[(T,h)][0]}/{SS[(T,h)][1]}/{SS[(T,h)][3]}/{O.get((T,h),(0,0))[0]}" for h in range(11)))
P('③ 商品｜個数｜売上｜粗利｜広告費｜倍率｜利益')
for z in sorted(set(A)|set(G),key=lambda z:A.get(z,0)-(G[z][2]-G[z][3] if z in G else 0)):
    g=G[z] if z in G else [0,0,0,0]; k=A.get(z,0); f=g[2]-g[3]; P(f"  {z}｜{g[1]}｜{g[2]:,.0f}｜{f:,.0f}｜{k:,.0f}｜{f/k if k else 0:.2f}｜{f-k:+,.0f}")
# ④ モールのセールが終わった翌朝・終わる前の夜は？（推察の確かめ）
P('④ 大きなセールが終わった翌朝（来た人・カート・CVR）と、ふだん（11/02〜12/23 の平日）')
al=sorted({d for d,h in SS if d<T}); wk=[d for d in al if datetime.date(*map(int,d.split('-'))).weekday()<5 and d not in('2026-11-03','2026-11-23','2026-12-14')]
def q(ds,hr): v,k,_,b=[S(SS,ds,i,hr) for i in range(4)]; return f'{v}人 カート {k/v:.2%} CVR {b/v:.2%}（{b}件）'
P('  ふだん 6〜9時台 '+q(wk,range(6,10))+'／0〜5時台 '+q(wk,range(6)))
for lb,d in (('Amazon ブラックフライデー（12/07 23:59 まで）の翌朝','2026-12-08'),('楽天スーパーSALE（12/11 1:59 まで）の朝','2026-12-11'),('楽天大感謝祭（12/24 1:59 まで）・Amazon クリスマスSale（12/23 23:59 まで）の朝',T)):
    P(f'  {lb} 6〜9時台 {q([d],range(6,10))}／0〜5時台 {q([d],range(6))}')
P('⑤ 夜20〜23時台 CVR: '+'・'.join(f"{d[5:]} {S(SS,[d],3,range(20,24))/S(SS,[d],0,range(20,24)):.1%}" for d in al[-10:]))
P('⑥ この3日と今日の時間帯ごとの CVR（0〜5／6〜11／12〜19／20〜23時台）')
for d in al[-5:]+[T]: P(f"  {d[5:]} "+'・'.join(f"{S(SS,[d],3,hr)/max(S(SS,[d],0,hr),1):.1%}（{S(SS,[d],3,hr)}/{S(SS,[d],0,hr)}）" for hr in (range(6),range(6,12),range(12,20),range(20,24))))
P('  ふだんの平日 '+'・'.join(f"{S(SS,wk,3,hr)/S(SS,wk,0,hr):.1%}" for hr in (range(6),range(6,12),range(12,20),range(20,24))))
open('now_1041.txt','w',encoding='utf-8').write('\n'.join(out)+'\n'); print('\n'.join(out))
