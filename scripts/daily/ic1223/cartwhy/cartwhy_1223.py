# -*- coding: utf-8 -*-
# 12/23 ユーザー「カートが減った理由を深く内部外部で調べて原因を特定して／土日はカート率高かったから消費性向では」
import json, datetime as D, math, collections
R=lambda f:json.load(open(f))['data']
HOL={'2026-10-12','2026-11-03','2026-11-23'}; OUT={'2026-12-14'}
def kind(d):
    x=D.date.fromisoformat(d); return 'E' if x.weekday()>=5 or d in HOL else 'W'
def wk(d):
    x=D.date.fromisoformat(d); return str(x-D.timedelta(days=x.weekday()))[5:]
out=[]
def P(*a):
    s=' '.join(str(i) for i in a); out.append(s); print(s)
def z(a,n,b,m):
    p=(a+b)/(n+m); return (a/n-b/m)/math.sqrt(p*(1-p)*(1/n+1/m))
daily=R('shop_daily_raw.json')
T={r['day']:[int(r['sessions']),int(r['sessions_with_cart_additions']),int(r['sessions_that_reached_checkout']),int(r['sessions_that_completed_checkout'])] for r in daily['tot']['tableData']['rows']}
P('■ 1. 週ごと: カートに入れる割合 平日 ｜ 土日祝（来訪・カート）／来た100人の購入 平日｜土日祝（12/14 は Meta の障害で除く）')
W=collections.defaultdict(lambda:{'W':[0]*4,'E':[0]*4})
for d,v in T.items():
    if d in OUT or d=='2026-12-23': continue
    for i in range(4): W[wk(d)][kind(d)][i]+=v[i]
for w in sorted(W):
    a,b=W[w]['W'],W[w]['E']
    P(w, f"{a[1]/a[0]:.2%}（{a[0]}・{a[1]}）", '｜', f"{b[1]/b[0]:.2%}（{b[0]}・{b[1]}）" if b[0] else '—', '／', f"{a[3]/a[0]:.2%}", '｜', f"{b[3]/b[0]:.2%}" if b[0] else '—', f"差 {(b[1]/b[0])/(a[1]/a[0]):.2f}倍" if b[0] else '')
def S(days,src=T):
    s=[0]*4
    for d in days:
        for i in range(4): s[i]+=src[d][i]
    return s
rng=lambda a,b,k:[d for d in sorted(T) if a<=d<=b and d not in OUT and kind(d)==k]
P('\n■ 2. 期間ごと')
per=[('10/05〜11/29','2026-10-05','2026-11-29'),('11/30〜12/11','2026-11-30','2026-12-13'),('12/15〜12/22','2026-12-15','2026-12-22')]
base={}
for n,a,b in per:
    w,e=S(rng(a,b,'W')),S(rng(a,b,'E')); base[n]=(w,e)
    P(n,'平日',f"{w[1]/w[0]:.2%}（{w[0]}・{w[1]}）",'土日祝',f"{e[1]/e[0]:.2%}（{e[0]}・{e[1]}）",f"土日÷平日 ×{(e[1]/e[0])/(w[1]/w[0]):.2f}（z {z(e[1],e[0],w[1],w[0]):+.1f}）")
w0,e0=base['11/30〜12/11']; w1,e1=base['12/15〜12/22']; wl,el=base['10/05〜11/29']
P('平日 11/30〜12/11 → 12/15〜22: z',f"{z(w1[1],w1[0],w0[1],w0[0]):+.1f}",'見込み',round(w1[0]*w0[1]/w0[0]),'→',w1[1])
P('平日 10/05〜11/29 → 12/15〜22: z',f"{z(w1[1],w1[0],wl[1],wl[0]):+.1f}",'見込み',round(w1[0]*wl[1]/wl[0]),'→',w1[1])
P('土日 11/30〜12/13 → 12/19〜20: z',f"{z(e1[1],e1[0],e0[1],e0[0]):+.1f}",'見込み',round(e1[0]*e0[1]/e0[0]),'→',e1[1])
# week-level spread of weekday cart
r=[W[w]['W'][1]/W[w]['W'][0] for w in sorted(W) if w<'12-14']; m=sum(r)/len(r); sd=math.sqrt(sum((x-m)**2 for x in r)/(len(r)-1))
P('平日の週ごと（10/05〜12/07 の10週）平均',f"{m:.2%}",'ばらつき',f"±{sd:.2%}",'最小',f"{min(r):.2%}")
P('カートのあと買う割合 平日:',' '.join(f"{n} {base[n][0][3]/base[n][0][1]:.0%}" for n,_,_ in per),'土日:',' '.join(f"{n} {base[n][1][3]/base[n][1][1]:.0%}" for n,_,_ in per))
# pages
pg=R('shop_pages_1116_1223_raw.json'); PG=collections.defaultdict(lambda:collections.defaultdict(lambda:[0,0,0]))
names={'washable-reusable-fuzz':'ナノガラス脱毛パッド','nano-fine-fiber-defog':'伸縮ガラスクリーナー','vacuum-adsorption-car':'W固定スマホ車載ホルダー','car-phone-holder':'360°マルチクリップ車載スマホホルダー','soft-silicone-car-squeegee':'ワイド水切りワイパー','car-day-and-night':'2WAY防眩サンバイザー','anti-freeze-glass-oil':'油膜除去＆撥水ガラスクリーナー','solar-powered':'ソーラー充電式トランクセンサーライト','long-handle-telesc':'電動スピンスクラバー','cross-border-kimjeong':'ホットビューラー'}
def nm(p):
    if p in('/',None): return 'トップページ'
    for k,v in names.items():
        if k in p: return v
    return p.split('/')[-1][:46] if p.startswith('/products/') else ('ブログ' if '/blogs/' in p else 'ほか '+p[:20])
