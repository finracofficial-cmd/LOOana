# -*- coding: utf-8 -*-
"""12/28 昼 ユーザー「昔はさ1人呼ぶ値段や服でもめっちゃかわれてたの？」
押した100人の購入を月ごとに（Meta 計上は 4/1〜・Shopify の注文は daily_order_bands が 9/4 からなので9月以降だけ）。保存済みファイルだけ。"""
import csv, collections
O = {r['date']: int(r['orders']) for r in csv.DictReader(open('data/daily/daily_order_bands.csv'))}
CL = collections.Counter(); PU = collections.Counter()
for r in csv.DictReader(open('data/daily/daily_ad_video.csv')):
    CL[r['date']] += int(r['link_clicks'] or 0); PU[r['date']] += float(r['purchases'] or 0)
B = [('7/17〜31', '2026-07-17', '2026-07-31'), ('8月', '2026-08-01', '2026-08-31'), ('9月', '2026-09-01', '2026-09-30'),
     ('10月', '2026-10-01', '2026-10-31'), ('11月', '2026-11-01', '2026-11-30'), ('12/1〜13', '2026-12-01', '2026-12-13'),
     ('12/14〜27', '2026-12-14', '2026-12-27')]
out = ['期間 ｜ 押した100人の購入（Meta 計上）｜ 押した100人の注文（Shopify・9/4〜）']
for nm, a, b in B:
    w = [d for d in CL if a <= d <= b]; c = sum(CL[d] for d in w); p = sum(PU[d] for d in w)
    wo = [d for d in w if d in O]; o = sum(O[d] for d in wo); co = sum(CL[d] for d in wo)
    out.append(f"{nm} ｜ {100*p/c:.2f} ｜ " + (f"{100*o/co:.2f}（{len(wo)}日）" if co else '—'))
out.append('来た1人から残る粗利（trend_1228.txt）: 7/17〜31 128円・8月 119・9月 116・10月 124・11月 126・12/1〜13 140・12/14〜27 138円')
open('scripts/daily/ic1228/h12/buy_rate_1228.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
