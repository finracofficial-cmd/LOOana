# -*- coding: utf-8 -*-
"""12/10 定例「動画を足すもの」: 広告1本ずつ、直近3日（12/06〜12/09）のクリック率を
  ①同じ曜日の1週前（11/29〜12/01）②2週前（11/22〜24）③基準の比べ方（前7日 11/29〜12/05）と並べる（12/03 に決めた見方。ic1203/ctr2/ad_ctr_1203.py の日付を進めたもの）。
入力: o1209/ad_level_1026_1209.txt（date,campaign,adset,ad,cost,imp,link_clicks・12/09 は暫定）。ぶれは ±2σ（クリック数から）。"""
import collections, math, datetime as dt
R = '/home/user/LOOana/'; W = R + 'scripts/daily/o1209/'
A = collections.defaultdict(lambda: collections.defaultdict(lambda: [0.0, 0.0, 0.0]))
for l in open(R + 'scripts/daily/o1209/ad_level_1026_1209.txt', encoding='utf-8'):
    if l.startswith('#') or not l.strip(): continue
    head, cost, imp, clk = l.strip().rsplit(',', 3); d, rest = head.split(',', 1); camp, adset, ad = rest.rsplit(',', 2)
    v = A[(camp, adset, ad)][d]; v[0] += float(cost); v[1] += float(imp); v[2] += float(clk)
sh = lambda d, k: (dt.date.fromisoformat(d) + dt.timedelta(k)).isoformat()
def span(a, n): return [sh(a, i) for i in range(n)]
def agg(key, ds):
    t = [0.0, 0.0, 0.0]
    for d in ds:
        v = A[key].get(d)
        if v: t[0] += v[0]; t[1] += v[1]; t[2] += v[2]
    return t
NOW = span('2026-12-07', 3); W1 = span('2026-11-30', 3); W2 = span('2026-11-23', 3); P7 = span('2026-11-30', 7)
out = []
def P(x=''): print(x); out.append(x)
def ratio(n, p):
    if p[2] < 30 or n[2] < 30: return None
    r = (n[2] / n[1]) / (p[2] / p[1]); se = math.sqrt(1 / n[2] + 1 / p[2])
    return r, 2 * se
P('■ 広告ごとのクリック率（直近3日 12/06〜12/09）と、3つの比べ方。（ ）はクリック数から見たぶれ ±2σ。クリック 30 未満は「—」')
rows = []
for key in A:
    n = agg(key, NOW)
    if n[0] < 3000: continue
    rows.append((n[0], key, n, agg(key, W1), agg(key, W2), agg(key, P7)))
tot = {k: [0.0, 0.0] for k in ('w1', 'w2', 'p7')}    # 表示の割合でそろえた合計（両方に配信のある広告）
for cost, key, n, w1, w2, p7 in sorted(rows, reverse=True):
    camp, adset, ad = key; s_ = f"  {adset} {ad}: 広告費 {cost:,.0f}・クリック率 {n[2]/n[1]*100:.2f}%・クリック1回 {cost/n[2]:.0f}円"
    for lab, p, k in (('1週前の同じ曜日', w1, 'w1'), ('2週前の同じ曜日', w2, 'w2'), ('前7日', p7, 'p7')):
        r = ratio(n, p)
        if r is None: s_ += f"｜{lab} —"; continue
        s_ += f"｜{lab} {p[2]/p[1]*100:.2f}% → ×{r[0]:.2f}（±{r[1]*100:.0f}%）"
        tot[k][0] += n[2]; tot[k][1] += n[1] * p[2] / p[1]
    P(s_)
P('  合計（両方に配信のある広告・直近3日の表示の割合でそろえた）: ' + '・'.join(f"{lab} ×{tot[k][0]/tot[k][1]:.2f}" for lab, k in (('1週前の同じ曜日', 'w1'), ('2週前の同じ曜日', 'w2'), ('前7日', 'p7'))))
open(W + 'ad_ctr_1210.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
