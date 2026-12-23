# -*- coding: utf-8 -*-
"""12/23 13:20 ユーザー「今時点の分析をして改善のための提案をして今日とかこの３日は何が悪いのか…」
今日 0〜12時台を 12/01〜12/22（12/14 を除く）の同じ時刻と並べる（平日だけとも）・時間のかたまり・商品ごと・広告ごと・この3日"""
import json, math, collections, statistics as st, re, csv, datetime
R='/home/user/LOOana/'; S=json.load(open('shop_h13_raw.json'))['data']; C=json.load(open('camp_base_raw.json'))['data']; T='2026-12-23'; H=12
out=[]; P=lambda s='': out.append(s)
I=int; F=float
n,cart,ck,b,o,net=[collections.Counter() for _ in range(6)]
fn,fcart,fb_,fo,fnet=[collections.Counter() for _ in range(5)]     # 終日
hsess=collections.defaultdict(dict)
for r in S['sh']:
    h=I(r['hour_of_day']); d=r['day']; hsess[d][h]=(I(r['sessions']),I(r['sessions_with_cart_additions']),I(r['sessions_that_reached_checkout']),I(r['sessions_that_completed_checkout']))
    fn[d]+=I(r['sessions']); fcart[d]+=I(r['sessions_with_cart_additions']); fb_[d]+=I(r['sessions_that_completed_checkout'])
    if h<=H: n[d]+=I(r['sessions']); cart[d]+=I(r['sessions_with_cart_additions']); ck[d]+=I(r['sessions_that_reached_checkout']); b[d]+=I(r['sessions_that_completed_checkout'])
hord=collections.defaultdict(dict)
for r in S['oh']:
    h=I(r['hour_of_day']); d=r['day']; hord[d][h]=(I(r['orders']),F(r['gross_sales'])+F(r['discounts']))
    fo[d]+=I(r['orders']); fnet[d]+=F(r['gross_sales'])+F(r['discounts'])
    if h<=H: o[d]+=I(r['orders']); net[d]+=F(r['gross_sales'])+F(r['discounts'])
# 今日は 13:35 の取り直しで上書き（0〜12時台は確定）
n[T]=cart[T]=ck[T]=b[T]=o[T]=0; net[T]=0.0
for r in C['now']:
    h=I(r['hour_of_day']); hsess[T][h]=(I(r['sessions']),I(r['sessions_with_cart_additions']),I(r['sessions_that_reached_checkout']),I(r['sessions_that_completed_checkout']))
    if h<=H: n[T]+=I(r['sessions']); cart[T]+=I(r['sessions_with_cart_additions']); ck[T]+=I(r['sessions_that_reached_checkout']); b[T]+=I(r['sessions_that_completed_checkout'])
hord[T]={}
for r in C['on']:
    h=I(r['hour_of_day']); hord[T][h]=(I(r['orders']),F(r['gross_sales'])+F(r['discounts']))
    if h<=H: o[T]+=I(r['orders']); net[T]+=F(r['gross_sales'])+F(r['discounts'])
m=collections.defaultdict(lambda:[0,0,0]); mh=collections.defaultdict(dict)
def load(fn_, only=None):
    for l in json.load(open(fn_))['data']['data'].splitlines()[1:]:
        d,h,rest=l.strip().split(',',2); hh=I(h.strip('"')[:2]); v=[0 if x=='null' else F(x) for x in rest.split(',')][:3]
        if only and d!=only: continue
        if not only and d==T: continue
        mh[d][hh]=v
        if hh<=H:
            for i in range(3): m[d][i]+=v[i]
load('../h09/meta_hourly_1201_1223_raw.json'); load('meta_hourly_1223_h13_raw.json', T)
def le(k,mu):
    if k<0: return 0.0
    return sum(math.exp(-mu+i*math.log(mu)-math.lgamma(i+1)) for i in range(k+1))
