# -*- coding: utf-8 -*-
"""12/03 ユーザー「何故クリックが高い？CPM高騰？クリック率が低下？それは上げた商品で顕著？」
0〜9時台だけを日ごとに並べる（11/26〜12/03）。昨夜予算を上げた4本と、上げていない7本（7日の実績があるキャンペーン・カタログを除く）を分ける。
商品の割合が日で変わらないように、表示の重みは今日（12/03）の表示の割合にそろえる（クリック率・CPM とも「今日の顔ぶれなら」の値）。
入力: ../../ic1202/h14/meta_camp_hourly_1125_1202_raw.json・meta_camp_hourly_1203_raw.json"""
import json, csv, io, collections, math, os
D = os.path.dirname(os.path.abspath(__file__)) + '/'
def table(p):
    raw = json.load(open(p, encoding='utf-8'))['data']['data']; head, *lines = raw.split('\n'); cols = head[head.index('{') + 1:head.index('}')].split(',')
    return [dict(zip(cols, r)) for r in csv.reader(io.StringIO('\n'.join(l.strip() for l in lines))) if r]
z = lambda x: 0.0 if x in ('null', '', None) else float(x)
C = collections.defaultdict(lambda: collections.defaultdict(lambda: [0.0, 0.0, 0.0]))
for r in table(D + '../../ic1202/h14/meta_camp_hourly_1125_1202_raw.json') + table(D + 'meta_camp_hourly_1203_raw.json'):
    if int(r['hourly_stats_aggregated_by_advertiser_time_zone'][:2]) <= 9:
        a = C[r['adcampaign_name']][r['date']]; a[0] += z(r['cost']); a[1] += z(r['impressions']); a[2] += z(r['link_clicks'])
T = '2026-12-03'; days = ['2026-11-26', '2026-11-27', '2026-11-28', '2026-11-29', '2026-11-30', '2026-12-01', '2026-12-02', T]
RAISED = ['ナノガラス脱毛パッド', '2WAY防眩サンバイザー', '4-in-1マルチクリーナー', '360°マルチクリップ車載スマホホルダー']
OTHER = ['伸縮ガラスクリーナー', 'ワイド水切りワイパー', 'W固定スマホ車載ホルダー', 'スマートノーズEMS美顔器v2', '快適マジックインソール v3', 'クリアビューレインガードフィルムv2']   # ナノガラス爪やすりは 11/29 からなので除く
out = []
def P(s=''): print(s); out.append(s)
def series(grp, lab):
    w = {c: C[c][T][1] for c in grp}; tw = sum(w.values())
    P(f'■ {lab}（0〜9時台・表示の重みは今日の割合）: クリック率｜CPM｜クリック1回｜その日の実際の 広告費・表示・クリック')
    res = {}
    for d in days:
        ok = [c for c in grp if C[c][d][1] > 0]
        ctr = sum(w[c] * C[c][d][2] / C[c][d][1] for c in ok) / sum(w[c] for c in ok)
        cpm = sum(w[c] * C[c][d][0] / C[c][d][1] * 1000 for c in ok) / sum(w[c] for c in ok)
        a = sum(C[c][d][0] for c in grp); i = sum(C[c][d][1] for c in grp); k = sum(C[c][d][2] for c in grp)
        res[d] = (ctr, cpm, k, i)
        P(f"  {d[5:]}: {ctr:.2%}｜{cpm:,.0f}｜{cpm / 1000 / ctr:,.0f}円｜{a:,.0f}・{i:,.0f}・{k:,.0f}{'（' + str(len(ok)) + '本）' if len(ok) < len(grp) else ''}")
    pre = days[:4]; mid = days[4:7]
    f = lambda ds, j: sum(res[d][j] for d in ds) / len(ds)
    P(f"  まとめ: クリック率 11/26〜29 {f(pre,0):.2%} → 11/30〜12/02 {f(mid,0):.2%}（{f(mid,0)/f(pre,0)-1:+.0%}）→ 今日 {res[T][0]:.2%}（11/30〜12/02 比 {res[T][0]/f(mid,0)-1:+.0%}・11/26〜29 比 {res[T][0]/f(pre,0)-1:+.0%}）｜CPM {f(pre,1):,.0f} → {f(mid,1):,.0f} → 今日 {res[T][1]:,.0f}（11/30〜12/02 比 {res[T][1]/f(mid,1)-1:+.0%}）")
    kt = res[T][2]; km = sum(res[d][2] for d in mid)
    P(f"  今日のクリック率の、11/30〜12/02 との比のぶれ（±2σ・クリック数から）: ±{2*math.sqrt(1/kt+1/km):.0%}")
    return res, f(mid, 0)
r1, m1 = series(RAISED, '昨夜予算を上げた4本')
r2, m2 = series(OTHER, '上げていない6本')
a = r1[T][0] / m1; b = r2[T][0] / m2
se = math.sqrt(1 / r1[T][2] + 1 / sum(r1[d][2] for d in days[4:7]) + 1 / r2[T][2] + 1 / sum(r2[d][2] for d in days[4:7]))
P(f'■ 上げた4本と上げていない6本の差: 今日 ÷ 11/30〜12/02 のクリック率は {a:.2f} ↔ {b:.2f}（比 {a/b:.2f}・ぶれ ±{2*se:.0%}）')
open(D + 'ctr_days_1203.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
