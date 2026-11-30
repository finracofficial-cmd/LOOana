# -*- coding: utf-8 -*-
"""12/01 ユーザー「1月以降cpmやすくなれば既存商品も効率上がってくる？」の確認:
長く売れてきた商品の倍率が落ちた 9月→10月に、その商品の CPM・クリック1回の値段も上がっていたか（Meta キャンペーン×日・月ごと）。
倍率は data/daily（売上 gross−値引−原価 ÷ 広告費）。原価は w1130.py と同じ表を使わず、ここでは売上÷広告費だけを出す（原価の比率は月で同じ）。"""
import json, re, csv
from collections import defaultdict
W = '/home/user/LOOana/scripts/daily/ic1201/cpmsale/'; B = '/home/user/LOOana/data/daily/'
s = json.load(open(W + 'meta_camp_daily_0201_1130_raw.json'))['data']['data'].split('\n')[1:]
M = defaultdict(lambda: [0.0, 0.0, 0.0])
for l in s:
    l = l.strip()
    if not l: continue
    head, c, i, k = l.rsplit(',', 3); d, camp = head.split(',', 1)
    v = M[(camp, d[:7])]; v[0] += float(c); v[1] += float(i); v[2] += 0 if k == 'null' else float(k)
sales = defaultdict(float); ad = defaultdict(float)
for r in csv.DictReader(open(B + 'daily_sales.csv', encoding='utf-8')): sales[(r['name'], r['date'][:7])] += float(r['gross']) - float(r['disc'])
for r in csv.DictReader(open(B + 'daily_ad.csv', encoding='utf-8')): ad[(r['campaign'], r['date'][:7])] += float(r['cost'])
out = []
P = lambda x: (print(x), out.append(x))
P('■ 長く売れてきた商品: 月ごとの CPM・クリック率・クリック1回・売上÷広告費（Meta のキャンペーン名＝商品名のもの）')
for name in ['伸縮ガラスクリーナー', 'ナノガラス脱毛パッド', 'W固定スマホ車載ホルダー']:
    camps = sorted({c for c, m in M if c.startswith(name)})
    P(f"  {name}（キャンペーン: {'・'.join(camps)}）")
    for m in ['2026-09', '2026-10', '2026-11']:
        c = sum(M[(x, m)][0] for x in camps); i = sum(M[(x, m)][1] for x in camps); k = sum(M[(x, m)][2] for x in camps)
        a = sum(ad[(x, m)] for x in camps); sa = sales[(name, m)]
        P(f"    {m}: 広告費 {c:,.0f}・CPM {c/i*1000:,.0f}・クリック率 {k/i*100:.2f}%・クリック1回 {c/k:.0f}円・売上÷広告費 {sa/a:.2f}（Shopify 売上 {sa:,.0f}）")
open(W + 'pillar_cpc_1201.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
