# -*- coding: utf-8 -*-
# 12/22: 昨日・今日を「平日どうし」で比べ直す。iPhone の少なさが故障かどうかを、同じ iPhone のページごとと、平日どうしで確かめる
import json, math, collections, datetime, random
D='/home/user/LOOana/scripts/daily/ic1222/'; S=json.load(open(D+'two2/shop_os_raw.json',encoding='utf-8'))
S=S.get('data',S)
rows=lambda v: v if isinstance(v,list) else v['tableData']['rows']
HOL={'2026-11-23'}; BAD={'2026-12-14'}
off=lambda d: datetime.date.fromisoformat(d).weekday()>=5 or d in HOL
le=lambda k,m: sum(math.exp(-m+i*math.log(m)-math.lgamma(i+1)) for i in range(int(k)+1)) if m>0 else 1
out=[]
def p(*x): s=' '.join(map(str,x)); out.append(s); print(s)
def daily(v):
    T=collections.defaultdict(lambda:[0,0,0])
    for r in rows(v):
        for i,k in enumerate(('sessions','sessions_with_cart_additions','sessions_that_completed_checkout')): T[r['day'][:10]][i]+=int(r[k])
    return T
B={'iPhone':daily(S['io']),'Android':daily(S['an'])}
print({k:(min(v),max(v)) for k,v in B.items()})
p('■ ① iPhone・Android を 平日と土日祝に分ける（11/20〜12/20・12/14 除く・来た100人の購入・カート）')
for n,T in B.items():
    for lab,f in (('平日',lambda d: not off(d)),('土日祝',off)):
        ds=[d for d in T if d<='2026-12-20' and d not in BAD and f(d)]; b=[sum(T[d][i] for d in ds) for i in range(3)]
        t=f"  {n} {lab} {len(ds)}日: 購入 {b[2]/b[0]:.2%}・カート {b[1]/b[0]:.2%}（{b[0]:,}人）"
        if lab=='平日':
            for dd in (['2026-12-21'],['2026-12-22'],['2026-12-21','2026-12-22']):
                z=[sum(T[d][i] for d in dd) for i in range(3)]; e=z[0]*b[2]/b[0]; ec=z[0]*b[1]/b[0]
                t+=f"｜{'+'.join(x[5:] for x in dd)} 購入 見込み {e:.1f}→{z[2]}（以下 {le(z[2],e):.1%}）・カート {ec:.1f}→{z[1]}（以下 {le(z[1],ec):.1%}）"
            ww=[(q,sum(T[x][2] for x in q)/sum(T[x][0] for x in q)) for q in zip(sorted(ds),sorted(ds)[1:]) if (datetime.date.fromisoformat(q[1])-datetime.date.fromisoformat(q[0])).days==1]
            r=z[2]/z[0]; t+=f"｜続く平日2日の窓 {len(ww)}個でこれより低い {sum(a<r for _,a in ww)}（低い順 {'・'.join(q[0][5:]+'〜 '+format(a,'.2%') for q,a in sorted(ww,key=lambda x:x[1])[:3])}）"
        p(t)
# ② 同じ iPhone のページごと
g={}; src=open(D+'byprod/byprod_1222.py',encoding='utf-8').read(); i=src.index("N={"); exec(src[i:src.index('\n',i)],g); N=g['N']
nm=lambda s: N.get((s or '').replace('/products/',''),'ホットビューラー' if 'eyelash' in (s or '') else 'そのほか')
P=collections.defaultdict(lambda:[[0]*3,[0]*3])
for r in rows(S['pg']):
    d=r['day'][:10]
    if d in BAD: continue
    x=P[nm(r['landing_page_path'])][d>='2026-12-21']
    for j,k in enumerate(('sessions','sessions_with_cart_additions','sessions_that_completed_checkout')): x[j]+=int(r[k])
p(''); p('■ ② iPhone の人を、着いた商品ページで分ける（12/10〜20 → 12/21＋22）。同じ iPhone・同じボタンなのに商品で違うか')
ok=[];ng=[]
for n,(a,b) in sorted(P.items(),key=lambda x:-x[1][1][0]):
    if a[0]<60 or b[0]<40: continue
    e=b[0]*a[2]/a[0]; ec=b[0]*a[1]/a[0]; (ok if b[2]>=e*0.75 else ng).append((n,b[0],ec,b[1],e,b[2]))
    p(f"  {n}: {b[0]}人・カート {ec:.1f}→{b[1]}・購入 {e:.1f}→{b[2]}")
for lab,L in (('見込みの75%以上のページ',ok),('75%未満のページ',ng)):
    p(f"  {lab}: {'・'.join(x[0] for x in L)} ＝ {sum(x[1] for x in L)}人・カート {sum(x[2] for x in L):.1f}→{sum(x[3] for x in L)}・購入 {sum(x[4] for x in L):.1f}→{sum(x[5] for x in L)}")
# ③ たくさんの分け方で見たときに「いちばん目立つ1つ」がどれだけ目立つか（作り直し）
random.seed(1222)
def pois(m):
    L=math.exp(-m);k=0;q=random.random()
    while q>L: k+=1; q*=random.random()
    return k
ver=json.load(open(D+'two2/shop_ios_raw.json',encoding='utf-8')); ver=ver.get('data',ver)
p(''); p('■ ③ 本当は何も起きていないのに、「どれかの分け方で 0.14% 以下」が出る割合（2,000回の作り直し）')
# 区分: OS(iPhone 65%/Android 18%/ほか) × iOS27(70%) × Instagram(80%) × 5地域 × 12ページ × 2日 を、購入の合計 83.7 件で割り振る
W=[]; import itertools
for os_,w1 in (('i',.78),('a',.19),('x',.03)):
    for v,w2 in ((27,.69),(26,.31)):
        for app,w3 in (('ig',.69),('fb',.08),('no',.23)):
            for rg,w4 in enumerate((.33,.2,.2,.15,.12)):
                for pg,w5 in enumerate((.25,.13,.12,.1,.1,.08,.06,.05,.04,.03,.02,.02)):
                    W.append(((os_,v,app,rg,pg),w1*w2*w3*w4*w5))
cuts=[lambda k:(k[0],),lambda k:(k[0],k[1]),lambda k:(k[0],k[2]),lambda k:(k[0],k[1],k[2]),lambda k:('p',k[4]),lambda k:('r',k[3]),lambda k:('ap',k[2]),lambda k:('ip',k[0],k[4])]
hit=hit2=0; M=2000; keys=[w for w,_ in W]; ws=[x for _,x in W]
exp=[collections.defaultdict(float) for _ in cuts]
for k,x in W:
    for i,c in enumerate(cuts): exp[i][c(k)]+=x*83.7
for _ in range(M):
    n=pois(83.7); ob=[collections.Counter() for _ in cuts]
    for k in random.choices(keys,ws,k=n):
        for i,c in enumerate(cuts): ob[i][c(k)]+=1
    m=min(le(ob[i][k],e) for i in range(len(cuts)) for k,e in exp[i].items() if e>=5)
    hit+=m<=.0014; hit2+=m<=.01
p(f"  0.14% 以下 {hit/M:.1%}・1% 以下 {hit2/M:.1%}（見込み5件以上の区分 {sum(1 for i in range(len(cuts)) for e in exp[i].values() if e>=5)}個で見た場合）")
open('root_1222.txt','w',encoding='utf-8').write('\n'.join(out)+'\n')
