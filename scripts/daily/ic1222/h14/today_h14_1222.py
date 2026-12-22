# -*- coding: utf-8 -*-
"""12/22 14時台 ユーザー「今時点のパフォーマンスどう？」
今日 0〜13時台を 12/01〜12/21 の同じ時刻と並べる（12/14 は Meta の障害の日なので比べる日から外す）。商品ごとは 0時〜14:11 の途中。出力 today_h14_1222.txt"""
import json, math, re, collections, statistics as st
H='/home/user/LOOana/scripts/daily/ic1222/h14/'; R='/home/user/LOOana/'
S=json.load(open(H+'shop_h14_raw.json')); S=S.get('data',S); B=json.load(open(H+'shop_h14b_raw.json'))['data']
rows=lambda D,k: D[k]['tableData']['rows']
out=[]; P=lambda s='': out.append(s)
T='2026-12-22'
sess={r['day']:r for r in rows(S,'s14')}; sale={r['day']:r for r in rows(S,'o14')}
n={d:int(r['sessions']) for d,r in sess.items()}; o={d:int(r['orders']) for d,r in sale.items()}
net={d:float(r['gross_sales'])+float(r['discounts']) for d,r in sale.items()}
cart={d:int(r['sessions_with_cart_additions']) for d,r in sess.items()}; rc={d:int(r['sessions_that_reached_checkout']) for d,r in sess.items()}; dn={d:int(r['sessions_that_completed_checkout']) for d,r in sess.items()}
M=collections.defaultdict(lambda:[0.0]*3); HR=collections.defaultdict(dict)
def feed(f,only=None,skip=None):
    for l in json.load(open(H+f))['data']['data'].splitlines()[1:]:
        d,h,rest=l.strip().split(',',2); hh=int(h.strip('"')[:2]); v=[0 if x=='null' else float(x) for x in rest.split(',')]
        if (only and d!=only) or (skip and d==skip): continue
        if hh<=13:
            for i in range(3): M[d][i]+=v[i]
        if d==T: HR[hh]=v
feed('meta_hourly_1201_1222_raw.json',skip=T); feed('meta_hourly_today_1411_raw.json',only=T)
le=lambda k,m: sum(math.exp(-m)*m**i/math.factorial(i) for i in range(k+1))
days=[d for d in sorted(n) if d<T and d!='2026-12-14']
br=sum(o[d] for d in days)/sum(n[d] for d in days); bc=sum(cart[d] for d in days)/sum(n[d] for d in days); bd=sum(dn[d] for d in days)/sum(rc[d] for d in days)
P('■ 今日 0〜13時台 ↔ 12/01〜12/21 の同じ時刻（12/14 を除く20日）')
P(f"  来訪 {n[T]}・カート {cart[T]}・決済画面 {rc[T]}・注文 {o[T]}・売上（値引後） {net[T]:,.0f}・広告費 {M[T][0]:,.0f}")
P(f"  注文の見込み: 来訪 × {br:.2%} ＝ {n[T]*br:.1f}件 → {o[T]}件以下 {le(o[T],n[T]*br):.1%}／来訪×3% ＝ {n[T]*.03:.1f}件 → {le(o[T],n[T]*.03):.1%}")
P(f"  カートの見込み: 来訪 × {bc:.2%} ＝ {n[T]*bc:.1f} → {cart[T]}以下 {le(cart[T],n[T]*bc):.1%}")
P(f"  決済画面からの完了: {dn[T]}/{rc[T]} ＝ {dn[T]/rc[T]:.0%}（20日 {bd:.0%}）")
F=[('来訪',lambda d:n[d],0),('注文',lambda d:o[d],0),('来訪あたり注文',lambda d:o[d]/n[d]*100,2),('カートに入れる割合',lambda d:cart[d]/n[d]*100,2),('決済画面からの完了',lambda d:dn[d]/rc[d]*100,1),
   ('広告費',lambda d:M[d][0],0),('売上÷広告費',lambda d:net[d]/M[d][0],2),('1人呼ぶ値段',lambda d:M[d][0]/M[d][2],1),('見せる値段',lambda d:M[d][0]/M[d][1]*1000,0),('押す割合',lambda d:M[d][2]/M[d][1]*100,2),('1注文の売上',lambda d:net[d]/o[d],0)]
for nm,f,k in F:
    vs=[f(d) for d in days]; v=f(T); y=f('2026-12-21')
    P(f"  {nm}: 今日 {v:,.{k}f}｜昨日 {y:,.{k}f}｜20日の真ん中 {st.median(vs):,.{k}f}（{min(vs):,.{k}f}〜{max(vs):,.{k}f}）・今日より低い日 {sum(x<v for x in vs)}/{len(vs)}")
