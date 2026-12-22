# -*- coding: utf-8 -*-
# 12/22: ①平日の利益が減った中身（11/09〜20 の平日 → 12/15〜22 の平日） ②今日の途中の損益 ③週末 → 昨日・今日の差の中身 ④土日に寄せる案の大きさ ⑤iPhone のページごとの違いは偶然か
import json, math, io, contextlib, random
src=open('weekday_1222.py',encoding='utf-8').read(); g={}
with contextlib.redirect_stdout(io.StringIO()): exec(src[:src.index("open('weekday_1222.txt'")],g)
agg,AD,NET,CO,SES,ORD,off,d_,wk=[g[k] for k in ('agg','AD','NET','CO','SES','ORD','off','d_','wk')]
out=[]
def p(*x): s=' '.join(map(str,x)); out.append(s); print(s)
# 今日（途中）
T=json.load(open('shop_root_raw.json'))['data']['td']['tableData']['rows']; COST=g['g']['COST']
C={'4-in-1マルチクリーナー':None,'油膜除去＆撥水ガラスクリーナー':877,'ソーラー充電式トランクセンサーライト':1214,'ナノガラス脱毛パッド':752,'スマートノーズEMS美顔器':2453,'ワイド水切りワイパー':None,'クリアビューレインガードフィルム':None,'伸縮ガラスクリーナー':None,'ホットビューラー':961,'快適マジックインソール':None,'車用フロントガラス凍結防止カバー':1499,'クリア仕上げガラスクロス':717}
co=0
for r in T:
    n=int(r['net_items_sold'] or 0); t=r['product_title'] or ''
    if not n or 'VIP' in t: continue
    k=[x for x in C if x in t]; assert len(k)==1,t
    c=C[k[0]] or COST[k[0]]; c=c if isinstance(c,(int,float)) else c[-1][1]; co+=n*c
net=192180-9160; ad=0
import os
m=open('meta_root_1222.txt',encoding='utf-8').read().splitlines()
for l in m:
    if l.startswith('2026-12-22'): ad+=int(float(l.split(',')[2]))
ses,ordn=1301,31
p('■ ① 今日（22:35 ごろまで・広告費は1時間ほど遅れて入る）',f"注文 {ordn}・売上 {net:,}・原価 {co:,.0f}・広告費 {ad:,}・利益 {net-co-ad:+,.0f}・倍率 {(net-co)/ad:.2f}・来訪 {ses:,}・1人 {ad/ses:.0f}円・買う {ordn/ses:.2%}・1注文の粗利 {(net-co)/ordn:,.0f}")
def dec(A,B,lab):
    # 利益 = 人数 × (買う割合×1注文の粗利 − 1人の値段)。順番の影響を消すため、入れ替え方を平均（4要素のシャープレイ）
    import itertools
    K=['ses','cvr','gpo','cost']; f=lambda v: v['ses']*(v['cvr']*v['gpo']-v['cost']); R=dict.fromkeys(K,0); P=list(itertools.permutations(K))
    for q in P:
        v={k:A[k] for k in K}
        for k in q: a=f(v); v[k]=B[k]; R[k]+=(f(v)-a)/len(P)
    p(f"{lab}: 利益/日 {f(A):,.0f} → {f(B):,.0f}（{f(B)-f(A):+,.0f}）＝ 人数 {R['ses']:+,.0f}〔{A['ses']:,.0f}→{B['ses']:,.0f}人〕・1人呼ぶ値段 {R['cost']:+,.0f}〔{A['cost']:.0f}→{B['cost']:.0f}円〕・買う割合 {R['cvr']:+,.0f}〔{A['cvr']:.2%}→{B['cvr']:.2%}〕・1注文の粗利 {R['gpo']:+,.0f}〔{A['gpo']:,.0f}→{B['gpo']:,.0f}円〕")
days=[d for w in wk.values() for k in (0,1) for d in w[k]]
R_=lambda a,b,k: agg([d for d in days if a<=d<=b and off(d)==k])
today=dict(ses=ses,cvr=ordn/ses,gpo=(net-co)/ordn,cost=ad/ses)
p(''); p('■ ② 中身の分け方')
dec(R_('2026-12-19','2026-12-20',True),agg(['2026-12-21']),'先週末 → 昨日')
dec(R_('2026-12-19','2026-12-20',True),today,'先週末 → 今日（途中）')
dec(R_('2026-12-15','2026-12-18',False),agg(['2026-12-21']),'先週の平日 → 昨日')
dec(R_('2026-12-15','2026-12-18',False),today,'先週の平日 → 今日（途中）')
dec(R_('2026-11-09','2026-11-20',False),R_('2026-12-07','2026-12-21',False),'11/09〜20 の平日 → 12/07〜21 の平日')
dec(R_('2026-11-07','2026-11-23',True),R_('2026-12-05','2026-12-20',True),'11/07〜23 の土日祝 → 12/05〜20 の土日祝')
p(''); p('■ ③ 平日と土日祝（12/05〜12/21・12/14 除く）')
for k,l in ((False,'平日'),(True,'土日')):
    a=R_('2026-12-05','2026-12-21',k); p(f"  {l} {a['n']}日: 利益 {a['prof']:,.0f}/日・倍率 {a['mer']:.2f}・広告費 {a['ad']:,.0f}・1人 {a['cost']:.0f}円・買う {a['cvr']:.2%}・注文 {a['ord']:.1f}")