days=[d for d in sorted(n) if d<T and d!='2026-12-14']; wd=[d for d in days if datetime.date.fromisoformat(d).weekday()<5]
P(f"■ 今日 12/23（水）0〜12時台（13:35 取得・0〜12時台は確定・Meta は 13:22 取得）")
for nm,ds in (('12/01〜12/22 の21日',days),('平日だけ',wd)):
    base=sum(o[d] for d in ds)/sum(n[d] for d in ds); cb=sum(cart[d] for d in ds)/sum(n[d] for d in ds); mu=n[T]*base; mc=n[T]*cb
    lo=next(k for k in range(300) if le(k,mu)>=.025); hi=next(k for k in range(300) if le(k,mu)>=.975)
    P(f"[{nm} {len(ds)}日と比べる] 来訪 {n[T]}・注文 {o[T]}（ふだんの割合 {base:.2%} なら {mu:.1f}件・95%の幅 {lo}〜{hi}・この数以下 {le(o[T],mu):.0%}）｜カート {cart[T]}（ふだん {cb:.2%} なら {mc:.1f}・この数以下 {le(cart[T],mc):.1%}）")
    for lab,f in (('来訪',lambda d:n[d]),('注文',lambda d:o[d]),('来た100人の注文',lambda d:100*o[d]/n[d]),('カートに入れる割合%',lambda d:100*cart[d]/n[d]),('決済画面→買った%',lambda d:100*b[d]/ck[d] if ck[d] else 0),('広告費',lambda d:m[d][0]),('売上÷広告費',lambda d:net[d]/m[d][0]),('1人呼ぶ値段（クリック）',lambda d:m[d][0]/m[d][2]),('1,000回見せる値段',lambda d:m[d][0]/m[d][1]*1000),('押す割合%',lambda d:100*m[d][2]/m[d][1]),('広告費÷来訪',lambda d:m[d][0]/n[d])):
        vs=[f(d) for d in ds]; v=f(T); P(f"  {lab}: 今日 {v:,.2f}｜真ん中 {st.median(vs):,.2f}（{min(vs):,.2f}〜{max(vs):,.2f}）・今日より低い日 {sum(x<v for x in vs)}/{len(vs)}｜12/22 {f('2026-12-22'):,.2f}・12/21 {f('2026-12-21'):,.2f}")
# 時間のかたまり（平日の同じ時間の割合からの見込み）
P(); P('■ 時間のかたまり（今日｜平日の同じ時間の割合からの見込み）')
for lab,hs in (('0〜8時台',range(0,9)),('9〜11時台',range(9,12)),('12時台',range(12,13)),('0〜12時台',range(0,13))):
    tn=sum(hsess[T].get(h,(0,0,0,0))[0] for h in hs); tc=sum(hsess[T].get(h,(0,0,0,0))[1] for h in hs); to=sum(hord[T].get(h,(0,0))[0] for h in hs)
    bn=sum(hsess[d].get(h,(0,0,0,0))[0] for d in wd for h in hs); bc=sum(hsess[d].get(h,(0,0,0,0))[1] for d in wd for h in hs); bo=sum(hord[d].get(h,(0,0))[0] for d in wd for h in hs)
    sp=sum(mh[T].get(h,[0,0,0])[0] for h in hs); cl=sum(mh[T].get(h,[0,0,0])[2] for h in hs)
    P(f"  {lab}: 来訪 {tn}・カート {tc}（{tc/tn:.1%}｜見込み {tn*bc/bn:.1f}・この数以下 {le(tc,tn*bc/bn):.0%}）・注文 {to}（見込み {tn*bo/bn:.1f}・この数以下 {le(to,tn*bo/bn):.0%}）・広告費 {sp:,.0f}・1人 {sp/cl:.0f}円")
