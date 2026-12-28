# -*- coding: utf-8 -*-
"""12/28 14:5x ユーザー「今時点のパフォーマンスでそれぞれ分析」「利益率は原価と広告費除外しての結果よな？」「7日の平均利益率？毎日30%以上とりたい」
今日: Shopify 商品別（14:5x）・Meta キャンペーン別（キャッシュ 14:51 JST）を転記。7日と日ごと: data/daily（product_tabs.series）。"""
import sys, collections
sys.argv=['x','data/daily/daily_sales.csv','data/daily/daily_ad.csv','/tmp/claude-0/-home-user-LOOana/91ae6ee3-db77-5228-ad52-aeac6ce2aa54/scratchpad/pt_tmp.xlsx']; sys.path.insert(0,'scripts')
import product_tabs as P
AD={'ソーラー充電式トランクセンサーライト':7798,'ナノガラス脱毛パッド':7744,'W固定スマホ車載ホルダー':7717,'油膜除去＆撥水ガラスクリーナー':7039,
    '4-in-1マルチクリーナー':5954,'クリップ式ソーラーセンサーライト':5876,'ワイド水切りワイパー':4674,'快適マジックインソール':2745,
    'クリアビューレインガードフィルム':2414,'バランスケアスリッパ':2079,'伸縮ガラスクリーナー':1547}
CAT=8955
SH={'ソーラー充電式トランクセンサーライト':(3,4,19920,996),'油膜除去＆撥水ガラスクリーナー':(3,5,19900,1592),'W固定スマホ車載ホルダー':(4,4,15920,0),
    'ワイド水切りワイパー':(2,3,11940,796),'クリップ式ソーラーセンサーライト':(1,2,9960,996),'クリアビューレインガードフィルム':(2,2,7960,0),
    '伸縮ガラスクリーナー':(1,2,7960,796),'4-in-1マルチクリーナー':(1,1,6980,0),'ナノガラス脱毛パッド':(1,1,3980,0)}
OTH={'車用ヒートシートクッション':(1,2,11960,1196),'コードレスダブルミスト加湿器':(1,1,4980,0)}   # 2件ともカタログ全部（テスト）の印
CATGP=0
out=['12/28（月）0時〜14:51（途中）商品ごと｜利益＝売上（値引後）−原価−その商品の広告費｜利益率＝利益÷売上']
out.append('商品｜広告費｜注文(個)｜売上｜原価｜利益｜利益率')
T=[0,0,0,0]
for n,ad in AD.items():
    o,q,g,d=SH.get(n,(0,0,0,0)); s=g-d; c=q*P.COST[n]; p=s-c-ad; T=[T[0]+s,T[1]+c,T[2]+ad,T[3]+p]
    out.append(f"{n}｜{ad:,}｜{o}({q})｜{s:,}｜{c:,}｜{p:+,}｜{p/s:.0%}" if s else f"{n}｜{ad:,}｜0｜0｜0｜{p:+,}｜—")
for n,(o,q,g,d) in OTH.items():
    s=g-d; c=q*P.COST.get(n,0); CATGP+=s-c; T[0]+=s; T[1]+=c
out.append(f"カタログ全部（テスト）｜{CAT:,}｜印つき 2注文（車用ヒートシートクッション・コードレスダブルミスト加湿器）｜粗利 {CATGP:,}｜利益 {CATGP-CAT:+,}")
T[2]+=CAT; prof=T[0]-T[1]-T[2]
out.append(f"店全体: 売上 {T[0]:,}・原価 {T[1]:,}・広告費 {T[2]:,}・利益 {prof:+,}・利益率 {prof/T[0]:.0%}")
# 7日 12/21〜27 と日ごと
D=[d for d in P.DATES if '2026-12-21'<=d<='2026-12-27']
out.append('\n7日 12/21〜27｜7日の利益率（7日の合計の利益÷7日の合計の売上＝平均ではない）｜日ごとの利益率 21 22 23 24 25 26 27｜30%以上の日')
for n in list(AD)+[]:
    rows=[r for r in P.series(n) if r['date'] in D]
    S=sum(r['sales'] for r in rows); Pf=sum(r['profit'] for r in rows)
    if not S: continue
    day=[(r['profit']/r['sales'] if r['sales'] else None) for r in rows]
    k=sum(1 for x in day if x is not None and x>=0.30)
    out.append(f"{n}｜{Pf/S:.0%}（{Pf:+,.0f}）｜"+' '.join('—' if x is None else f"{x:.0%}" for x in day)+f"｜{k}/7")
open('scripts/daily/ic1228/h14/rate_1450.txt','w',encoding='utf-8').write('\n'.join(out)+'\n'); print('\n'.join(out))
