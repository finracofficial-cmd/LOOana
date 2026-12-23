# -*- coding: utf-8 -*-
"""今日 0〜9時台のカートの少なさを広告（キャンペーン）ごとに、12/16〜22（7日）の同じ時刻の割合からの見込みと並べる"""
import json, math, collections
NM={'52565416390612':'伸縮ガラスクリーナー','6982162094208':'ナノガラス脱毛パッド','52550574686812':'W固定スマホ車載ホルダー','52583270619412':'ワイド水切りワイパー','52585638480412':'スマートノーズEMS美顔器 v2','52564932932612':'4-in-1マルチクリーナー','52587769765412':'クリアビューレインガードフィルム v2','52592440552412':'快適マジックインソール v4-2','52592748435012':'高見えレザードアポケット v2','52593610180412':'油膜除去＆撥水ガラスクリーナー','52593614043412':'ソーラー充電式トランクセンサーライト','52593798714612':'電動スピンスクラバー（停止）','52594099103412':'ホットビューラー（停止）','6966272711008':'カタログ全部（テスト）'}
le=lambda k,m: sum(math.exp(-m)*m**i/math.factorial(i) for i in range(k+1))
A=collections.defaultdict(lambda:[0,0,0]); B=collections.defaultdict(lambda:[0,0,0])
for r in json.load(open('shop_lp_pv_raw.json'))['lp']['tableData']['rows']:
    k=NM.get(r['utm_campaign'] or '','その他'); x=B if r['day']=='2026-12-23' else A
    for i,f in enumerate(('sessions','sessions_with_cart_additions','sessions_that_completed_checkout')): x[k][i]+=int(r[f])
out=[]; al=[sum(v[i] for v in A.values()) for i in range(3)]; E=0
for k,b in sorted(B.items(),key=lambda z:-z[1][0]):
    a=A[k]; rt=(a[1]+al[1]/al[0]*30)/(a[0]+30); e=b[0]*rt; E+=e
    out.append(f"{k}: 来訪 {b[0]}・カート {b[1]}（見込み {e:.1f}・この数以下 {le(b[1],e):.0%}）・買った {b[2]}｜前の7日 来訪 {a[0]}・カート {a[1]}")
tb=[sum(v[i] for v in B.values()) for i in range(3)]
out.append(f"合計 来訪 {tb[0]}・カート {tb[1]}（顔ぶれをそろえた見込み {E:.1f}・全体の割合なら {tb[0]*al[1]/al[0]:.1f}・この数以下 {le(tb[1],E):.0%}）・買った {tb[2]}（{tb[0]*al[2]/al[0]:.1f}）")
c=i=k=l=0; H={}
for x in json.load(open('meta_hourly_1220_1223_raw.json'))['data']['data'].splitlines()[1:]:
    d,h,rest=x.strip().split(',',2); v=[0 if z=='null' else float(z) for z in rest.split(',')]; H.setdefault(d,[]).append((int(h.strip('"')[:2]),v))
for d,v in H.items():
    s=[sum(z[1][j] for z in v if z[0]<=8) for j in range(5)]; out.append(f"Meta {d} 0〜8時台: 広告費 {s[0]:,.0f}・1人呼ぶ値段 {s[0]/s[2]:.0f}円・押す割合 {s[2]/s[1]:.2%}・着いた数÷クリック {s[3]/s[2]:.2f}・カート÷クリック {s[4]/s[2]:.1%}")
sp=sum(z[1][0] for z in H['2026-12-23']); out.append(f"今日ここまでの広告費 {sp:,.0f}・粗利 26,620 → 利益 {26620-sp:+,.0f}")
open('where_1040.txt','w',encoding='utf-8').write('\n'.join(out)+'\n'); print('\n'.join(out))
