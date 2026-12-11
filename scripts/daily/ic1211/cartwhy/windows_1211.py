# -*- coding: utf-8 -*-
"""同じ窓（D 18時〜D+1 10時台）を1回ずつ並べ、今の窓がふだんの7回の範囲の外かを見る（Shopify 全体・Meta ピクセル）"""
import json, csv, io, datetime, collections
S = json.load(open('shop_sess_split_raw.json'))['data']
W = collections.defaultdict(lambda: [0, 0, 0])
for nm, part in (('be', 'e'), ('bm', 'm')):
    for r in S[nm]['tableData']['rows']:
        d = datetime.date.fromisoformat(r['day'])
        de = d if part == 'e' else d - datetime.timedelta(days=1)
        x = W[de.isoformat()]; x[0] += int(r['sessions']); x[1] += int(r['sessions_with_cart_additions']); x[2] += int(r['sessions_that_completed_checkout'])
M = collections.defaultdict(lambda: [0, 0])
for l in json.load(open('meta_hourly_atc_1203_1211_raw.json'))['data']['data'].split('\n')[1:]:
    if not l.strip(): continue
    d, h, cl, atc, pur = next(csv.reader(io.StringIO(l.strip())))
    hh = int(h[:2]); dt = datetime.date.fromisoformat(d)
    if hh >= 18: de = dt
    elif hh <= 10: de = dt - datetime.timedelta(days=1)
    else: continue
    x = M[de.isoformat()]; x[0] += int(cl or 0); x[1] += int(atc) if atc not in ('', 'null') else 0
out = ['■ 同じ窓ごと（Shopify は D 18時〜D+1 11時台・Meta は D 18時〜D+1 10時台）']
for de in sorted(W):
    if de < '2026-12-03' or de > '2026-12-10': continue
    s = W[de]; m = M.get(de, [0, 0])
    out.append(f"  {de[5:]} 18時〜: 来訪 {s[0]}・カート {s[1]/s[0]:.1%}・購入 {s[2]/s[0]:.2%}｜Meta クリック {m[0]}・カート {m[1]/max(1,m[0]):.1%}")
print('\n'.join(out)); open('windows_1211.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