# 週末に広告費を多く使った週は、週末の倍率が落ちるか
p(''); p('■ ④ 土日の広告費を増やすと倍率は落ちるか（週ごと: 土日祝の広告費÷平日の広告費 と 倍率の比）')
X=[]
for w,x in wk.items():
    if x[0] and x[1]:
        A,B=agg(x[0]),agg(x[1]); X.append((B['ad']/A['ad'],B['mer']/A['mer'],w))
X.sort(); n=len(X); mx=sum(a for a,_,_ in X)/n; my=sum(b for _,b,_ in X)/n
r=sum((a-mx)*(b-my) for a,b,_ in X)/math.sqrt(sum((a-mx)**2 for a,_,_ in X)*sum((b-my)**2 for _,b,_ in X))
h=n//2; p(f"  {n}週・相関 {r:+.2f}｜土日の広告費が少なめの {h}週（÷平日 平均 ×{sum(a for a,_,_ in X[:h])/h:.2f}）倍率の比 ×{sum(b for _,b,_ in X[:h])/h:.2f}・多めの {n-h}週（×{sum(a for a,_,_ in X[h:])/(n-h):.2f}）×{sum(b for _,b,_ in X[h:])/(n-h):.2f}・いちばん多かった週 {[(w[5:],round(a,2),round(b,2)) for a,b,w in X[-5:]]}")
a,b=R_('2026-12-05','2026-12-21',False),R_('2026-12-05','2026-12-21',True)
base=143500
for up,dn in ((1.2,.92),(1.4,.84),(1.2,1.0)):
    e=lambda x,m: base*x*(m-1)
    now=5*e(1,a['mer'])+2*e(1,b['mer'])
    for keep,l in ((1.0,'増やした分も同じ倍率'),(.5,'増やした分の儲けは半分')):
        nw=5*(base*min(dn,1)*(a['mer']-1))+2*(base*(b['mer']-1)+base*(up-1)*((b['mer']-1)*keep))
        p(f"  土日 ×{up}・平日 ×{dn}（週の合計 {base*(2*up+5*dn):,.0f}円・今 {base*7:,.0f}円）: 1日あたり {(nw-now)/7:+,.0f}円（{l}）")
# 毎日版で上げた・下げた日の曜日
p(''); p('■ ⑤ iPhone のページごとの差は「全部のページが同じだけ下がった」で説明できるか')
PG=[('ナノガラス脱毛パッド',12.9,10,25.7,21),('そのほか',6.8,1,14.0,6),('スマートノーズ',5.0,2,10.2,6),('W固定',6.4,6,12.6,11),('ガラスクリーナー',8.2,2,12.8,7),('ソーラー',3.7,4,6.8,9),('ワイパー',7.0,2,11.0,8),('4-in-1',2.9,3,7.0,9),('油膜',6.9,7,10.9,8),('レインガード',4.5,1,6.2,2),('インソール',1.6,2,3.9,6),('ドアポケット',2.9,1,4.0,1)]
random.seed(7)
def pois(m):
    L=math.exp(-m);k=0;q=random.random()
    while q>L: k+=1; q*=random.random()
    return k
for i,l in ((1,'購入'),(3,'カート')):
    E=[x[i] for x in PG]; O=[x[i+1] for x in PG]; f=sum(O)/sum(E)
    chi=lambda o,e: sum((a-b)**2/b for a,b in zip(o,e))
    e=[x*f for x in E]; c0=chi(O,e); c=0
    for _ in range(4000):
        o=[pois(x) for x in e]; s=sum(o)/sum(E); c+=chi(o,[x*s for x in E])>=c0 if s else 0
    p(f"  {l}: 全体 ×{f:.2f}・ばらつき {c0:.1f}・同じだけ下がったとしてこれ以上ばらつく確率 {c/4000:.0%}")
open('money_1222.txt','w',encoding='utf-8').write('\n'.join(out)+'\n')
