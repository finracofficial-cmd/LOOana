# -*- coding: utf-8 -*-
"""12/11 定例: 動画を足す基準の2つの比べ方を、店全体（同じ広告どうし）の動きを差し引いて見る（12/03 の決まり）。
入力 o1210/ad_level_1026_1210.txt（date,campaign,adset,ad,cost,imp,link_clicks・12/10 は暫定）。表示 300 以上・前の期間のクリック 30 以上の広告だけ。ぶれは ±2σ（クリック数から）。"""
import collections, math, datetime, os
D0 = os.path.dirname(os.path.abspath(__file__)) + '/'
R = collections.defaultdict(lambda: collections.defaultdict(lambda: [0, 0, 0]))
for l in open(D0 + 'ad_level_1026_1210.txt'):
    if l[0] == '#': continue
    d, c, a, ad, cost, imp, clk = l.strip().split(','); x = R[(c, a, ad)][d]; x[0] += int(cost); x[1] += int(imp); x[2] += int(clk)
def span(a, n): return [(datetime.date.fromisoformat(a) + datetime.timedelta(i)).isoformat() for i in range(n)]
out = []
def P(s=''): print(s); out.append(s)
P('# 入力 o1210/ad_level_1026_1210.txt（12/10 は暫定）。表示 300 以上・前の期間のクリック 30 以上の広告だけ。ぶれは ±2σ（クリック数から）')
for lab, now, prev, line in (('急な落ち込み（直近3日 12/08〜10 ↔ 前7日 12/01〜07・線 −15%）', span('2026-12-08', 3), span('2026-12-01', 7), 0.85), ('ゆっくりした落ち込み（直近7日 12/04〜10 ↔ 前14日 11/20〜12/03・線 −10%）', span('2026-12-04', 7), span('2026-11-20', 14), 0.90)):
    rows = []; sw = 0; s1 = 0; s0 = 0
    for k, v in R.items():
        if 'カタログ' in k[0]: continue
        n = [sum(v[d][i] for d in now if d in v) for i in range(3)]; p = [sum(v[d][i] for d in prev if d in v) for i in range(3)]
        if n[1] < 300 or p[2] < 30 or n[2] < 1: continue
        r1, r0 = n[2] / n[1], p[2] / p[1]; rows.append((r1 / r0, k, n, p, 2 * math.sqrt(1 / n[2] + 1 / p[2]))); sw += n[1]; s1 += r1 * n[1]; s0 += r0 * n[1]
    com = s1 / s0
    P(f"■ {lab}: 店全体（同じ広告 {len(rows)}本どうし・直近の表示の割合でそろえた）×{com:.3f}")
    for r, k, n, p, sd in sorted(rows):
        adj = r / com; hit = adj < line and (1 - adj) > sd
        P(f"   {k[1]} {k[2]}: {p[2]/p[1]:.2%} → {n[2]/n[1]:.2%} ×{r:.2f} → 全体を差し引くと ×{adj:.2f}（ぶれ ±{sd:.0%}）{' ★線を超えてぶれの外' if hit else ''}")
open(D0 + 'ctr_common_1211.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
