# -*- coding: utf-8 -*-
"""12/23 16時 ユーザー「この3日の倍率っていうのは悪化してる。で、この要因を分析すると一体何になるんだろ」
倍率 ＝ 1注文の粗利 × 押した人の注文の割合(CVR) × 押す割合(CTR) × 1000 ÷ 見せる値段(CPM)。3日＝12/21・22（終日）・23（16:02 まで）。平日どうしで比べる。"""
import json, csv, collections, datetime, math, re
R='/home/user/LOOana/'; out=[]; P=out.append
src=open('../deep3/deep3_1223.py',encoding='utf-8').read()
a=src.index("# ---- 日ごとの利益（商品別）"); b=src.index("P('① お金: 日ごと')")
code=src[a:b]
N=json.load(open('shop_1602_raw.json'))['data']; rw=lambda k:N[k]['tableData']['rows']
for r in rw('pd'): r['product_title']=None if (r['product_title'] and ('VIP' in r['product_title'] or r['product_title']=='優先配送')) else r['product_title']
rows=lambda k: rw('pd'); I=lambda r,k:int(r[k])
ad=json.load(open('meta_adset_1602_raw.json'))
# deep3 の Meta の形（末尾5列の手前3列＝cost,imp,clk）に合わせる: 末尾に2列そろえる
L=['h']
for l in ad['data']['data'].splitlines()[1:]:
    p=l.strip().split(','); L.append(','.join([p[0],p[1],p[3],p[4],p[5],'0','0']))
json.dump({'data':{'data':'\n'.join(L)}},open('/tmp/claude-0/-home-user-LOOana/91ae6ee3-db77-5228-ad52-aeac6ce2aa54/scratchpad/_m3.json','w'))
code=code.replace("open('meta3_raw.json')","open('/tmp/claude-0/-home-user-LOOana/91ae6ee3-db77-5228-ad52-aeac6ce2aa54/scratchpad/_m3.json')")
HOL={'2026-10-12','2026-11-03','2026-11-23'}; DROP={'2026-12-14'}
wk=lambda d: datetime.date.fromisoformat(d).weekday()>=5 or d in HOL
g0=globals(); exec(code,g0)
assert abs(sum(v for (d,n),v in ADP.items() if d=='2026-12-23')-sum(float(l.split(',')[3]) for l in ad['data']['data'].splitlines()[1:]))<1
CK=collections.Counter(); IM=collections.Counter()
for r in csv.DictReader(open(R+'data/daily/daily_ad_video.csv')):
    k=(r['date'],camp(r['campaign'])); CK[k]+=int(r['link_clicks'] or 0); IM[k]+=int(r['imp'] or 0)
for (d,n),v in M.items():
    if d=='2026-12-23': CK[(d,n)]+=v[2]; IM[(d,n)]+=v[1]
OD={r['day']:int(r['orders']) for r in json.load(open('../cpo/shop_1434_raw.json'))['data']['od']['tableData']['rows']}
OD['2026-12-23']=sum(int(r['orders']) for r in rw('oh')); assert OD['2026-12-23']==N['oc']['count']
UN=collections.Counter()
for n in g['S']:
    for r in g['series'](n): UN[(r['date'],n)]+=r['qty'] or 0
for r in rw('pd'):
    if r['product_title']: UN[('2026-12-23',nm(r['product_title']))]+=int(r['net_items_sold'])
def rng(a,b):
    d=datetime.date.fromisoformat(a); e=datetime.date.fromisoformat(b); L=[]
    while d<=e: L.append(str(d)); d+=datetime.timedelta(1)
    return L
wdays=lambda a,b:[d for d in rng(a,b) if not wk(d) and d not in DROP]
S=lambda X,ds,n=None: sum(v for (d,m),v in X.items() if d in ds and (n is None or m==n))
def F(ds):
    ds=set(ds); c=S(ADP,ds); gp=S(NET,ds)-S(CO,ds); o=sum(OD[d] for d in ds); k=S(CK,ds); i=S(IM,ds)
    return dict(n=len(ds),ad=c,gp=gp,o=o,k=k,i=i,r=gp/c,aov=gp/o,cvr=o/k,ctr=k/i,cpm=1000*c/i,cpc=c/k,cpo=c/o)
G={'11月中ごろの平日 11/6〜20':wdays('2026-11-06','2026-11-20'),'先週の平日 12/15〜18':PW,'12/21（月）':['2026-12-21'],'12/22（火）':['2026-12-22'],'12/23（水・16:02 まで）':['2026-12-23'],'この3日':T3}
A={k:F(v) for k,v in G.items()}
P('① 倍率を4つに分ける（1注文の粗利 × 押した100人の注文 ÷ 1人呼ぶ値段。1人呼ぶ値段＝見せる値段÷1,000回で押す人）')
P('時期｜倍率｜1注文の粗利｜押した100人の注文｜1人呼ぶ値段（見せる値段÷押す人）｜1件売る広告費｜注文/日｜広告費/日｜利益/日')
for k,x in A.items():
    P(f"  {k}｜{x['r']:.2f}｜{x['aov']:,.0f}円｜{100*x['cvr']:.2f}件｜{x['cpc']:.0f}円（{x['cpm']:,.0f}÷{1000*x['ctr']:.1f}）｜{x['cpo']:,.0f}円｜{x['o']/x['n']:.1f}｜{x['ad']/x['n']:,.0f}｜{(x['gp']-x['ad'])/x['n']:+,.0f}")
