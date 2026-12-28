# -*- coding: utf-8 -*-
"""12/28: ①12/26〜28 のカートの低さは行き先か同じ広告の中か ②1件売る広告費 ③利益の下がりの中身 ④前に落ちたときはどう戻ったか（商品の世代）"""
import csv,collections,datetime,json,math
R='/home/user/LOOana/'; D=R+'scripts/daily/ic1228/h08/'; out=[]; P=lambda s: out.append(s)
le=lambda k,m: sum(math.exp(-m+i*math.log(m)-math.lgamma(i+1)) for i in range(int(k)+1))
S=json.load(open(D+'shop_camp_0901_raw.json'))['data']
g=lambda k:{r['utm_campaign'] or 'なし':[int(r[c]) for c in ('sessions','sessions_with_cart_additions','sessions_that_completed_checkout')] for r in S[k]['tableData']['rows']}
A,B=g('a'),g('b'); ta=[sum(v[i] for v in A.values()) for i in range(3)]; tb=[sum(v[i] for v in B.values()) for i in range(3)]
P('■ 広告から来た人 12/08〜12/25 → 12/26〜12/28 9時')
P(f"カート {ta[1]/ta[0]:.2%} → {tb[1]/tb[0]:.2%}・CVR {ta[2]/ta[0]:.2%} → {tb[2]/tb[0]:.2%}（{tb[0]}人）")
ec=eb=0
for k,v in B.items():
    r=A.get(k); r=r if r and r[0]>=60 else ta
    ec+=v[0]*r[1]/r[0]; eb+=v[0]*r[2]/r[0]
P(f"同じ広告の前の割合なら カート {ec:.0f}・買った {eb:.0f} ↔ 実際 {tb[1]}（この数以下 {le(tb[1],ec):.2%}）・{tb[2]}（{le(tb[2],eb):.1%}）｜全体の割合のままなら {tb[0]*ta[1]/ta[0]:.0f}・{tb[0]*ta[2]/ta[0]:.0f}＝行き先が変わった分は {ec-tb[0]*ta[1]/ta[0]:+.0f}・{eb-tb[0]*ta[2]/ta[0]:+.0f}")
N={'6966272711008':'カタログ全部（テスト）','52550574686812':'W固定スマホ車載ホルダー','6982162094208':'ナノガラス脱毛パッド','52593610180412':'油膜除去＆撥水ガラスクリーナー','52593614043412':'ソーラー充電式トランクセンサーライト','52564932932612':'4-in-1マルチクリーナー','52583270619412':'ワイド水切りワイパー','52594661623612':'クリップ式ソーラーセンサーライト','52565416390612':'伸縮ガラスクリーナー','52587769765412':'クリアビューレインガードフィルム'}
for k,n in N.items(): a,b=A[k],B[k]; P(f"  {n}｜{a[1]/a[0]:.1%} → {b[1]/b[0]:.1%}（{b[0]}人）｜CVR {a[2]/a[0]:.1%} → {b[2]/b[0]:.1%}")
H=collections.defaultdict(lambda:[0,0,0])
for r in csv.DictReader(open(R+'data/daily/daily_sessions_hour.csv')):
    for i,c in enumerate(('visits','cart','buy')): H[r['date']][i]+=int(r[c])
ds=[d for d in sorted(H) if d<='2026-12-27']; w=[]
for i in range(1,len(ds)):
    v=[H[ds[i-1]][j]+H[ds[i]][j] for j in range(3)]; w.append((v[1]/v[0],v[2]/v[0],ds[i]))
x=w[-1]; P(f"2日ずつの窓 {len(w)}個（11/02〜）: 12/26〜27 カート {x[0]:.2%}＝低いほうから {sorted(q[0] for q in w).index(x[0])+1}番目・CVR {x[1]:.2%}＝{sorted(q[1] for q in w).index(x[1])+1}番目")
O={}
for r in csv.DictReader(open(R+'data/daily/daily_order_bands.csv')): O[r['date']]=int(r['orders'])
src=open(D+'long_1228.py').read(); src=src[src.index('NET='):src.index('k0=list')]; exec(src)
def per(a,b):
    ds=[d for d in O if a<=d<=b]; ad=sum(AD[d] for d in ds); gp=sum(NET[d]-CO[d] for d in ds); o=sum(O[d] for d in ds); c=sum(CL[d] for d in ds); n=len(ds)
    return dict(n=n,cpo=ad/o,gpo=gp/o,r=gp/ad,p=(gp-ad)/n,cpc=ad/c,cv=o/c,o=o/n,ad=ad/n)
