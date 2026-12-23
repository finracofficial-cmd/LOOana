# -*- coding: utf-8 -*-
"""12/23 19:42 ユーザー「なにがどうしてこうなった、また分析して」: 今日 0〜18時台を、12月の平日15日の同じ時間と並べて、足りない注文と利益を順に分ける。途中の数字。"""
import json,csv,re,math,datetime,pickle,collections
R='/home/user/LOOana/'; out=[]; P=out.append
s=json.load(open('shop_1942_raw.json'))['data']; b=json.load(open('base_raw.json'))['data']; T='2026-12-23'
rows=lambda d,k:d[k]['tableData']['rows']
SS={(r['date'],int(r['hour'])):[int(r[k]) for k in ('visits','cart','checkout','buy')] for r in csv.DictReader(open(R+'data/daily/daily_sessions_hour.csv'))}
K=('sessions','sessions_with_cart_additions','sessions_that_reached_checkout','sessions_that_completed_checkout')
for r in rows(s,'h'): SS[(T,int(r['hour_of_day']))]=[int(r[k]) for k in K]
O={}
for r in rows(json.load(open('shop_oh_1201_1223_raw.json'))['data'],'oh'):
    if r['day']: O[(r['day'],int(r['hour_of_day']))]=(int(r['orders']),float(r['gross_sales'])+float(r['discounts']),int(r['net_items_sold']))
M={}
for l in json.load(open('meta_hour_1201_1223_raw.json'))['data']['data'].split('\n')[1:]:
    m=re.match(r'\s*(\d{4}-\d\d-\d\d),"(\d\d):[^"]*",(\S+)',l)
    if m: M[(m[1],int(m[2]))]=[0 if x=='null' else float(x) for x in m[3].split(',')]
WD=[f'2026-12-{d:02d}' for d in range(1,23) if d!=14 and datetime.date(2026,12,d).weekday()<5]; n=len(WD)
def le(k,m): return sum(math.exp(-m+i*math.log(m)-math.lgamma(i+1)) for i in range(k+1))
def B(ds,hs):
    v=[sum(SS.get((d,h),[0]*4)[i] for d in ds for h in hs) for i in range(4)]
    o=[sum(O.get((d,h),(0,0,0))[i] for d in ds for h in hs) for i in range(3)]
    m=[sum(M.get((d,h),[0]*3)[i] for d in ds for h in hs) for i in range(3)]
    return v,o,m
H=range(19)
b0,bo,bm=B(WD,H); t,to,tm=B([T],H)
P(f'① 今日 0〜18時台 と 12月の平日{n}日の同じ時間（1日あたり）')
P(f'  来た人 {t[0]:,}（{b0[0]/n:,.0f}）・カートに入れる割合 {t[1]/t[0]:.2%}（{b0[1]/b0[0]:.2%}）・カートのあと買う割合 {t[3]/t[1]:.0%}（{b0[3]/b0[1]:.0%}）・CVR {t[3]/t[0]:.2%}（{b0[3]/b0[0]:.2%}）')
P(f'  注文 {to[0]}（{bo[0]/n:.1f}）・1注文の売上 {to[1]/to[0]:,.0f}円（{bo[1]/bo[0]:,.0f}）')
P(f'  広告費 {tm[0]:,.0f}（{bm[0]/n:,.0f}）・CPM {1000*tm[0]/tm[1]:,.0f}（{1000*bm[0]/bm[1]:,.0f}）・CTR {tm[2]/tm[1]:.2%}（{bm[2]/bm[1]:.2%}）・1人呼ぶ値段 {tm[0]/tm[2]:.0f}円（{bm[0]/bm[2]:.0f}）')
a=.736
P(f'  利益の目安（粗利率 73.6%）: 今日 {to[1]*a-tm[0]:+,.0f} ／ 平日 {(bo[1]*a-bm[0])/n:+,.0f}円/日')
# 注文の差: 人数 → 買う割合（時間のかたまりごと）
r0=bo[0]/b0[0]; dn=(t[0]-b0[0]/n)*r0
P(f'  注文の差 {to[0]-bo[0]/n:+.1f}件 ＝ 来た人が少ない分 {dn:+.1f} ＋ 買う割合の分 {to[0]-t[0]*r0:+.1f}')
c0,c1=(bm[0]/n)/(bm[2]/n),tm[0]/tm[2]
P(f'    来た人が少ない分の中身: 広告費 {tm[0]/(bm[0]/n):.2f}倍・1人呼ぶ値段 {c1/c0:.2f}倍')
for lb,hs in (('0〜11時台',range(12)),('12〜15時台',range(12,16)),('16〜18時台',range(16,19))):
    x,xo,xm=B(WD,hs); y,yo,ym=B([T],hs); e=y[0]*xo[0]/x[0]
    P(f'    {lb}: 注文 {yo[0]}（来た人 {y[0]} × 平日 {xo[0]/x[0]:.2%} ＝ {e:.1f}・差 {yo[0]-e:+.1f}・この数以下 {le(yo[0],e):.0%}）｜カート {y[1]/y[0]:.1%}（{x[1]/x[0]:.1%}・{y[1]}/{y[0]*x[1]/x[0]:.1f}・この数以下 {le(y[1],y[0]*x[1]/x[0]):.1%}）｜利益の目安 {yo[1]*a-ym[0]:+,.0f}（平日 {(xo[1]*a-xm[0])/n:+,.0f}）')
