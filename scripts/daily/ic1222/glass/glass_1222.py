# -*- coding: utf-8 -*-
"""12/22 ユーザー「ガラスクリーナー失態の原因を深く分析して」
伸縮ガラスクリーナー（売価 3,980・原価 988）を 週ごと・日ごと・相手の中身で分ける。
利益 = 売上（値引後・商品全体）− 原価 − このキャンペーンの広告費（カタログ全部（テスト）の広告費は入れない）"""
import csv, json, collections, datetime as dt, math, re
R='/home/user/LOOana/'; COST=988; PRICE=3980
D=lambda s: dt.date.fromisoformat(s)
S=collections.defaultdict(lambda:[0.,0.])
for r in csv.DictReader(open(R+'data/daily/daily_sales.csv',encoding='utf-8')):
    if r['name']=='伸縮ガラスクリーナー': S[r['date']][0]+=float(r['gross']); S[r['date']][1]+=float(r['disc'])
A=collections.defaultdict(lambda:collections.defaultdict(lambda:[0.]*5)); ALL=collections.defaultdict(lambda:[0.]*5)
for r in csv.DictReader(open(R+'data/daily/daily_ad_video.csv',encoding='utf-8')):
    v=[float(r[k] or 0) for k in ('cost','imp','link_clicks','video_3s','purchases')]
    g=r['campaign']=='伸縮ガラスクリーナー'
    for i in range(5):
        if g: A[r['date']][r['adset']][i]+=v[i]
        else: ALL[r['date']][i]+=v[i]
sh=json.load(open('shop_glass_raw.json'))['data']; sh2=json.load(open('shop_glass2_raw.json'))['data']
LP={r['day']:r for r in sh['lp']['tableData']['rows']}; LPW={r['week']:r for r in sh2['lpw']['tableData']['rows']}; ALW={r['week']:r for r in sh2['allw']['tableData']['rows']}
out=[]; P=lambda s='':(out.append(s))
def agg(days):
    g=sum(S[d][0] for d in days); dc=sum(S[d][1] for d in days); u=g/PRICE
    c=[sum(A[d][a][i] for d in days for a in A[d]) for i in range(5)]
    o=[sum(ALL[d][i] for d in days) for i in range(5)]
    return dict(rev=g-dc,u=u,cogs=u*COST,c=c,o=o,gp=g-dc-u*COST)
P('# 伸縮ガラスクリーナー（売価 3,980・原価 988）。利益は商品全体の売上（印なし・カタログ経由も含む）− 原価 − このキャンペーンの広告費')
P('■ 週ごと（月〜日）: 広告費/日｜倍率｜利益/日｜1,000回見せる値段（ほかの広告）｜クリック率（ほかの広告）｜1人呼ぶ値段｜3秒まで見た・見た人が押す｜来た1人から残る粗利')
w=D('2026-09-07'); base=None; W=[]
while w<=D('2026-12-21'):
    days=[(w+dt.timedelta(i)).isoformat() for i in range(7) if (w+dt.timedelta(i))<=D('2026-12-21')]
    x=agg(days); c=x['c']; o=x['o']; n=len(days)
    row=dict(w=w,ratio=x['gp']/c[0],cpm=c[0]/c[1]*1000,ctr=c[2]/c[1],cpc=c[0]/c[2],gpc=x['gp']/c[2],prof=(x['gp']-c[0])/n,sp=c[0]/n,ocpm=o[0]/o[1]*1000,octr=o[2]/o[1])
    W.append(row)
    P(f"  {w:%m-%d}〜（{n}日） {row['sp']:>7,.0f}｜{row['ratio']:.2f}｜{row['prof']:+8,.0f}｜{row['cpm']:,.0f}円（{row['ocpm']:,.0f}）｜{row['ctr']:.2%}（{row['octr']:.2%}）｜{row['cpc']:.0f}円｜{c[3]/c[1]:.1%}・{c[2]/c[3]:.1%}｜{row['gpc']:.0f}円")
    w+=dt.timedelta(7)
P('■ ページに着いた人（週）: 来訪｜カート（割合）｜決済画面→購入｜来た100人の購入｜滞在（店全体の カート割合・来た100人の購入）')
for k in LPW:
    r=LPW[k]; s,c,co,b=[int(r[f]) for f in ('sessions','sessions_with_cart_additions','sessions_that_reached_checkout','sessions_that_completed_checkout')]
    q=ALW[k]; s2,c2,co2,b2=[int(q[f]) for f in ('sessions','sessions_with_cart_additions','sessions_that_reached_checkout','sessions_that_completed_checkout')]
    P(f"  {k[5:]} {s:>5}｜{c}（{c/s:.1%}）｜{b/co:.0%}｜{b/s*100:.2f}｜{float(r['average_session_duration']):.0f}秒（{c2/s2:.1%}・{b2/s2*100:.2f}）")