P('  時間ごと（来訪・カート・注文）: '+' '.join(f"{h}時{hsess[T].get(h,(0,0))[0]}・{hsess[T].get(h,(0,0))[1]}・{hord[T].get(h,(0,0))[0]}" for h in range(0,14)))
# 商品ごと
src=open(R+'scripts/product_tabs.py',encoding='utf-8').read(); g={}; exec(src[src.index('COST = {'):src.index('PRICE = {')],g); COST=g['COST']
nmf=lambda t: re.sub(r'【[^】]*】','',t).replace('LOOTY','').replace('️','').strip()
A={}
for r in S['pv']:
    t=r['product_title']
    if not t or 'VIP' in t or t=='優先配送': continue
    c=COST.get(nmf(t))
    if not isinstance(c,(int,float)): c={'ナノガラス脱毛パッド':757,'クリア仕上げガラスクロス':757}.get(nmf(t)); assert c,(nmf(t),r['product_variant_title'])
    a=A.setdefault(nmf(t),[0,0,0.0,0.0]); u=I(r['net_items_sold']); a[0]+=I(r['orders']); a[1]+=u; a[2]+=F(r['gross_sales'])+F(r['discounts']); a[3]+=c*u
sp=collections.Counter(); ck2=collections.Counter(); ads=[]
for l in json.load(open('meta_ad_1223_h13_raw.json'))['data']['data'].splitlines()[1:]:
    q=next(csv.reader([l.strip()])); k=re.sub(r'\s*v\d+(-\d+)?$','',q[1],flags=re.I).strip(); f=lambda x:0 if x=='null' else F(x)
    k={'クリアビューレインガードフィルム':'クリアビューレインガードフィルム','スマートノーズEMS美顔器':'スマートノーズEMS美顔器'}.get(k,k)
    sp[k]+=f(q[5]); ck2[k]+=f(q[7]); ads.append((q[1],q[2],q[3],f(q[5]),f(q[6]),f(q[7]),f(q[8]),f(q[9]),f(q[10]),f(q[11])))
P(); P('■ 商品ごと（今日 0時〜13:2x・途中）: 注文｜個数｜売上｜広告費｜クリック｜粗利÷広告費｜利益')
Z=[]
for k in set(A)|set(sp):
    a=A.get(k,[0,0,0,0]); gp=a[2]-a[3]; Z.append((gp-sp.get(k,0),k,a,gp))
for pr,k,a,gp in sorted(Z,key=lambda x:-x[0]): P(f"  {k}｜{a[0]}｜{a[1]}｜{a[2]:,.0f}｜{sp.get(k,0):,.0f}｜{ck2[k]:.0f}｜{(gp/sp[k] if sp.get(k) else float('nan')):.2f}｜{pr:+,.0f}")
TG=sum(z[3] for z in Z); TS=sum(sp.values()); TO=sum(v[0] for v in hord[T].values())
P(f"  合計（13:2x まで）注文 {TO}・売上 {sum(v[1] for v in hord[T].values()):,.0f}・粗利 {TG:,.0f}・広告費 {TS:,.0f}・倍率 {TG/TS:.2f}・利益 {TG-TS:+,.0f}")
gpo=TG/max(1,sum(a[0] for a in A.values())); s12=m[T][0]
P(f"  3つの数（0〜12時台）: 広告費 {s12:,.0f}円で {n[T]}人 → 赤字にならないには {s12/gpo:.1f}件（1注文の粗利 {gpo:,.0f}円）・平日のふだんなら {n[T]*sum(o[d] for d in wd)/sum(n[d] for d in wd):.1f}件・実際 {o[T]}件")
P('  印つきの注文: '+str([(r['order_utm_campaign'],r['order_utm_content'],r['orders']) for r in S['ut']]))
P('  カードの注文（直近）: '+' / '.join(f"{x['createdAt'][11:16]}Z {x['gw'][0][:8]}" for x in S['od']))
P('  OS: '+str([(r['session_device_os'],r['sessions'],r['sessions_with_cart_additions'],r['sessions_that_completed_checkout']) for r in S['os']]))
# 広告ごと（今日 ↔ 12/15〜18 の 0〜12時台・12/07〜11 の 0〜12時台）
NM={'6982162094208':'ナノガラス脱毛パッド','52565416390612':'伸縮ガラスクリーナー','52550574686812':'W固定スマホ車載ホルダー','52583270619412':'ワイド水切りワイパー','52585638480412':'スマートノーズEMS美顔器 v2','52564932932612':'4-in-1マルチクリーナー','52587769765412':'クリアビューレインガードフィルム v2','52592440552412':'快適マジックインソール v4-2','52592748435012':'高見えレザードアポケット v2','52593610180412':'油膜除去＆撥水ガラスクリーナー','52593614043412':'ソーラー充電式トランクセンサーライト','52593798714612':'電動スピンスクラバー（10:28 停止）','52594099103412':'ホットビューラー（10:28 停止）','6966272711008':'カタログ全部（テスト）'}
def tab(rows, day=None):
    x={}
    for r in rows:
        if day and r.get('day')!=day: continue
        x[r['utm_campaign']]=[I(r['sessions']),I(r['sessions_with_cart_additions']),I(r['sessions_that_reached_checkout']),I(r['sessions_that_completed_checkout'])]
    return x