P(f'  0〜18時台の通し: 注文 {to[0]} ↔ 来た人からの見込み {t[0]*r0:.1f}（この数以下 {le(to[0],t[0]*r0):.0%}）・カート {t[1]} ↔ {t[0]*b0[1]/b0[0]:.1f}（{le(t[1],t[0]*b0[1]/b0[0]):.1%}）')
# 平日どうしの日ごと
q=sorted((B([d],H)[1][0],d[5:]) for d in WD); P('  0〜18時台の注文（平日）: '+'・'.join(f'{d} {k}' for k,d in q[:6])+f' … 最大 {q[-1][0]}')
q=sorted((B([d],H)[0][1]/B([d],H)[0][0],d[5:]) for d in WD); P('  0〜18時台のカート率の低い順: '+'・'.join(f'{d} {k:.2%}' for k,d in q[:5]))
# 利益の差を円で
g0=bo[1]*a/bo[0]; g1=to[1]*a/to[0]
P(f'  利益の差（目安）{(to[1]*a-tm[0])-(bo[1]*a-bm[0])/n:+,.0f}円 ＝ 来た人が少ない分の粗利 {dn*g0:+,.0f} ＋ 買う割合 {(to[0]-t[0]*r0)*g0:+,.0f} ＋ 1注文の粗利 {to[0]*(g1-g0):+,.0f} ＋ 広告費が少ない分 {bm[0]/n-tm[0]:+,.0f}')
# ② 商品
W=pickle.load(open('/tmp/rep1222w.pkl','rb')); COST=dict(W['COST'])
nm=lambda x: re.sub(r'【[^】]*】','',x).replace('LOOTY','').strip()
G=collections.defaultdict(lambda:[0,0,0.,0.])
tot=[0.,0.]
for r in rows(s,'p'):
    if not r['product_title']: continue
    z=nm(r['product_title']); g=float(r['gross_sales'])+float(r['discounts']); u=int(r['net_items_sold'])
    if 'VIP' in z: continue
    c=0 if z=='優先配送' else COST.get(z)
    if z=='ナノガラス脱毛パッド': c=740 if r['product_variant_title'] in ('マットブラック','ピンク') else 757
    assert c is not None,z
    G[z][0]+=int(r['orders']); G[z][1]+=u; G[z][2]+=g; G[z][3]+=u*c
AD=collections.defaultdict(float); CL=collections.Counter(); CT=collections.Counter()
for l in json.load(open('meta_ad_1942_raw.json'))['data']['data'].split('\n')[1:]:
    p=[x.strip().strip('"') for x in l.strip().split(',')]
    z=re.sub(r'\s*[vV]\d+$','',p[1]).strip(); f=lambda x:0 if x=='null' else float(x)
    AD[z]+=f(p[5]); CL[z]+=f(p[7]); CT[z]+=f(p[9])
