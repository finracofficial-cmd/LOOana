# -*- coding: utf-8 -*-
"""12/22 13時台 ユーザー「今のパフォよくないのでよりよく改善したい…アクションタスクにして、とにかく儲けたいので」
今日 0〜12時台を 12/01〜12/21 の同じ時刻と並べる（12/14 は Meta の障害で広告費だけ見ない）。出力 today_h13_1222.txt"""
import json, math, collections, statistics as st
H='/home/user/LOOana/scripts/daily/ic1222/act/'; R='/home/user/LOOana/'
S=json.load(open(H+'shop_h13_raw.json'))['data']; M=json.load(open(H+'meta_hourly_1201_1222_raw.json'))['data']['data'].splitlines()[1:]
out=[]; P=lambda s='': out.append(s)
def rows(k): return S[k]['tableData']['rows']
sess={r['day']:r for r in rows('s')}; sale={r['day']:r for r in rows('o')}
meta=collections.defaultdict(lambda:[0.0,0,0,0,0])
for l in M:
    d,h,rest=l.strip().split(',',2); h=int(h.strip('"')[:2])
    v=rest.split(',')
    if h<=12:
        a=meta[d]
        for i in range(5): a[i]+=0 if v[i]=='null' else float(v[i])
def pois_le(k,m): return sum(math.exp(-m)*m**i/math.factorial(i) for i in range(k+1))
T='2026-12-22'; days=[d for d in sorted(sess) if d<T]
o={d:int(sale[d]['orders']) for d in sale}; n={d:int(sess[d]['sessions']) for d in sess}
net={d:float(sale[d]['gross_sales'])+float(sale[d]['discounts']) for d in sale}
base=sum(o[d] for d in days)/sum(n[d] for d in days); exp=n[T]*base
P(f"今日 0〜12時台: 来訪 {n[T]}・注文 {o[T]}・売上 {net[T]:,.0f}・広告費 {meta[T][0]:,.0f}・売上÷広告費 {net[T]/meta[T][0]:.2f}・1人呼ぶ値段 {meta[T][0]/meta[T][2]:.0f}円・見せる値段 {meta[T][0]/meta[T][1]*1000:,.0f}・押す割合 {meta[T][2]/meta[T][1]:.2%}")
P(f"  来訪あたり注文 {o[T]/n[T]:.2%}（21日 {base:.2%}）→ 見込み {exp:.1f}件・この数以下 {pois_le(o[T],exp):.0%}／来訪×3% ＝ {n[T]*.03:.1f}件")
def rank(v,f,dd): return sum(f(d)<v for d in dd), len(dd)
ok=[d for d in days if d!='2026-12-14']
for nm,f in [('来訪',lambda d:n[d]),('注文',lambda d:o[d]),('来訪あたり注文',lambda d:o[d]/n[d]),('カートに入れる割合',lambda d:int(sess[d]['sessions_with_cart_additions'])/n[d]),
             ('決済画面からの完了',lambda d:int(sess[d]['sessions_that_completed_checkout'])/int(sess[d]['sessions_that_reached_checkout'])),
             ('広告費',lambda d:meta[d][0]),('売上÷広告費',lambda d:net[d]/meta[d][0]),('1人呼ぶ値段',lambda d:meta[d][0]/meta[d][2]),('見せる値段',lambda d:meta[d][0]/meta[d][1]*1000),('押す割合',lambda d:meta[d][2]/meta[d][1])]:
    v=f(T); vs=[f(d) for d in ok]; r,c=rank(v,f,ok)
    P(f"  {nm}: 今日 {v:,.4g}｜20日の真ん中 {st.median(vs):,.4g}（{min(vs):,.4g}〜{max(vs):,.4g}）・今日より低い日 {r}/{c}")
c=[int(sess[d]['sessions_with_cart_additions']) for d in days]; cr=sum(c)/sum(n[d] for d in days); ce=n[T]*cr; k=int(sess[T]['sessions_with_cart_additions'])
P(f"  カート {k}（見込み {ce:.1f}・この数以下 {pois_le(k,ce):.0%}）")
# 商品
src=open(R+'scripts/product_tabs.py',encoding='utf-8').read(); g={}; exec(src[src.index('COST = {'):src.index('PRICE = {')],g); COST=g['COST']
import re
PRICE={'油膜除去＆撥水ガラスクリーナー':3980,'4-in-1マルチクリーナー':6980,'ソーラー充電式トランクセンサーライト':4980,'ワイド水切りワイパー':3980,'ナノガラス脱毛パッド':3980,'ホットビューラー':3980,'クリア仕上げガラスクロス':3980}
def nm(t): return re.sub(r'【[^】]*】','',t).replace('LOOTY','').replace('️','').strip()
A=collections.OrderedDict()
for r in rows('p'):
    t=r['product_title']
    if not t or 'VIP' in t or t=='優先配送': continue
    a=A.setdefault(nm(t),[0,0,0.0]); q=float(r['gross_sales']); a[0]+=int(r['orders']); a[1]+=round(q/PRICE[nm(t)]); a[2]+=q+float(r['discounts'])
tot=sum(a[2] for a in A.values()); cg=0
P(); P(f"商品（今日 0〜13時台の途中・売上合計 {tot:,.0f}）")
for k2,a in A.items():
    c2=COST.get(k2); c2=c2 if isinstance(c2,(int,float)) else 757; cg+=c2*a[1]; P(f"  {k2}: {a[0]}注文 {a[1]}個 売上 {a[2]:,.0f} 原価 {c2*a[1]:,.0f}")
MA=json.load(open(H+'meta_ad_1222_1340_raw.json'))['data']['data'].splitlines()[1:]
sp=0; Z=[]
UC={r['utm_content']:r for r in rows('uc')}
P(); P('広告ごと（今日 13時すぎまで）: 広告費｜見せる値段｜押す割合｜1人呼ぶ値段｜3秒まで見た｜見た人が押す｜Meta カート・購入')
for l in MA:
    L=l.strip(); m=re.match(r'([^,]+),([^,]+),([^,]+),([^,]+),"(\d+)",(.*)',L); camp,aset,ad,aid=m.group(2),m.group(3),m.group(4),m.group(5); v=[0 if x=='null' else float(x) for x in m.group(6).split(',')]
    cost,imp,clk,v3,atc,pur=v; sp+=cost
    P(f"  {aset}｜{ad}: {cost:,.0f}円｜{cost/imp*1000:,.0f}｜{clk/imp:.2%}｜{cost/clk if clk else float('nan'):,.0f}円（{clk:.0f}）｜{v3/imp:.0%}｜{clk/v3 if v3 else 0:.1%}｜{atc:.0f}・{pur:.0f}")
P(f"  合計 {sp:,.0f}円")
P(); P(f"0時〜13:4x の途中: 粗利 {tot-cg:,.0f}・広告費 {sp:,.0f}・倍率 {(tot-cg)/sp:.2f}・利益 {tot-cg-sp:+,.0f}")
open(H+'today_h13_1222.txt','w',encoding='utf-8').write('\n'.join(out)+'\n'); print('\n'.join(out))
