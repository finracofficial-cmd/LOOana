# -*- coding: utf-8 -*-
"""12/23 11時台 ユーザー「カート率が高い商品はcvrたかいの？カート率を高める為には？」 11/01〜12/22・広告から来た人・広告1本ずつと商品ごと"""
import json,csv,collections,math,re
R='/home/user/LOOana/'; D=json.load(open('shop_ad_cart_raw.json'))['data']; out=[]; P=out.append
AL={'52575817432012':'52550574687012','52575817434812':'52550574687012','52594100228212':'52594099333012','52592442991012':'52592441998612','Facebook_UA':None}
A={}
for r in csv.DictReader(open(R+'data/daily/daily_ad_video.csv')):
    if r['date']>='2026-11-01':
        x=A.setdefault(r['ad_id'],dict(c=r['campaign'],s=r['adset'],a=r['ad'],cost=0,imp=0,clk=0,v=0)); x['cost']+=float(r['cost']); x['imp']+=int(r['imp'] or 0); x['clk']+=int(r['link_clicks'] or 0); x['v']+=int(r['video_3s'] or 0)
S=collections.defaultdict(lambda:[0,0,0])
for r in D['a']['tableData']['rows']:
    u=r['utm_content']; k=AL.get(u,u) 
    if r['utm_campaign']=='6966272711008': k='6966272711208'
    if not k: continue
    for i,f in enumerate(('sessions','sessions_with_cart_additions','sessions_that_completed_checkout')): S[k][i]+=int(r[f])
def rank(v):
    s=sorted(range(len(v)),key=lambda i:v[i]); q=[0]*len(v)
    for i,j in enumerate(s): q[j]=i
    return q
def cor(x,y):
    x,y=rank(x),rank(y); n=len(x); mx=sum(x)/n; my=sum(y)/n
    return sum((a-mx)*(b-my) for a,b in zip(x,y))/math.sqrt(sum((a-mx)**2 for a in x)*sum((b-my)**2 for b in y))
L=[(k,A[k],S[k]) for k in S if k in A and S[k][0]>=200]
P(f'① 広告1本ずつ（来た人200人以上・{len(L)}本）: 来た人｜カート率｜カートのあと買った｜CVR｜1人呼ぶ値段｜見た人が押す')
for k,a,s in sorted(L,key=lambda q:-q[2][1]/q[2][0]): P(f"  {a['s']} {a['a']}: {s[0]:,}｜{s[1]/s[0]:.1%}｜{s[2]/s[1]:.0%}｜{s[2]/s[0]:.2%}｜{a['cost']/a['clk']:.0f}円｜{a['clk']/a['v']:.1%}")
ca=[s[1]/s[0] for _,_,s in L]; cv=[s[2]/s[0] for _,_,s in L]; af=[s[2]/s[1] for _,_,s in L]; pr=[a['cost']/a['clk'] for _,a,_ in L]
nv=[i for i,(k,a,s) in enumerate(L) if a['c']!='カタログ全部（テスト）']; ps=[L[i][1]['clk']/L[i][1]['v'] for i in nv]; ct=[a['clk']/a['imp'] for _,a,_ in L]
P(f"  順位の相関: カート率↔CVR {cor(ca,cv):+.2f}・カートのあと↔CVR {cor(af,cv):+.2f}・カート率↔カートのあと {cor(ca,af):+.2f}・カート率↔1人呼ぶ値段 {cor(ca,pr):+.2f}・CVR↔1人呼ぶ値段 {cor(cv,pr):+.2f}・カート率↔見た人が押す {cor([ca[i] for i in nv],ps):+.2f}・カート率↔クリック率 {cor(ca,ct):+.2f}")
h=len(L)//2; o=sorted(L,key=lambda q:q[2][1]/q[2][0]); 
for lb,g in (('カート率の低い半分',o[:h]),('高い半分',o[h:])):
    n,c,b=(sum(q[2][i] for q in g) for i in range(3)); co=sum(q[1]['cost'] for q in g); cl=sum(q[1]['clk'] for q in g)
    P(f"  {lb}（{len(g)}本）: カート {c/n:.2%}・カートのあと {b/c:.0%}・CVR {b/n:.2%}・1人 {co/cl:.0f}円・1件売る広告費 {co/b:,.0f}円")
P('② 同じ商品・ちがう広告（動画）')
def z(p,q): 
    a=p[1]/p[0]; b=q[1]/q[0]; m=(p[1]+q[1])/(p[0]+q[0]); return (a-b)/math.sqrt(m*(1-m)*(1/p[0]+1/q[0]))
for x,y in (('52591064841012','6982375685008'),('52585526941412','52583270619612'),('52565416390412','52574893796212'),('52585388328012','52581799551612'),('52550574687012','52576417698612'),('52583245258812','52554797283212')):
    p,q=S[x],S[y]; a,b=A[x],A[y]
    P(f"  {a['s']} {a['a']} {p[1]/p[0]:.1%}・CVR {p[2]/p[0]:.2%}・{a['cost']/a['clk']:.0f}円 ↔ {b['s']} {b['a']} {q[1]/q[0]:.1%}・{q[2]/q[0]:.2%}・{b['cost']/b['clk']:.0f}円（カート率の差 z {z(p,q):+.1f}）｜1件売る広告費 {a['cost']/p[2]:,.0f} ↔ {b['cost']/q[2]:,.0f}円")
P('③ 1件売る広告費と、カート率・CVR・1人呼ぶ値段の順位の相関')
cp=[a['cost']/s[2] for _,a,s in L]; P(f"  カート率 {cor(ca,cp):+.2f}・カートのあと {cor(af,cp):+.2f}・CVR {cor(cv,cp):+.2f}・1人呼ぶ値段 {cor(pr,cp):+.2f}")
open('cartcvr_1223.txt','w',encoding='utf-8').write('\n'.join(out)+'\n'); print('\n'.join(out))
