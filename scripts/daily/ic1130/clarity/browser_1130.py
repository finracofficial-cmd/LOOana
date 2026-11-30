# -*- coding: utf-8 -*-
"""ブラウザ別の 買う流れ（Shopify・人だけ・10/31〜11/29 の30日）。Clarity でアプリの中のブラウザが 61.6% と出たので、そこで買いにくくなっていないかを見る"""
import json, os, math
D = os.path.dirname(os.path.abspath(__file__)) + '/'
out = []
def P(s=''): print(s); out.append(s)
R = json.load(open(D + 'browser_30d_1031_1129_raw.json'))['rows']
T = [sum(int(r[i]) for r in R) for i in range(1, 5)]
P('■ ブラウザ別（Shopify・人だけ・10/31〜11/29）: 来訪 → カート → 決済画面 → 購入')
for b, s, c, ch, d in R:
    s, c, ch, d = map(int, (s, c, ch, d))
    if s < 400: continue
    lo, hi = (d - 2 * math.sqrt(d)) / s, (d + 2 * math.sqrt(d)) / s
    P(f'  {b}: 来訪 {s:,}（{s / T[0]:.1%}）・カート {c / s:.2%}・決済画面 {ch / s:.2%}・買う率 {d / s:.2%}（幅 {lo:.2%}〜{hi:.2%}）・決済画面からの完了 {d / ch:.1%}')
P(f'  全体: 買う率 {T[3] / T[0]:.2%}・決済画面からの完了 {T[3] / T[2]:.1%}')
open(D + 'browser_1130.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
