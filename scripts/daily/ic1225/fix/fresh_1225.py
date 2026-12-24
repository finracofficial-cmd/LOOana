# -*- coding: utf-8 -*-
"""12/25 01時台: 広告1本ずつの「昨日」「7日」の倍率を、いま取り直した印つきの注文で出す（印は翌日以降に付くことがあり、朝の csv は少なく出ていた）"""
import json, csv, collections, datetime, pickle
D = json.load(open('scripts/daily/ic1225/fix/utm_fresh_raw.json')); D = D.get('data', D)
pk = pickle.load(open('/tmp/rep1224w.pkl', 'rb')); C, P = dict(pk['COST']), dict(pk['PRICE']); C.setdefault('ナノガラス脱毛パッド', 749); P.setdefault('ナノガラス脱毛パッド', 3980)
END = datetime.date(2026, 12, 24); D7 = [(END - datetime.timedelta(i)).isoformat() for i in range(7)]; D1 = [END.isoformat()]
A = [('ナノガラス脱毛パッド２ A','ナノガラス脱毛パッド',['6982375685008']),('ナノガラス脱毛パッド２冬テスト A','ナノガラス脱毛パッド',['52591064841012']),
 ('W固定スマホ車載ホルダー 主 A','W固定スマホ車載ホルダー',['52550574687012','52575817432012','52575817434812']),('W固定スマホ車載ホルダー -sab B','W固定スマホ車載ホルダー',['52576417698612']),
 ('伸縮ガラスクリーナー 主 C','伸縮ガラスクリーナー',['52590122221812']),('（停止）伸縮ガラスクリーナー 主 A','伸縮ガラスクリーナー',['52565416390412']),
 ('伸縮ガラスクリーナー sabu B','伸縮ガラスクリーナー',['52594630965612']),('（停止）伸縮ガラスクリーナー sabu A','伸縮ガラスクリーナー',['52574893796212']),
 ('高見えレザードアポケット v2 C','高見えレザードアポケット',['52594297757812']),('（停止）高見えレザードアポケット v2 B','高見えレザードアポケット',['52593667485212']),('（停止）高見えレザードアポケット v2 A','高見えレザードアポケット',['52592748447212']),
 ('クリアビューレインガードフィルム v2 コピー C','クリアビューレインガードフィルム',['52594583319612']),('（停止）クリアビューレインガードフィルム v2 コピー B','クリアビューレインガードフィルム',['52593672799012']),
 ('ワイド水切りワイパー A','ワイド水切りワイパー',['52583270619612']),('（停止）ワイド水切りワイパー B','ワイド水切りワイパー',['52585526941412']),
 ('スマートノーズEMS美顔器 v2 B','スマートノーズEMS美顔器',['52585778170012']),('4-in-1マルチクリーナー B','4-in-1マルチクリーナー',['52573510000212']),('快適マジックインソール v4-2 E','快適マジックインソール',['52594582404212']),
 ('ソーラー充電式トランクセンサーライト A','ソーラー充電式トランクセンサーライト',['52593614127212']),('油膜除去＆撥水ガラスクリーナー A','油膜除去＆撥水ガラスクリーナー',['52593610209012'])]
V = collections.defaultdict(lambda: [0, 0, 0, 0])
for r in csv.DictReader(open('data/daily/daily_ad_video.csv', encoding='utf-8')):
    for i, k in enumerate(('cost', 'imp', 'link_clicks', 'video_3s')): V[(r['ad_id'], r['date'])][i] += float(r[k] or 0)
old = collections.defaultdict(float)
for r in csv.DictReader(open('data/daily/daily_utm_content.csv', encoding='utf-8')):
    if r['date'] in D7: old[r['utm_content']] += float(r['gross']) - abs(float(r['disc'] or 0))
def tag(alias):
    m = collections.defaultdict(lambda: [0, 0, 0])
    for r in D[alias]['tableData']['rows']:
        x = m[r['order_utm_content']]; x[0] += int(r['orders']); x[1] += float(r['gross_sales']); x[2] += float(r['discounts'])
    return m
T = {1: tag('u1'), 7: tag('u7')}; out = []
for lab, prod, ids in A:
    row = []
    for n, ds in ((1, D1), (7, D7)):
        c, im, k, v = [sum(V[(i, d)][j] for i in ids for d in ds) for j in range(4)]
        o, g, dc = [sum(T[n][i][j] for i in ids) for j in range(3)]
        gp = g + dc - g * C[prod] / P[prod]
        row.append(f"{'昨日' if n == 1 else '7日'} {gp/c if c else 0:.2f}（{gp-c:+,.0f}円・{o}注文・広告費{c:,.0f}・1人{c/k if k else 0:.0f}円・CTR{k/im if im else 0:.2%}・CVR{o/k if k else 0:.1%}・3秒{v/im if im else 0:.0%}・見た人が押す{k/v if v else 0:.1%}）")
    dif = sum(T[7][i][1] + T[7][i][2] - old[i] for i in ids)
    out.append(f"{lab}｜" + '｜'.join(row) + (f"｜朝の csv より売上 {dif:+,.0f}" if abs(dif) > 1 else ''))
n = sum(x[1] + x[2] for x in T[7].values()); out.append(f"印つき＋印なしの7日の売上 {n:,.0f}")
open('scripts/daily/ic1225/fix/fresh_1225.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
