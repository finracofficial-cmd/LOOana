# -*- coding: utf-8 -*-
"""見た人（すぐ帰らなかった人）とカートの関係が、いつから変わったか（0〜10時台・週ごと）。カートに入れた人は必ず「見た人」に入っているかも確かめる"""
import json, datetime, collections, math
F = json.load(open('shop_funnel_h10_raw.json', encoding='utf-8'))['data']
out = []; P = out.append
bad = tot = 0
for k in ('lp', 'os'):
    for r in F[k]['tableData']['rows']:
        n = int(r['sessions']); e = round(n*(1-float(r['bounce_rate']))); tot += 1; bad += int(r['sessions_with_cart_additions']) > e
P(f'カートに入れた人 > 見た人 になる行: {bad}/{tot}（0 に近ければ、カートに入れた人は「見た人」の中に入っている）')
W = collections.defaultdict(lambda: [0]*5)
for r in F['t']['tableData']['rows']:
    d = datetime.date.fromisoformat(r['day'])
    if r['day'] in ('2026-12-14',): continue
    lab = '12/21〜22' if r['day'] in ('2026-12-21', '2026-12-22') else '12/23' if r['day'] == '2026-12-23' else (d-datetime.timedelta(days=d.weekday())).isoformat()[5:]+'の週'
    n = int(r['sessions']); e = round(n*(1-float(r['bounce_rate']))); c = int(r['sessions_with_cart_additions']); o = int(r['sessions_that_completed_checkout'])
    for i, x in enumerate((n, e, c, o, 1)): W[lab][i] += x
P('来た100人のうち: 何もせず帰った｜見て、入れずに帰った｜カートに入れた（うち買った）')
for k, (n, e, c, o, m) in W.items():
    P(f"  {k}（{m}日・{n}人）: {100*(n-e)/n:.1f}｜{100*(e-c)/n:.1f}｜{100*c/n:.1f}（{100*o/n:.1f}）")
n, e, c, o, m = W['12/23']; b = [0]*4
for r in F['t']['tableData']['rows']:
    d = datetime.date.fromisoformat(r['day'])
    if '2026-12-15' <= r['day'] <= '2026-12-22' and d.weekday() < 5:
        x = int(r['sessions']); y = round(x*(1-float(r['bounce_rate']))); z = int(r['sessions_with_cart_additions'])
        for i, q in enumerate((x, y, z, int(r['sessions_that_completed_checkout']))): b[i] += q
s = n/b[0]
P(f"今日 {n}人: 何もせず帰った {n-e}（ふだんの平日なら {s*(b[0]-b[1]):.0f}）・見て入れずに帰った {e-c}（{s*(b[1]-b[2]):.0f}）・カート {c}（{s*b[2]:.0f}）・買った {o}（{s*b[3]:.0f}）")
open('trend_1223.txt', 'w', encoding='utf-8').write('\n'.join(out)+'\n'); print('\n'.join(out))