P('■ 日ごと（11/30〜12/21）: 広告費｜個数｜倍率｜利益｜1,000回見せる値段｜クリック率｜1人呼ぶ値段｜来訪・カート・決済画面・購入｜滞在')
d=D('2026-11-30')
while d<=D('2026-12-21'):
    k=d.isoformat(); x=agg([k]); c=x['c']; r=LP[k]
    P(f"  {k[5:]}（{'月火水木金土日'[d.weekday()]}） {c[0]:>7,.0f}｜{x['u']:>3.0f}｜{x['gp']/c[0]:.2f}｜{x['gp']-c[0]:+8,.0f}｜{c[0]/c[1]*1000:,.0f}｜{c[2]/c[1]:.2%}｜{c[0]/c[2]:.0f}円｜{r['sessions']}・{r['sessions_with_cart_additions']}・{r['sessions_that_reached_checkout']}・{r['sessions_that_completed_checkout']}｜{float(r['average_session_duration']):.0f}秒")
    d+=dt.timedelta(1)
# 倍率の下がりを4つに分ける
def dec(a,b,name):
    xa,xb=agg(a),agg(b); ca,cb=xa['c'],xb['c']
    f=lambda x,c:dict(cpm=c[0]/c[1],ctr=c[2]/c[1],gpc=x['gp']/c[2],r=x['gp']/c[0])
    A_,B_=f(xa,ca),f(xb,cb); L=math.log(B_['r']/A_['r'])
    P(f"  {name}: 倍率 {A_['r']:.2f} → {B_['r']:.2f}（×{B_['r']/A_['r']:.2f}）＝ 見せる値段 ×{B_['cpm']/A_['cpm']:.2f}（下がりの {-math.log(B_['cpm']/A_['cpm'])/L:.0%}）・押す割合 ×{B_['ctr']/A_['ctr']:.2f}（{math.log(B_['ctr']/A_['ctr'])/L:.0%}）・来た1人から残る粗利 ×{B_['gpc']/A_['gpc']:.2f}（{math.log(B_['gpc']/A_['gpc'])/L:.0%}）｜利益/日 {(xa['gp']-ca[0])/len(a):+,.0f} → {(xb['gp']-cb[0])/len(b):+,.0f}")
rng=lambda a,b:[(D(a)+dt.timedelta(i)).isoformat() for i in range((D(b)-D(a)).days+1)]
P('■ 倍率の下がりの中身')
dec(rng('2026-09-07','2026-10-04'),rng('2026-11-02','2026-11-22'),'9/7〜10/4 → 11/2〜11/22')
dec(rng('2026-11-02','2026-11-22'),rng('2026-12-08','2026-12-21'),'11/2〜11/22 → 12/8〜12/21')
dec(rng('2026-09-07','2026-10-04'),rng('2026-12-08','2026-12-21'),'9/7〜10/4 → 12/8〜12/21')
dec(rng('2026-12-10','2026-12-16'),rng('2026-12-17','2026-12-21'),'12/10〜12/16 → 12/17〜12/21')
good=[k for k in rng('2026-12-08','2026-12-21') if k[5:] not in('12-08','12-09','12-17','12-18','12-21')]; bad=['2026-12-08','2026-12-09','2026-12-17','2026-12-18','2026-12-21']
P('■ 12/8〜12/21 を「悪かった5日（12/8・9・17・18・21）」と「ほかの9日」に分ける（悪い日を後から選んでいる）')
for nm,ds in (('悪かった5日',bad),('ほかの9日',good)):
    x=agg(ds); c=x['c']; s,ca,co,b=[sum(int(LP[k][f]) for k in ds) for f in ('sessions','sessions_with_cart_additions','sessions_that_reached_checkout','sessions_that_completed_checkout')]
    P(f"  {nm}: 広告費 {c[0]:,.0f}・倍率 {x['gp']/c[0]:.2f}・利益 {x['gp']-c[0]:+,.0f}｜見せる値段 {c[0]/c[1]*1000:,.0f}・クリック率 {c[2]/c[1]:.2%}・1人 {c[0]/c[2]:.0f}円｜来訪 {s}・カート {ca}（{ca/s:.1%}）・決済画面→購入 {b}/{co}（{b/co:.0%}）・来た100人の購入 {b/s*100:.2f}")
open('glass_1222.txt','w',encoding='utf-8').write('\n'.join(out)+'\n'); print('\n'.join(out))
