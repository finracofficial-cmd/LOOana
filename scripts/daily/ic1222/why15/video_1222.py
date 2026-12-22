# -*- coding: utf-8 -*-
"""12/22 15時 ユーザー「今時点のパフォーマンも織り込んで、動画をいれるかいれないか指示しろや」
商品ごとの今日（0時〜14:50 の途中）と、動画の候補の広告の「出してから今日まで」。日中の数字なので予算の提案には使わない。出力 video_1222.txt"""
import json, csv, io, collections, re
R = '/home/user/LOOana/'; D = R + 'scripts/daily/ic1222/why15/'
def L(p):
    d = json.load(open(p)); return d.get('data', d)
rows = lambda d, k: d[k]['tableData']['rows']; F = lambda x: float(x or 0)
src = open(R + 'scripts/product_tabs.py', encoding='utf-8').read(); g = {}; exec(src[src.index('COST = {'):src.index('PRICE = {')], g); COST = dict(g['COST'])
VAR = {('ナノガラス脱毛パッド', 'ピュアホワイト'): 757, ('ナノガラス脱毛パッド', 'セージグリーン'): 757, ('ナノガラス脱毛パッド', 'マットブラック'): 740, ('ナノガラス脱毛パッド', 'コーラルピンク'): 740, ('クリア仕上げガラスクロス', 'ブラック / 30x30cm'): 757}
short = lambda t: re.sub(r'【[^】]*】', '', t).replace('LOOTY', '').strip()
N = L(D + 'shop_now_1500_raw.json'); A = collections.defaultdict(lambda: [0, 0, 0.0, 0.0])   # 注文, 個数, 売上, 原価
for r in rows(N, 'nw'):
    if not r['product_title'] or 'VIP' in r['product_title']: continue
    s = short(r['product_title']); u = int(F(r['net_items_sold'])); c = VAR.get((s, r['product_variant_title']), COST.get(s)); assert c, (s, r)
    a = A[s]; a[1] += u; a[2] += F(r['gross_sales']) + F(r['discounts']); a[3] += u * c
P0 = L(D + 'shop_sales_today_1450_raw.json')
for r in rows(P0, 'po'):
    if r['product_title'] and 'VIP' not in r['product_title']: A[short(r['product_title'])][0] = int(F(r['orders']))
t = json.load(open(D + 'meta_ad_1221_1222_1450_raw.json'))['data']['data'].splitlines(); M = []
for l in t[1:]:
    p = next(csv.reader(io.StringIO(l.strip()))); M.append((p[0], p[1], p[2], p[3], p[4]) + tuple(0 if x in ('null', '') else int(float(x)) for x in p[5:]))
CP = {'クリアビューレインガードフィルムv2': 'クリアビューレインガードフィルム', 'スマートノーズEMS美顔器v2': 'スマートノーズEMS美顔器', '快適マジックインソール v4': '快適マジックインソール', '高見えレザードアポケットv2': '高見えレザードアポケット'}
sp = collections.Counter()
for m in M:
    if m[0] == '2026-12-22': sp[CP.get(m[1], m[1])] += m[5]
out = []; P = lambda s='': out.append(s)
P('■ 今日 0時〜14:50 の途中: 商品｜注文（個数）｜売上（値引後）｜広告費｜粗利÷広告費｜利益')
tot = [0, 0.0, 0.0, 0]
for k in sorted(set(A) | set(sp), key=lambda k: -(A[k][2] - A[k][3] - sp[k])):
    o, u, s, c = A[k]; gp = s - c; tot[0] += o; tot[1] += s; tot[2] += gp; tot[3] += sp[k]
    P(f"  {k}: {o}（{u}）｜{s:,.0f}｜{sp[k]:,}｜{gp/sp[k] if sp[k] else 0:.2f}｜{gp-sp[k]:+,.0f}")
td = rows(P0, 'td')[0]; assert round(tot[1]) == round(F(td['gross_sales']) + F(td['discounts'])), (tot, td)
P(f"  合計: 注文 {td['orders']}（商品の行の足し算は {tot[0]}）｜{tot[1]:,.0f}｜{tot[3]:,}｜{tot[2]/tot[3]:.2f}｜{tot[2]-tot[3]:+,.0f}（粗利 {tot[2]:,.0f}）")
# 出してから今日まで（12/21 までは six_1222.txt の数字・今日は 14:50 の取得）
def day(i): return [sum(m[j] for m in M if m[0] == '2026-12-22' and m[4] == i) for j in (5, 6, 7, 8)]
P(); P('■ 動画の候補の広告: 出してから今日まで（印つきの注文だけ・今日の印つきの注文も足す）')
U = collections.defaultdict(lambda: [0, 0.0, 0.0])
for r in rows(P0, 'ut'):
    if r['product_title'] and 'VIP' not in r['product_title']: x = U[r['order_utm_content'] or '印なし']; x[0] += int(F(r['orders'])); x[1] += F(r['gross_sales']) + F(r['discounts']); x[2] += F(r['net_items_sold']) * COST.get(short(r['product_title']), 0)
C = [('快適マジックインソール v4-2 広告C', '52593663466412', 6361, 38, 7960 - 2 * 677), ('電動スピンスクラバー 広告A', '52593798792412', 19540, 82, 36708 - 5 * 2605), ('伸縮ガラスクリーナー sabu 広告A（12/15〜）', '52574893796212', 60168, 523, 81192 - 21 * 988),
     ('高見えレザードアポケット v2 広告A', '52592748447212', 50848, 210, 100097 - 27 * 666), ('高見えレザードアポケット v2 広告B', '52593667485212', 15343, 72, 36417 - 10 * 666), ('クリアビューレインガードフィルム v2 コピー 広告B', '52593672799012', 21183, 171, 37412 - 10 * 798), ('ホットビューラー 広告A', '52594099333012', 2003, 3, 0)]
for nm, i, s0, c0, g0 in C:
    d = day(i); u = U.get(i, [0, 0, 0]); s = s0 + d[0]; c = c0 + d[2]; gp = g0 + u[1] - u[2]
    P(f"  {nm}: 広告費 {s:,}・{c}人・1人 {s/c:.0f}円・粗利÷広告費 {gp/s:.2f}（12/21 まで {g0/s0:.2f}）｜今日 {d[0]:,}円・{d[2]}人・1人 {d[0]/d[2] if d[2] else 0:.0f}円・見た人が押す {d[2]/d[3] if d[3] else 0:.1%}・印つき {u[0]}注文")
P(); P('■ 今日の印つきの注文（広告の番号｜注文｜売上）'); 
for k, v in sorted(U.items(), key=lambda kv: -kv[1][1]): P(f"  {k}: {v[0]}・{v[1]:,.0f}")
open(D + 'video_1222.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