cw,cv,c0=tab(C['cw']),tab(C['cv']),tab(C['c0']); t3={d:tab(C['c3'],d) for d in ('2026-12-21','2026-12-22',T)}
P(); P('■ 広告ごと・今日（13:3x まで・広告から来た人）: 来訪｜カート（割合｜先週の平日 0〜12時台の割合からの見込み・この数以下）｜買った（見込み）')
tt=[0,0,0.0,0,0.0]
for k,nm in NM.items():
    t=t3[T].get(k)
    if not t: continue
    bs=[cw.get(k,[0,0,0,0])[i]+cv.get(k,[0,0,0,0])[i] for i in range(4)]
    if bs[0]>=100:
        ec=t[0]*bs[1]/bs[0]; eb=t[0]*bs[3]/bs[0]; tt[0]+=t[0]; tt[1]+=t[1]; tt[2]+=ec; tt[3]+=t[3]; tt[4]+=eb
        P(f"  {nm}: {t[0]}｜{t[1]}（{t[1]/t[0]:.1%}｜ふだん {bs[1]/bs[0]:.1%}・見込み {ec:.1f}・{le(t[1],ec):.0%}）｜{t[3]}（見込み {eb:.1f}・{le(t[3],eb):.0%}）")
    else: P(f"  {nm}: {t[0]}｜{t[1]}｜{t[3]}（比べる元が少ない）")
P(f"  比べられる広告の合計: 来訪 {tt[0]}・カート {tt[1]}（見込み {tt[2]:.1f}・この数以下 {le(tt[1],tt[2]):.1%}）・買った {tt[3]}（見込み {tt[4]:.1f}・{le(tt[3],tt[4]):.0%}）")
# この3日（広告から来た人・広告ごと）↔ 先週の平日（12/15〜18・終日）
P(); P('■ この3日（12/21〜12/23 13:3x）・広告から来た人: 来訪｜カート（見込み）｜買った（見込み・この数以下）  見込み＝先週の平日 12/15〜18 の割合')
tt=[0,0,0.0,0,0.0]; rows=[]
for k,nm in NM.items():
    t=[sum(t3[d].get(k,[0,0,0,0])[i] for d in t3) for i in range(4)]; bs=c0.get(k)
    if not t[0]: continue
    if bs and bs[0]>=100:
        ec=t[0]*bs[1]/bs[0]; eb=t[0]*bs[3]/bs[0]; tt[0]+=t[0]; tt[1]+=t[1]; tt[2]+=ec; tt[3]+=t[3]; tt[4]+=eb
        rows.append((t[3]-eb, f"  {nm}: {t[0]}｜{t[1]}（{t[1]/t[0]:.1%}｜見込み {ec:.1f}）｜{t[3]}（見込み {eb:.1f}・{le(t[3],eb):.0%}）  日ごとの買った {[t3[d].get(k,[0,0,0,0])[3] for d in t3]}"))
    else: rows.append((0, f"  {nm}: {t[0]}｜{t[1]}｜{t[3]}（先週の平日に比べる元が少ない）"))