AT=float(json.load(open('meta_total_1942_raw.json'))['data']['data'].split('\n')[1].split(',')[1])
gp=sum(v[2]-v[3] for v in G.values())
P(f"② 今日ここまで（19:42）: 注文 {sum(int(r['orders']) for r in rows(s,'o'))}・売上 {sum(v[2] for v in G.values()):,.0f}・粗利 {gp:,.0f}・広告費 {AT:,.0f}・倍率 {gp/AT:.2f}・利益 {gp-AT:+,.0f}（広告費の合計 {AT:,.0f} ↔ 広告ごとの足し算 {sum(AD.values()):,.0f}）")
P('  商品｜個数｜粗利｜広告費｜倍率｜利益｜押した人｜カート(Meta)')
for z in sorted(set(G)|set(AD),key=lambda z:(G[z][2]-G[z][3])-AD[z]):
    v=G[z]; g=v[2]-v[3]
    if AD[z]<1 and not v[1]: continue
    P(f"  {z}｜{v[1]}｜{g:,.0f}｜{AD[z]:,.0f}｜{(g/AD[z]):.2f}｜{g-AD[z]:+,.0f}｜{CL[z]:.0f}｜{CT[z]:.0f}" if AD[z] else f"  {z}｜{v[1]}｜{g:,.0f}｜0｜-｜{g:+,.0f}｜0｜0")
# ③ 16〜18時台 のページ
bb=collections.defaultdict(lambda:[0,0,0]); tt=collections.defaultdict(lambda:[0,0,0])
for r in rows(b,'base'):
    d=r['day']
    if d=='2026-12-14' or not r['landing_page_path']: continue
    x=[int(r[k]) for k in (K[0],K[1],K[3])]; q=tt if d==T else bb if datetime.date.fromisoformat(d).weekday()<5 else None
    if q is not None:
        for i in range(3): q[r['landing_page_path']][i]+=x[i]
P('③ 16〜18時台の着いたページ（今日 来訪8以上）: ページ｜来訪｜カート（12/09〜22 の平日の割合からの見込み）｜購入（見込み）')
e=[0,0]
for k,v in sorted(tt.items(),key=lambda x:-x[1][0]):
    w=bb.get(k,[0,0,0]); ec=v[0]*w[1]/w[0] if w[0] else 0; eb=v[0]*w[2]/w[0] if w[0] else 0; e[0]+=ec; e[1]+=eb
    if v[0]>=8: P(f'  {k[:62]}｜{v[0]}｜{v[1]}（{ec:.1f}）｜{v[2]}（{eb:.1f}）')
P(f'  合計 来訪 {sum(v[0] for v in tt.values())}・カート {sum(v[1] for v in tt.values())}（{e[0]:.1f}）・購入 {sum(v[2] for v in tt.values())}（{e[1]:.1f}）')
# ④ OS / 入口
q=collections.defaultdict(lambda:[0,0,0]); w=collections.defaultdict(lambda:[0,0,0])
for r in rows(b,'os'):
    if r['day']=='2026-12-14' or datetime.date.fromisoformat(r['day']).weekday()>4: continue
    k=(r['session_device_os'] or '-')+'／'+(r['referrer_name'] or '直接'); u=q if r['day']==T else w
    for i,c in enumerate((K[0],K[1],K[3])): u[k][i]+=int(r[c])
P('④ 16〜18時台 端末／入口: 今日 来訪｜カート｜購入（12/15〜22 の平日のカート率・CVR）')
for k,v in sorted(q.items(),key=lambda x:-x[1][0])[:6]:
    x=w[k]; P(f'  {k}｜{v[0]}｜{v[1]}｜{v[2]}（{x[1]/x[0]:.1%}・{x[2]/x[0]:.1%}）' if x[0] else f'  {k}｜{v}')
open('again_1223.txt','w',encoding='utf-8').write('\n'.join(out)+'\n'); print('\n'.join(out))
