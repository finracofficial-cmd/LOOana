# -*- coding: utf-8 -*-
"""12/26 22時 ユーザー「めたはなんで昨日よかったパフォーマンス学習しなかったん」
①昨夜（12/26 02時台）予算を変えた広告と変えていない広告で、来た人のうち買った割合を比べる（Shopify・印つき・0〜20時台どうし・12/26 は途中）
②良い日の翌日は良いか: 広告ごとの日ごとの 印つきの注文÷クリック（11/01〜12/24・1日30クリック以上）"""
import csv, collections, math
# (12/25 来た人,カート,買った),(12/26 …) ＝ 12/26 21:58 の取得から転記
A = {'ナノガラス脱毛パッド２（10→13千円）': ((146,5,4),(179,5,1)), '冬テスト（7→5千円）': ((25,1,1),(22,0,0)),
     '油膜除去＆撥水ガラスクリーナー（9.5→12千円）': ((68,5,4),(159,7,4)), '4-in-1マルチクリーナー（7.5→9千円）': ((74,5,4),(118,6,2)),
     'ワイド水切りワイパー（5→8千円）': ((54,5,4),(87,5,3)), 'クリップ式ソーラーセンサーライト（8→9.5千円）': ((41,7,3),(66,7,2))}
B = {'カタログ全部（テスト）': ((113,10,6),(217,7,5)), 'ソーラー充電式トランクセンサーライト': ((96,5,2),(116,3,1)),
     'W固定スマホ車載ホルダー -sab': ((66,4,3),(99,5,3)), 'W固定スマホ車載ホルダー 主': ((33+31,8,5),(55+39,4,4)), '快適マジックインソール E': ((40,5,2),(31,1,0))}
o = []
for nm, G in (('昨夜 予算を変えた6本', A), ('変えていない5本', B)):
    s = [[sum(v[d][i] for v in G.values()) for i in range(3)] for d in (0, 1)]
    o.append(f"{nm}: 12/25 {s[0][2]}/{s[0][0]}人＝{s[0][2]/s[0][0]:.1%}（カート {s[0][1]/s[0][0]:.1%}） → 12/26 {s[1][2]}/{s[1][0]}人＝{s[1][2]/s[1][0]:.1%}（カート {s[1][1]/s[1][0]:.1%}）・来た人 ×{s[1][0]/s[0][0]:.2f}")
al = {}
import re
src = open('scripts/start_here.py', encoding='utf-8').read()
i = src.index('ALIAS'); 
for a, b in re.findall(r"'(\d{10,})'\s*:\s*'(\d{10,})'", src[i:i+3000]): al[a] = b
cl = collections.defaultdict(float); od = collections.defaultdict(float); sp = collections.defaultdict(float)
for r in csv.DictReader(open('data/daily/daily_ad_video.csv', encoding='utf-8')):
    if r['date'] >= '2026-11-01': cl[r['ad_id'], r['date']] += float(r['link_clicks'] or 0)
rows = list(csv.DictReader(open('data/daily/daily_utm_content.csv', encoding='utf-8')))
K = list(rows[0]); cc = [k for k in K if 'content' in k][0]; oc = [k for k in K if 'order' in k][0]
for r in rows:
    if r['date'] >= '2026-11-01': od[al.get(r[cc], r[cc]), r['date']] += float(r[oc] or 0)
import datetime
nx = lambda d: str(datetime.date.fromisoformat(d) + datetime.timedelta(1))
ads = {a for a, _ in od}; T = collections.defaultdict(lambda: [0, 0])
for (a, d), c in cl.items():
    if a in ads and d != '2026-12-14': T[a][0] += c; T[a][1] += od.get((a, d), 0)
P = []
for (a, d), c in cl.items():
    c2 = cl.get((a, nx(d)), 0)
    if a in ads and c >= 30 and c2 >= 30 and T[a][0] >= 500 and '2026-12-14' not in (d, nx(d)) and T[a][1] >= 10:
        p = T[a][1] / T[a][0]
        P.append(((od.get((a, d), 0) / c) / p, (od.get((a, nx(d)), 0)) , c2 * p, c2, c))
mx = sum(x[0] for x in P) / len(P); my = sum(x[1]/x[2] for x in P) / len(P)
cov = sum((x[0]-mx)*(x[1]/x[2]-my) for x in P); r = cov / math.sqrt(sum((x[0]-mx)**2 for x in P)*sum((x[1]/x[2]-my)**2 for x in P))
o.append(f"広告×日 {len(P)}組: 今日の買う割合と翌日の買う割合の相関 {r:+.2f}（その広告の平均で割った値）")
for nm, f in (('平均の1.5倍以上に良かった日の翌日', lambda v: v >= 1.5), ('平均の半分以下だった日の翌日', lambda v: v <= .5), ('その間', lambda v: .5 < v < 1.5)):
    G = [x for x in P if f(x[0])]
    o.append(f"  {nm}: {len(G)}組・翌日の買った数は その広告のふだんの {sum(x[1] for x in G)/sum(x[2] for x in G):.2f}倍")
open('scripts/daily/ic1226/learn2/learn2_2200.txt', 'w', encoding='utf-8').write('\n'.join(o) + '\n'); print('\n'.join(o))
