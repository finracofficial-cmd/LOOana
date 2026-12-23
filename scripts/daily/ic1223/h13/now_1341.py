# -*- coding: utf-8 -*-
"""12/23 13:32 ユーザー「13時32分時点のもの出して」
13:41 に取り直した今日の数字（Shopify 13:41・Meta キャンペーン別 13:41・Meta 時間別は13時台が取り込み途中）。
注文は時刻つきなので 13:32 時点でも切れる。平日の見込み＝12/01〜12/22 の平日（12/14 を除く）の同じ時間の割合。"""
import json, math, collections, re, csv, datetime
R='/home/user/LOOana/'; S=json.load(open('shop_h13_raw.json'))['data']; T='2026-12-23'
NW=json.load(open('shop_now_1341_raw.json'))['data']; PD=json.load(open('shop_pd_1341_raw.json'))['data']
I=int; F=float; out=[]; P=lambda s='': out.append(s); rows=lambda x: x['tableData']['rows']
def le(k,mu):
    if k<0: return 0.0
    return sum(math.exp(-mu+i*math.log(mu)-math.lgamma(i+1)) for i in range(k+1))
ge=lambda k,mu: 1-le(k-1,mu)
hs_=collections.defaultdict(dict); ho_=collections.defaultdict(dict)
for r in S['sh']: hs_[r['day']][I(r['hour_of_day'])]=(I(r['sessions']),I(r['sessions_with_cart_additions']))
for r in S['oh']: ho_[r['day']][I(r['hour_of_day'])]=I(r['orders'])
wd=[d for d in sorted(hs_) if d<T and d!='2026-12-14' and datetime.date.fromisoformat(d).weekday()<5]
ts={I(r['hour_of_day']):(I(r['sessions']),I(r['sessions_with_cart_additions']),I(r['sessions_that_reached_checkout']),I(r['sessions_that_completed_checkout'])) for r in rows(NW['now'])}
to={I(r['hour_of_day']):(I(r['orders']),I(r['net_items_sold']),F(r['gross_sales'])+F(r['discounts'])) for r in rows(NW['on'])}
mh={}
for l in json.load(open('meta_hourly_1223_1340_raw.json'))['data']['data'].splitlines()[1:]:
    d,h,rest=l.strip().split(',',2); mh[I(h.strip('"')[:2])]=[F(x) for x in rest.split(',')]
P(f"■ 今日 12/23（水）: Shopify 13:41 取得・Meta キャンペーン別 13:41 取得（Meta の時間別は 13時台がまだ {mh.get(13,[0])[0]:,.0f}円しか入っていない＝取り込み途中）")
P(f"  比べる元＝12/01〜12/22 の平日 {len(wd)}日（12/14 を除く）の同じ時間の割合")
for lab,hs in (('0〜11時台',range(0,12)),('12時台',range(12,13)),('13時台（13:41 まで）',range(13,14)),('12時〜13:41',range(12,14)),('0〜12時台（確定した時間）',range(0,13)),('0時〜13:41',range(0,14))):
    tn=sum(ts.get(h,(0,0,0,0))[0] for h in hs); tc=sum(ts.get(h,(0,0,0,0))[1] for h in hs); tk=sum(ts.get(h,(0,0,0,0))[2] for h in hs); tb=sum(ts.get(h,(0,0,0,0))[3] for h in hs)
    oo=sum(to.get(h,(0,0,0))[0] for h in hs); uu=sum(to.get(h,(0,0,0))[1] for h in hs); sl=sum(to.get(h,(0,0,0))[2] for h in hs)
    bn=sum(hs_[d].get(h,(0,0))[0] for d in wd for h in hs); bc=sum(hs_[d].get(h,(0,0))[1] for d in wd for h in hs); bo=sum(ho_[d].get(h,0) for d in wd for h in hs)
    mc=tn*bc/bn; mo=tn*bo/bn
    P(f"  {lab}: 来訪 {tn}・カート {tc}（{tc/tn:.1%}｜平日 {bc/bn:.2%}・見込み {mc:.1f}・以下 {le(tc,mc):.1%}／以上 {ge(tc,mc):.0%}）・注文 {oo}（来た100人 {100*oo/tn:.2f}件｜平日 {100*bo/bn:.2f}・見込み {mo:.1f}・以下 {le(oo,mo):.0%}／以上 {ge(oo,mo):.0%}）・個数 {uu}・売上 {sl:,.0f}")