# 12/21 と 12/22 の2日
n2=n[T]+n['2026-12-21']; o2=o[T]+o['2026-12-21']; d3=[d for d in days if d!='2026-12-21']; b3=sum(o[d] for d in d3)/sum(n[d] for d in d3)
P(f"  昨日＋今日（0〜13時台）: 来訪 {n2}・注文 {o2}（見込み {n2*b3:.1f} → この数以下 {le(o2,n2*b3):.1%}）")
# 時間のかたまり
P(); P('■ 時間のかたまり（今日｜来訪・カート・注文｜20日の割合からの見込み）')
hs={int(r['hour_of_day']):r for r in rows(S,'hs')}; ho={int(r['hour_of_day']):int(r['orders']) for r in rows(S,'ho')}
hb={int(r['hour_of_day']):r for r in rows(B,'hh')}
for a,b in [(0,6),(7,10),(11,13)]:
    q=range(a,b+1); s=sum(int(hs[h]['sessions']) for h in q); c=sum(int(hs[h]['sessions_with_cart_additions']) for h in q); od=sum(ho.get(h,0) for h in q)
    sb=sum(int(hb[h]['sessions']) for h in q); cb=sum(int(hb[h]['sessions_with_cart_additions']) for h in q); db=sum(int(hb[h]['sessions_that_completed_checkout']) for h in q)
    cl=sum(HR[h][2] for h in q); sp=sum(HR[h][0] for h in q); lp=sum(HR[h][3] for h in q)
    P(f"  {a}〜{b}時台: 来訪 {s}・カート {c}（{c/s:.1%}｜ふだん {cb/sb:.1%}・見込み {s*cb/sb:.1f}・この数以下 {le(c,s*cb/sb):.0%}）・注文 {od}（来訪からの見込み {s*br:.1f}・{le(od,s*br):.0%}）・広告費 {sp:,.0f}・1人 {sp/cl:.0f}円・ページに着いた÷クリック {lp/cl:.2f}")
# 着いたページ
P(); P('■ 着いたページ（今日 0時〜14:11 ↔ 12/08〜12/21 の割合）')
base={r['landing_page_path']:[int(r[k]) for k in ('sessions','sessions_with_cart_additions','sessions_that_completed_checkout')] for r in rows(B,'lpbase')}
NM={'washable-reusable':'ナノガラス脱毛パッド','vacuum-adsorption-car':'W固定スマホ車載ホルダー','portable-small-wireless':'4-in-1マルチクリーナー','high-end-nose':'スマートノーズEMS美顔器','nano-fine-fiber':'伸縮ガラスクリーナー','soft-silicone-car':'ワイド水切りワイパー','solar-powered-auto':'ソーラー充電式トランクセンサーライト','anti-freeze-glass':'油膜除去＆撥水ガラスクリーナー','waterproof-film-for':'クリアビューレインガードフィルム','long-handle-telescopic':'電動スピンスクラバー','soft-super-sports':'快適マジックインソール','vehicle-mounted-storage':'高見えレザードアポケット','cross-border-kimjeong':'ホットビューラー'}
ts=tc=to=ec=eo=0
for r in rows(S,'lp14'):
    p=r['landing_page_path']; k=next((v for a,v in NM.items() if a in p),None); s,c,d=int(r['sessions']),int(r['sessions_with_cart_additions']),int(r['sessions_that_completed_checkout'])
    if p in base and base[p][0]>=60:
        b=base[p]; ts+=s; tc+=c; to+=d; ec+=s*b[1]/b[0]; eo+=s*b[2]/b[0]
        if k: P(f"  {k}: 来訪 {s}・カート {c}（見込み {s*b[1]/b[0]:.1f}・この数以下 {le(c,s*b[1]/b[0]):.0%}）・購入 {d}（見込み {s*b[2]/b[0]:.1f}・{le(d,s*b[2]/b[0]):.0%}）")