P('■ 1件売る広告費と、1件の粗利')
for nm,a,b in (('9/21〜9/27','2026-09-21','2026-09-27'),('11/02〜11/08','2026-11-02','2026-11-08'),('12/01〜12/23','2026-12-01','2026-12-23'),('12/24〜12/25','2026-12-24','2026-12-25'),('12/26〜12/27','2026-12-26','2026-12-27')):
    q=per(a,b); P(f"{nm}｜1人 {q['cpc']:.0f}円｜押した人が買う {q['cv']:.2%}｜1件売る広告費 {q['cpo']:,.0f}｜1件の粗利 {q['gpo']:,.0f}｜倍率 {q['r']:.2f}｜利益/日 {q['p']:,.0f}｜注文/日 {q['o']:.0f}")
P('■ 利益の下がり（9/21〜27 → 12/21〜27）＝人数 ×（来た1人の粗利 − 1人の値段）')
def tri(a,b): ds=[(datetime.date.fromisoformat(a)+datetime.timedelta(i)).isoformat() for i in range(7)]; c=sum(CL[d] for d in ds); return c/7,sum(NET[d]-CO[d] for d in ds)/c,sum(AD[d] for d in ds)/c
c0,g0,p0=tri('2026-09-21',0); c1,g1,p1=tri('2026-12-21',0); m=(c0+c1)/2; e=((g0-p0)+(g1-p1))/2
P(f"押した人/日 {c0:,.0f} → {c1:,.0f}・1人の粗利 {g0:.0f} → {g1:.0f}・1人の値段 {p0:.0f} → {p1:.0f}｜利益 {c0*(g0-p0):,.0f} → {c1*(g1-p1):,.0f}｜人数の分 {(c1-c0)*e:,.0f}・1人の値段の分 {-(p1-p0)*m:,.0f}・1人の粗利の分 {(g1-g0)*m:,.0f}")
P('■ 商品の世代別の利益/日（はじめて広告費が出た月で分けた・6/29 より前は「6月まで」・カタログの広告費は入れていない）')
first={}
for n,x in SER.items():
    f=[d for d in sorted(x) if (x[d].get('ad') or 0)>=500]
    if f: first[n]=f[0]
co=lambda n: '6月まで' if n in first and first[n]<='2026-07-01' else (first[n][5:7]+'月' if n in first else '広告なし')
keys=['6月まで','07月','08月','09月','10月','11月','12月','広告なし']; P('週｜'+'｜'.join(keys))
d0=datetime.date(2026,7,20)
while d0<=datetime.date(2026,12,21):
    ds=[(d0+datetime.timedelta(i)).isoformat() for i in range(7)]; c=collections.Counter()
    for n,x in SER.items(): c[co(n)]+=sum((x[d].get('profit') or 0) for d in ds if d in x)/7
    P(d0.isoformat()[5:]+'｜'+'｜'.join(f"{c[k]:,.0f}" for k in keys)); d0+=datetime.timedelta(7)
def top(a,k=6):
    ds=[(datetime.date.fromisoformat(a)+datetime.timedelta(i)).isoformat() for i in range(7)]
    v=sorted(((sum((x[d].get('profit') or 0) for d in ds if d in x)/7,n) for n,x in SER.items()),reverse=True)[:k]; return '・'.join(f"{n} {p:,.0f}〔{co(n)}〕" for p,n in v)
for a in ('2026-08-17','2026-09-21','2026-11-02','2026-12-21'): P(f"{a[5:]}の週の上位: {top(a)}")
P('月ごとに はじめて広告を出した商品の数: '+'・'.join(f"{k} {sum(1 for n in first if co(n)==k)}本" for k in keys[:-1]))
open(D+'deep_1228.txt','w',encoding='utf-8').write('\n'.join(out)+'\n'); print('\n'.join(out))