# 注文の時刻（11:30 から）
P(); P('■ 11:30 からの注文（時刻は日本時間）')
late=[]
for nd in sorted(NW['od']['nodes'], key=lambda x:x['createdAt']):
    t=datetime.datetime.fromisoformat(nd['createdAt'].replace('Z','+00:00'))+datetime.timedelta(hours=9)
    nm=re.sub(r'【[^】]*】','',nd['lineItems']['nodes'][0]['title']).replace('LOOTY','').replace('️','').strip()
    P(f"  {t:%H:%M} {nd['name']} {nm} ×{nd['subtotalLineItemsQuantity']}・{'カード' if 'shopify_payments' in nd['paymentGatewayNames'] else 'スマホ決済など'}")
    if (t.hour,t.minute)>=(13,32): late.append(nm)
# 商品ごと
src=open(R+'scripts/product_tabs.py',encoding='utf-8').read(); g={}; exec(src[src.index('COST = {'):src.index('PRICE = {')],g); COST=g['COST']
nmf=lambda t: re.sub(r'【[^】]*】','',t).replace('LOOTY','').replace('️','').strip()
NANO={'ピュアホワイト':757,'ミントグリーン':757,'マットブラック':740,'ピンク':740}
A={}; CU={}
for r in rows(PD['pd']):
    t=r['product_title']
    if not t or 'VIP' in t or t=='優先配送': continue
    k=nmf(t); c=COST.get(k)
    if not isinstance(c,(int,float)):
        assert k=='ナノガラス脱毛パッド',(k,r['product_variant_title']); c=NANO.get(r['product_variant_title'],757)
    a=A.setdefault(k,[0,0,0.0,0.0]); u=I(r['net_items_sold']); a[0]+=I(r['orders']); a[1]+=u; a[2]+=F(r['gross_sales'])+F(r['discounts']); a[3]+=c*u; CU[k]=c
sp=collections.Counter(); ck=collections.Counter()
for l in json.load(open('meta_camp_1223_1341_raw.json'))['data']['data'].splitlines()[1:]:
    q=next(csv.reader([l.strip()])); k=re.sub(r'\s*v\d+(-\d+)?$','',q[0],flags=re.I).strip(); sp[k]+=F(q[1]); ck[k]+=F(q[3])
DISP={'スマートノーズEMS美顔器':'スマートノーズEMS美顔器 v2','高見えレザードアポケット':'高見えレザードアポケット v2','快適マジックインソール':'快適マジックインソール v4-2','クリアビューレインガードフィルム':'クリアビューレインガードフィルム v2','ホットビューラー':'ホットビューラー（10:28 停止）','電動スピンスクラバー':'電動スピンスクラバー（10:28 停止）'}
P(); P('■ 商品ごと（今日 0時〜13:41・途中）: 注文｜個数｜売上｜広告費｜クリック｜1人呼ぶ値段｜粗利÷広告費｜利益')
Z=[]
for k in set(A)|set(sp):
    a=A.get(k,[0,0,0,0]); gp=a[2]-a[3]; Z.append((gp-sp.get(k,0),k,a,gp))
for pr,k,a,gp in sorted(Z,key=lambda x:-x[0]):
    P(f"  {DISP.get(k,k)}｜{a[0]}｜{a[1]}｜{a[2]:,.0f}｜{sp.get(k,0):,.0f}｜{ck[k]:.0f}｜{(sp[k]/ck[k] if ck[k] else float('nan')):.0f}円｜{(gp/sp[k] if sp.get(k) else float('nan')):.2f}｜{pr:+,.0f}")