P(f"  上の分とほかの主なページの合計: 来訪 {ts}・カート {tc}（見込み {ec:.1f}・この数以下 {le(tc,ec):.1%}）・購入 {to}（見込み {eo:.1f}・{le(to,eo):.1%}）")
# 商品（Shopify の注文・個数・売上）と広告費
src=open(R+'scripts/product_tabs.py',encoding='utf-8').read(); g={}; exec(src[src.index('COST = {'):src.index('PRICE = {')],g); COST=dict(g['COST'])
CV={('ナノガラス脱毛パッド','マットブラック'):740,('ナノガラス脱毛パッド','ピンク'):740,('ナノガラス脱毛パッド','ピュアホワイト'):757,('ナノガラス脱毛パッド','セージグリーン'):757,('クリア仕上げガラスクロス','ブラック / 30x30cm'):757}
PRICE={'油膜除去＆撥水ガラスクリーナー':3980,'4-in-1マルチクリーナー':6980,'ソーラー充電式トランクセンサーライト':4980,'ワイド水切りワイパー':3980,'ナノガラス脱毛パッド':3980,'ホットビューラー':3980,'クリア仕上げガラスクロス':3980}
nm=lambda t: re.sub(r'【[^】]*】','',t).replace('LOOTY','').replace('️','').strip()
A={}
for r in rows(S,'p14'):
    t=r['product_title']
    if not t or 'VIP' in t: continue
    k=nm(t); q=float(r['gross_sales']); u=round(q/PRICE[k]); assert abs(u*PRICE[k]-q)<1, r
    a=A.setdefault(k,[0,0.0,0.0]); a[0]+=u; a[1]+=q+float(r['discounts']); a[2]+=u*(CV.get((k,r['product_variant_title'])) or COST[k])
OD=collections.Counter()
for r in rows(S,'u14'):
    t=r['product_title']
    if t and 'VIP' not in t: OD[nm(t)]+=int(r['orders'])
base13=collections.defaultdict(list)
pd=collections.defaultdict(dict)
for r in rows(B,'pd13'):
    if r['product_title'] and 'VIP' not in r['product_title']: pd[nm(r['product_title'])][r['day']]=int(r['orders'])
SP=collections.OrderedDict(); CK=collections.Counter(); AT=collections.Counter(); LPV=IMPR=0
C2P={'ナノガラス脱毛パッド':'ナノガラス脱毛パッド','クリアビューレインガードフィルムv2':'クリアビューレインガードフィルム','スマートノーズEMS美顔器v2':'スマートノーズEMS美顔器','快適マジックインソール v4':'快適マジックインソール','高見えレザードアポケットv2':'高見えレザードアポケット'}
ADS=[]
for l in json.load(open(H+'meta_ad_1222_1411_raw.json'))['data']['data'].splitlines()[1:]:
    m=re.match(r'([^,]+),([^,]+),([^,]+),([^,]+),"(\d+)",(.*)',l.strip()); v=[0 if x=='null' else float(x) for x in m.group(6).split(',')]
    c=C2P.get(m.group(2),m.group(2)); SP[c]=SP.get(c,0)+v[0]; CK[c]+=v[2]; AT[c]+=v[4]; LPV+=v[6]; ADS.append((m.group(3),m.group(4),v))
P(); P('■ 商品ごと（今日 0時〜14:11 の途中）: 注文・個数・売上｜広告費（クリック・1人）｜粗利÷広告費・利益｜この時刻までの注文（12/15〜12/21 の1日平均・昨日）')
TG=TS=0
wk=[f'2026-12-{d}' for d in range(15,22)]
for k in sorted(set(SP)|set(A),key=lambda x:-SP.get(x,0)):
    u,rv,cg=A.get(k,[0,0.0,0.0]); s=SP.get(k,0); gp=rv-cg; TG+=gp; TS+=s; h=pd.get(k,{})
    P(f"  {k}: {OD.get(k,0)}注文 {u}個 {rv:,.0f}｜{s:,.0f}円（{CK[k]:.0f}・{s/CK[k]:.0f}円）｜{gp/s:.2f}・{gp-s:+,.0f}｜{sum(h.get(d,0) for d in wk)/7:.1f}・{h.get('2026-12-21',0)}" if s else f"  {k}: {OD.get(k,0)}注文 {u}個 {rv:,.0f}｜広告なし｜粗利 {gp:+,.0f}")
P(f"  合計: 粗利 {TG:,.0f}・広告費 {TS:,.0f}・倍率 {TG/TS:.2f}・利益 {TG-TS:+,.0f}（広告費は 14:11 の取得・決済手数料は引く前）")
P(f"  ページに着いた数 ÷ クリック ＝ {LPV:.0f}/{sum(CK.values()):.0f} ＝ {LPV/sum(CK.values()):.2f}")
P(); P('■ 広告1本ずつ（今日 0時〜14:11）')
for a,ad,v in sorted(ADS,key=lambda x:-x[2][0]):
    P(f"  {a}｜{ad}: {v[0]:,.0f}円・{v[2]:.0f}クリック・1人 {v[0]/v[2]:.0f}円・見せる値段 {v[0]/v[1]*1000:,.0f}・押す {v[2]/v[1]:.2%}・見た人が押す {v[2]/v[3]:.1%}・Meta カート {v[4]:.0f}／購入 {v[5]:.0f}" if v[2] else f"  {a}｜{ad}: {v[0]:,.0f}円・0クリック")
open(H+'today_h14_1222.txt','w',encoding='utf-8').write('\n'.join(out)+'\n'); print('\n'.join(out))