le_=lambda k,m: sum(math.exp(-m+i*math.log(m)-math.lgamma(i+1)) for i in range(k+1))
def dec(a,b):
    x,y=A[a],A[b]; T=y['r']-x['r']; Lm=T/math.log(y['r']/x['r'])
    q=[('見せる値段',-math.log(y['cpm']/x['cpm'])),('押す人',math.log(y['ctr']/x['ctr'])),('買う割合',math.log(y['cvr']/x['cvr'])),('1注文の粗利',math.log(y['aov']/x['aov']))]
    assert abs(sum(v for _,v in q)*Lm-T)<1e-6
    P(f"  [{a} → {b}] 倍率 {x['r']:.2f} → {y['r']:.2f}（{T:+.2f}）＝ "+'・'.join(f"{n} {v*Lm:+.2f}（×{math.exp(v):.2f}）" for n,v in q))
P('② どの要素が倍率を下げたか')
for b in ('12/21（月）','12/22（火）','12/23（水・16:02 まで）','この3日'): dec('先週の平日 12/15〜18',b)
dec('11月中ごろの平日 11/6〜20','先週の平日 12/15〜18'); dec('11月中ごろの平日 11/6〜20','この3日')
x,y=A['先週の平日 12/15〜18'],A['この3日']
m=y['k']*x['cvr']; P(f"  注文: 3日の {y['k']:.0f}クリックに先週の平日の割合なら {m:.1f}件 → {y['o']}件（この数以下 {le_(y['o'],m):.1%}）")
z=A['11月中ごろの平日 11/6〜20']; m=y['k']*z['cvr']; P(f"        11月中ごろの平日の割合なら {m:.1f}件（この数以下 {le_(y['o'],m):.1%}）")
# 今日は同じ時間どうし
H=collections.defaultdict(dict)
for l in json.load(open('../h09/meta_hourly_1201_1223_raw.json'))['data']['data'].splitlines()[1:]:
    q=next(csv.reader([l.strip()])); H[q[0]][int(q[1][:2])]=[0.0 if v=='null' else float(v) for v in q[2:5]]
OH=collections.defaultdict(dict)
for r in json.load(open('../h13/shop_h13_raw.json'))['data']['oh']: OH[r['day']][int(r['hour_of_day'])]=int(r['orders'])
P('③ 今日は途中なので、同じ 0〜15時台どうし（押した100人の注文・1人呼ぶ値段）')
for lb,ds in (('先週の平日',PW),('12/01〜12/11 の平日',wdays('2026-12-01','2026-12-11')),('12/21',['2026-12-21']),('12/22',['2026-12-22'])):
    c=sum(H[d].get(h,[0]*3)[0] for d in ds for h in range(16)); k=sum(H[d].get(h,[0]*3)[2] for d in ds for h in range(16)); o=sum(OH[d].get(h,0) for d in ds for h in range(16)); i=sum(H[d].get(h,[0]*3)[1] for d in ds for h in range(16))
    P(f"  {lb}: {100*o/k:.2f}件・{c/k:.0f}円（{1000*c/i:,.0f}÷{1000*k/i:.1f}）・注文 {o/len(ds):.1f}/日")
t=A['12/23（水・16:02 まで）']; P(f"  12/23: {100*t['cvr']:.2f}件・{t['cpc']:.0f}円（{t['cpm']:,.0f}÷{1000*t['ctr']:.1f}）・注文 {t['o']}")
P('④ 商品ごと: 3日の倍率 ← 先週の平日｜3日の利益｜先週の平日と同じ倍率ならとの差｜1人呼ぶ値段｜押した100人の個数')
Q=[]
for n in {n for (d,n) in list(ADP) if d in T3}:
    a=S(ADP,T3,n)
    if a<1000: continue
    gp=S(NET,T3,n)-S(CO,T3,n); a0=S(ADP,PW,n); r0=(S(NET,PW,n)-S(CO,PW,n))/a0 if a0>3000 else None
    k,k0=S(CK,T3,n),S(CK,PW,n); u,u0=S(UN,T3,n),S(UN,PW,n)
    Q.append((gp-a*r0 if r0 is not None else None,n,a,gp,r0,a/k if k else 0,a0/k0 if k0 else None,100*u/k if k else 0,100*u0/k0 if k0 else None))
for q in sorted(Q,key=lambda q:(q[0] is None,q[0] or 0)):
    f=lambda v,s: '—' if v is None else format(v,s)
    P(f"  {q[1]}: {q[3]/q[2]:.2f} ← {f(q[4],'.2f')}｜{q[3]-q[2]:+,.0f}｜{f(q[0],'+,.0f')}｜{q[5]:.0f} ← {f(q[6],'.0f')}円｜{q[7]:.1f} ← {f(q[8],'.1f')}個")
stop={'電動スピンスクラバー','ホットビューラー','伸縮式2WAY洗車モップ'}
a=sum(S(ADP,T3,n) for n in stop); gp=sum(S(NET,T3,n)-S(CO,T3,n) for n in stop)
P(f"⑤ 止めた試し3本: 広告費 {a:,.0f}・粗利 {gp:,.0f}・利益 {gp-a:+,.0f} → 除いた3日の倍率 {(y['gp']-gp)/(y['ad']-a):.2f}（込み {y['r']:.2f}）")
P(f"3日の利益 {y['gp']-y['ad']:+,.0f}・今日 {t['gp']-t['ad']:+,.0f}")
open('ratio3_1223.txt','w',encoding='utf-8').write('\n'.join(out)+'\n'); print('\n'.join(out))