TG=sum(z[3] for z in Z); TS=sum(sp.values()); TO=sum(v[0] for v in to.values()); TU=sum(v[1] for v in to.values()); TL=sum(v[2] for v in to.values())
assert TO==sum(a[0] for a in A.values()) and abs(TL-sum(a[2] for a in A.values()))<1, (TO, TL)
P(f"  合計（13:41）注文 {TO}・個数 {TU}・売上 {TL:,.0f}・粗利 {TG:,.0f}・広告費 {TS:,.0f}・倍率 {TG/TS:.2f}・利益 {TG-TS:+,.0f}・クリック {sum(ck.values()):.0f}・1人呼ぶ値段 {TS/sum(ck.values()):.0f}円")
lg=sum(A[k][2]/A[k][1]-CU[k] for k in late)
P(f"  13:32 の時点: 注文 {TO-len(late)}（13:32 より後の注文 {len(late)}件＝{late}）・粗利 {TG-lg:,.0f}・広告費は 13:41 取得の {TS:,.0f}円より少し少ない（時間別の 0〜12時台だけで {sum(mh[h][0] for h in range(13)):,.0f}円）")
s12=sum(mh[h][0] for h in range(13)); n12=sum(ts[h][0] for h in range(13)); o12=sum(to.get(h,(0,0,0))[0] for h in range(13)); gpo=TG/TO
bn=sum(hs_[d].get(h,(0,0))[0] for d in wd for h in range(13)); bo=sum(ho_[d].get(h,0) for d in wd for h in range(13))
g12=TG-sum(A[nmf(nd['lineItems']['nodes'][0]['title'])][2]/A[nmf(nd['lineItems']['nodes'][0]['title'])][1]-CU[nmf(nd['lineItems']['nodes'][0]['title'])] for nd in NW['od']['nodes'] if nd['createdAt']>='2026-12-23T04:00:00Z')
P(f"  3つの数（0〜12時台）: 広告費 {s12:,.0f}円で {n12}人 → 赤字にならないには {s12/gpo:.1f}件（1注文の粗利 {gpo:,.0f}円）・平日のふだんなら {n12*bo/bn:.1f}件・実際 {o12}件｜0〜12時台の粗利 {g12:,.0f}・利益 {g12-s12:+,.0f}・倍率 {g12/s12:.2f}")
P(f"  2個以上の注文: 0件／{TO}件（個数 {TU}）。ふだん約2割なら 0件になる確率 {0.8**TO:.1%}（17% なら {0.83**TO:.1%}）")
# 印つき（どの広告から）
P(); P('■ どの広告から来た注文か（印＝utm_content）')
NM={'52573510000212':'4-in-1マルチクリーナー 広告B','52591064841012':'ナノガラス脱毛パッド２冬テスト 広告A','6982375685008':'ナノガラス脱毛パッド２ 広告A','52593614127212':'ソーラー充電式トランクセンサーライト 広告A','52593610209012':'油膜除去＆撥水ガラスクリーナー 広告A','52576417698612':'W固定スマホ車載ホルダー -sab 広告B','52575817434812':'W固定スマホ車載ホルダー（主）広告A','52575817432012':'W固定スマホ車載ホルダー（主）広告A','52594297757812':'高見えレザードアポケット v2 広告C（12/22 に足した動画）','52593667485212':'高見えレザードアポケット v2 広告B','52593672799012':'クリアビューレインガードフィルム v2 コピー 広告B','52590122221812':'伸縮ガラスクリーナー（主）広告C','52574893796212':'伸縮ガラスクリーナー sabu 広告A','Facebook_UA':'カタログ全部（テスト）',None:'印なし'}
for r in rows(PD['uc']):
    if not r['product_title'] or I(r['orders'])==0: continue
    P(f"  {NM.get(r['order_utm_content'],r['order_utm_content'])} → {nmf(r['product_title'])} {r['orders']}注文")
open('now_1341.txt','w',encoding='utf-8').write('\n'.join(out)+'\n'); print('\n'.join(out))
