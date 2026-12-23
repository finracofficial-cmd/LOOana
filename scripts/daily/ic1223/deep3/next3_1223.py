# -*- coding: utf-8 -*-
"""12/23 「どうなる」: 悪い3日のあと、店と商品はどうなったか（7/17〜12/22）＋ ④の比べる元を平日だけにした確かめ ＋ いまの日予算での利益"""
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): exec(open('deep3_1223.py',encoding='utf-8').read())
out.clear()
import statistics as st
# 1) 比べる元を平日だけに
BW=[d for d in BD if not wk(d)]
P(f'① 比べる元を平日だけ（12/07〜18・{len(BW)}日）にしても同じか')
for lb,gs in (('車まわり＋カタログ＋インソールの7本',OLD),('美容の2本',['ナノガラス脱毛パッド','スマートノーズEMS美顔器']),('4-in-1マルチクリーナー',['4-in-1マルチクリーナー'])):
    n=c_=o_=ec=eo=0
    for x in gs:
        a=sm(T3,x); b=sm(BW,x); n+=a[0]; c_+=a[1]; o_+=a[2]; ec+=a[0]*b[1]/b[0]; eo+=a[0]*b[2]/b[0]
    P(f"  {lb}: カート {ec:.1f} → {c_}（{le(c_,ec):.1%}）・買った {eo:.1f} → {o_}（{le(o_,eo):.1%}）")
for d in T3:
    n=c_=o_=ec=eo=0
    for x in OLD:
        a=sm([d],x); b=sm(BW,x); n+=a[0]; c_+=a[1]; o_+=a[2]; ec+=a[0]*b[1]/b[0]; eo+=a[0]*b[2]/b[0]
    P(f"    7本の {d[5:]}: 来た {n}・カート {ec:.1f} → {c_}・買った {eo:.1f} → {o_}（{le(o_,eo):.0%}）")
# 7本の3日のお金
x=[tot(T3,n) for n in OLD]; P(f"  7本の3日: 広告費 {sum(i[2] for i in x):,.0f}・粗利 {sum(i[0]-i[1] for i in x):,.0f}（カタログ全部（テスト）から売れた分は各商品に入る）・利益 {sum(i[3] for i in x):,.0f}")
rest=[n for (_,n,*_r) in L if n not in OLD]; y=[tot(T3,n) for n in rest]; P(f"  そのほか全部: 広告費 {sum(i[2] for i in y):,.0f}・利益 {sum(i[3] for i in y):,.0f}")
# 2) 店: 悪い3日のあと
DAYS=sorted({d for d,_ in ADP if '2026-07-17'<=d<='2026-12-22'}); DT={d:tot([d]) for d in DAYS}
r3=lambda i,k:(sum(DT[DAYS[j]][0]-DT[DAYS[j]][1] for j in range(i,i+k))/sum(DT[DAYS[j]][2] for j in range(i,i+k)))
md=lambda i: st.median([DT[d][0]/DT[d][2]*0+ (DT[d][0]-DT[d][1])/DT[d][2] for d in DAYS[max(0,i-14):i]])
P('② 店: 3日の倍率が、その前の14日の真ん中の 0.85倍以下だったとき（12/21〜22 を含む窓は除く・重なりは最初だけ）')
last=-9; X=[]
for i in range(14,len(DAYS)-10):
    q=r3(i,3)/md(i)
    if q<=0.85 and i-last>=3 and DAYS[i+2]<'2026-12-12':
        last=i; X.append((r3(i+3,3)/md(i),r3(i+3,7)/md(i))); P(f"  {DAYS[i][5:]}〜{DAYS[i+2][5:]}: {r3(i,3):.2f}（前14日 {md(i):.2f}・×{q:.2f}）→ 次の3日 {r3(i+3,3):.2f}（×{X[-1][0]:.2f}）・次の7日 {r3(i+3,7):.2f}（×{X[-1][1]:.2f}）")
if X: P(f"  {len(X)}回の平均: 次の3日 ×{st.mean(a for a,_ in X):.2f}・次の7日 ×{st.mean(b for _,b in X):.2f}・次の3日が前14日並み（0.95以上）に戻った {sum(a>=.95 for a,_ in X)}/{len(X)}")
i=DAYS.index('2026-12-20')+1; P(f"  いま: 12/21〜22 の倍率 {r3(i,2):.2f}・前14日の真ん中 {md(i):.2f}（×{r3(i,2)/md(i):.2f}）・12/23 途中を足すと {(370405)/343485:.2f}（×{370405/343485/md(i):.2f}）")
# 3) 商品: 3日とも・3日合計で 1.0 未満だったあと
P('③ 商品: 前の14日が 1.25 以上だった商品が、3日合計で 1.0 未満になったあと（広告費 1日3,000円以上・7/17〜12/12・同じ商品は7日あける）')
names2=sorted({n for _,n in ADP if 'カタログ' not in n})
def rr(n,ds):
    s,c,a,p=tot(ds,n); return ((s-c)/a if a else None),a,p
first={n:min(d for d,m in ADP if m==n and ADP[(d,m)]>0) for n in names2}
G=collections.defaultdict(list)
idx={d:i for i,d in enumerate(DAYS)}
Sm={}
for (d,n) in set(list(NET)+list(ADP)):
    if d in idx: Sm[(d,n)]=(NET.get((d,n),0)-CO.get((d,n),0),ADP.get((d,n),0))
def q(n,a,b):
    gp=ad=0
    for j in range(a,b):
        t=Sm.get((DAYS[j],n),(0,0)); gp+=t[0]; ad+=t[1]
    return gp,ad
for n in names2:
    last=collections.defaultdict(lambda:-99)
    for i in range(14,len(DAYS)-10):
        if DAYS[i+2]>'2026-12-12': break
        g0,a0=q(n,i-14,i); g1,a1=q(n,i,i+3); g2,a2=q(n,i+3,i+10)
        if a1<9000 or a0<30000 or a2<7000 or g0/a0<1.25: continue
        z=g1/a1; k='<1.0' if z<1.0 else ('1.0〜1.25' if z<1.25 else '1.25〜'); 
        if i-last[k]<7: continue
        last[k]=i; age='出して21日まで' if idx.get(first[n],0) and i-idx[first[n]]<=21 else '22日目から'
        G[(k,'全部')].append((g2,a2,g0/a0)); G[(k,age)].append((g2,a2,g0/a0))
for k in ('<1.0','1.0〜1.25','1.25〜'):
    for ag in ('全部','出して21日まで','22日目から'):
        v=G[(k,ag)]
        if v: P(f"  3日 {k}・{ag}: {len(v)}回 → 次の7日の倍率（合計） {sum(a for a,_,_ in v)/sum(b for _,b,_ in v):.2f}・1.25 以上に戻った {sum(a/b>=1.25 for a,b,_ in v)}/{len(v)}・1.0 未満 {sum(a/b<1 for a,b,_ in v)}/{len(v)}（前の14日の真ん中 {st.median(c for *_,c in v):.2f}）")
# 4) いまの日予算での利益
P('④ 日予算 122,500円を使い切ったときの1日の利益（目安）')
for lb,r in (('この3日のまま 1.08',1.08),('先週の平日並み 1.25',1.25),('7日 12/16〜22 並み 1.33',1.33),('1人呼ぶ値段が 95円まで下がる（7日 1.33×106/95）',1.33*106/95),('値段が 11/18〜24 並み 1.54',1.54)): P(f"  {lb}: {122500*(r-1):+,.0f}円/日")
open('next3_1223.txt','w',encoding='utf-8').write('\n'.join(out)+'\n'); print('\n'.join(out))