for k in ('p1','p2','p3'):
    for r_ in pg[k]['tableData']['rows']:
        x=PG[nm(r_['landing_page_path'])][r_['day']]
        for i,c in enumerate(('sessions','sessions_with_cart_additions','sessions_that_completed_checkout')): x[i]+=int(r_[c])
def PS(p,days):
    s=[0,0,0]
    for d in days:
        if d in PG[p]:
            for i in range(3): s[i]+=PG[p][d][i]
    return s
def decomp(A,B,label):
    a={p:PS(p,A) for p in PG}; b={p:PS(p,B) for p in PG}
    na=sum(v[0] for v in a.values()); nb=sum(v[0] for v in b.values()); ca=sum(v[1] for v in a.values()); cb=sum(v[1] for v in b.values())
    ra,rb=ca/na,cb/nb
    # 見込み: B の来訪 × A のページの割合（A で60来訪未満のページは A の全体の割合）
    exp={p:b[p][0]*((a[p][1]/a[p][0]) if a[p][0]>=60 else ra) for p in b}
    e=sum(exp.values()); 
    P(f"{label}: {ra:.2%} → {rb:.2%}（差 {rb-ra:+.2%}）＝ 来た人の行き先が変わった分 {e/nb-ra:+.2%} ＋ 同じページの中 {(cb-e)/nb:+.2%}｜カート 見込み（同じページの割合）{e:.0f} → {cb}（z {(cb-e)/math.sqrt(e*(1-ra)):+.1f}）")
    return a,b,exp
P('\n■ 3. 平日: 着いたページで分ける')
A=rng('2026-11-30','2026-12-11','W'); B=rng('2026-12-15','2026-12-22','W'); A2=rng('2026-11-16','2026-12-11','W')
a,b,exp=decomp(A,B,'平日 11/30〜12/11 → 12/15〜22')
decomp(A2,B,'平日 11/16〜12/11 → 12/15〜22')
EA=rng('2026-11-28','2026-12-13','E'); EB=rng('2026-12-19','2026-12-20','E')
ea,eb,eexp=decomp(EA,EB,'土日 11/28〜12/13 → 12/19〜20')
P('\n ページごと（平日・B の来訪が多い順）: 来訪 A→B｜カートの割合 A→B｜見込み→実際（差）｜土日 A→B')
for p in sorted(b,key=lambda p:-b[p][0])[:22]:
    f=lambda v:f"{v[1]/v[0]:.1%}" if v[0] else '—'
    P(' ',p,f"{a[p][0]}→{b[p][0]}｜{f(a[p])}→{f(b[p])}｜{exp[p]:.1f}→{b[p][1]}（{b[p][1]-exp[p]:+.1f}）｜土日 {f(ea[p])}({ea[p][0]})→{f(eb[p])}({eb[p][0]})")
P(' 残りのページ 差の合計',f"{sum(b[p][1]-exp[p] for p in sorted(b,key=lambda p:-b[p][0])[22:]):+.1f}")
# 直近2平日
decomp(A,['2026-12-21','2026-12-22'],'平日 11/30〜12/11 → 12/21・22')
open('cartwhy_1223.txt','w',encoding='utf-8').write('\n'.join(out)+'\n')
