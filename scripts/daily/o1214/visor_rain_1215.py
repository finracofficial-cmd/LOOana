# -*- coding: utf-8 -*-
"""12/15 09時台 ユーザー「サンバイザー、レインガード、どうする？」
2WAY防眩サンバイザー・クリアビューレインガードフィルム（v2）の日ごと（11/30〜12/14）の
注文・個数・広告費・倍率・利益・クリック・1人呼ぶ値段・来た1人から残る粗利。w1214 と daily_ad_video.csv から読む。"""
import io, contextlib, csv, collections
g = {}
with contextlib.redirect_stdout(io.StringIO()):
    exec(open('scripts/daily/w1214.py', encoding='utf-8').read(), g)
WIN, agg, A, ALLD = g['WIN'], g['agg'], g['A'], g['ALLD']
CAMP = {'2WAY防眩サンバイザー': ('2WAY防眩サンバイザー',), 'クリアビューレインガードフィルム': ('クリアビューレインガードフィルムv2',)}
CL = collections.defaultdict(float)
for r in csv.DictReader(open('data/daily/daily_ad_video.csv', encoding='utf-8')):
    for n, cs in CAMP.items():
        if r['campaign'] in cs: CL[(n, r['date'])] += float(r['link_clicks'] or 0)
out = []
def row(n, days, lab):
    key = 'y' + '_'.join(days); WIN[key] = days; N, DC, Q, K = agg(days, key)
    s, k, a = N.get(n, 0), K.get(n, 0), A(days, n); c = sum(CL[(n, d)] for d in days)
    m = (s - k) / a if a else 0
    out.append(f"  {lab}: {Q.get(n,0)}個・売上 {s:,}・広告 {a:,.0f}・倍率 {m:.2f}・利益 {s-k-a:+,.0f}・クリック {c:.0f}・1人 {a/c if c else 0:.0f}円・残る粗利/人 {(s-k)/c if c else 0:.0f}円")
for n in CAMP:
    out.append(n)
    for d in [x for x in ALLD if x >= '2026-11-30']: row(n, [d], d)
    for lab, days in (('前の7日 12/01〜12/07', [x for x in ALLD if '2026-12-01' <= x <= '2026-12-07']), ('直近7日 12/08〜12/14', ALLD[-7:]), ('直近3日', ALLD[-3:])):
        row(n, days, lab)
open('scripts/daily/o1214/visor_rain_1215.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))

# 注文数で偶然かを見る（12/01〜12/12 の 注文÷広告費 で 12/13〜14 の広告費から見込む）
import json, math
R = json.load(open('scripts/daily/o1214/shop_visor_rain_orders_1201_1214_raw.json', encoding='utf-8'))['data']['v']['tableData']['rows']
def pois_le(k, lam): return sum(math.exp(-lam) * lam**i / math.factorial(i) for i in range(k + 1))
out2 = []
for n, key in (('2WAY防眩サンバイザー', '防眩サンバイザー'), ('クリアビューレインガードフィルム', 'レインガードフィルム')):
    o = {r['day']: int(r['orders']) for r in R if key in r['product_title']}
    base = [d for d in ALLD if '2026-12-01' <= d <= '2026-12-12']; last = ['2026-12-13', '2026-12-14']
    ob, ab = sum(o.get(d, 0) for d in base), A(base, n); ol, al = sum(o.get(d, 0) for d in last), A(last, n)
    lam = ob / ab * al
    out2.append(f"{n}: 12/01〜12/12 {ob}注文・広告 {ab:,.0f} → 12/13〜14 の広告 {al:,.0f} から見込み {lam:.1f}注文・実際 {ol}・この数以下 {pois_le(ol, lam):.0%}")
open('scripts/daily/o1214/visor_rain_1215.txt', 'a', encoding='utf-8').write('\n'.join(out2) + '\n'); print('\n'.join(out2))