for _,s in sorted(rows): P(s)
P(f"  比べられる広告の合計: 来訪 {tt[0]}・カート {tt[1]}（見込み {tt[2]:.1f}・この数以下 {le(tt[1],tt[2]):.1%}）・買った {tt[3]}（見込み {tt[4]:.1f}・{le(tt[3],tt[4]):.1%}）")
# この3日・店全体（終日どうし。12/23 は 0〜12時台）
P(); P('■ 店全体・日ごと（終日。12/23 は 0〜12時台）: 来訪｜カートに入れる割合｜来た100人の注文｜注文')
for d in ('2026-12-15','2026-12-16','2026-12-17','2026-12-18','2026-12-19','2026-12-20','2026-12-21','2026-12-22'):
    P(f"  {d[5:]}（{'月火水木金土日'[datetime.date.fromisoformat(d).weekday()]}）: {fn[d]}｜{fcart[d]/fn[d]:.2%}｜{100*fo[d]/fn[d]:.2f}｜{fo[d]}")
P(f"  12-23（水・0〜12時台）: {n[T]}｜{cart[T]/n[T]:.2%}｜{100*o[T]/n[T]:.2f}｜{o[T]}")
w1=[d for d in fn if '2026-12-01'<=d<='2026-12-11' and datetime.date.fromisoformat(d).weekday()<5]; w2=['2026-12-15','2026-12-16','2026-12-17','2026-12-18']; w3=['2026-12-21','2026-12-22']
for lab,ds in (('12/01〜12/11 の平日',w1),('12/15〜12/18',w2),('12/21〜12/22',w3)):
    P(f"  {lab}: カート {sum(fcart[d] for d in ds)/sum(fn[d] for d in ds):.2%}・来た100人の注文 {100*sum(fo[d] for d in ds)/sum(fn[d] for d in ds):.2f}・来訪/日 {sum(fn[d] for d in ds)/len(ds):,.0f}・注文/日 {sum(fo[d] for d in ds)/len(ds):.1f}")
# 何もせず帰った割合（0〜12時台・全部の来訪）
fbm={r['day']:(I(r['sessions']),F(r['bounce_rate'])) for r in S['fb']}
wb=[fbm[d][1] for d in wd if d in fbm]
P(); P(f"■ 何もせず帰った割合（0〜12時台・全部の来訪）: 今日 {fbm[T][1]:.1%}｜平日の真ん中 {st.median(wb):.1%}（{min(wb):.1%}〜{max(wb):.1%}）・今日より低い日 {sum(x<fbm[T][1] for x in wb)}/{len(wb)}")
P(f"  見たのにカートに入れなかった割合（すぐ帰らなかった人のうちカートに入れた割合）: 今日 {cart[T]/(n[T]*(1-fbm[T][1])):.0%}｜平日 "+f"{st.median([cart[d]/(n[d]*(1-fbm[d][1])) for d in wd if d in fbm]):.0%}（真ん中）")
# 広告ごと（Meta の数字・今日）
P(); P('■ Meta（今日 13:22 まで）広告ごと: 広告費｜クリック｜1人呼ぶ値段｜1,000回｜押す割合｜3秒まで見た｜見た人が押す｜Meta のカート｜購入')
for a in sorted(ads,key=lambda x:-x[3]):
    if a[3]<300: continue
    P(f"  {a[0]}｜{a[1]}｜{a[2]}: {a[3]:,.0f}｜{a[5]:.0f}｜{(a[3]/a[5] if a[5] else 0):.0f}円｜{a[3]/a[4]*1000:,.0f}｜{a[5]/a[4]:.2%}｜{a[6]/a[4]:.0%}｜{(a[5]/a[6] if a[6] else 0):.1%}｜{a[7]:.0f}｜{a[8]:.0f}")
open('today_h13_1223.txt','w',encoding='utf-8').write('\n'.join(out)+'\n'); print('\n'.join(out))
