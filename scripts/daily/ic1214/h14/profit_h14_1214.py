# -*- coding: utf-8 -*-
"""12/14 14:4x ユーザー「ここまでの利益は？」。
入力: shop_var_1214_1440_raw.json（今日の商品×バリエーション別の売上）・shop_prod_hour_1214_1440_raw.json（店全体・時間別）
原価は scripts/product_tabs.py の COST と w1213.py のバリエーション別原価（VARC）から読む。
Meta の今日の広告費は 14:4x に2回取得を試みて失敗（Meta の障害中）＝ここでは使わない。"""
import json, re, ast
root = '../../../..'
src = open(f'{root}/scripts/product_tabs.py', encoding='utf-8').read()
i = src.index('COST = {'); j = src.index('}', i)
COST = ast.literal_eval(src[i + 7:j + 1])
w = open(f'{root}/scripts/daily/w1213.py', encoding='utf-8').read()
VARC = ast.literal_eval(re.search(r"^VARC=(\{.*\})", w, re.M).group(1))
nm = lambda s: re.sub(r'【[^】]*】', '', s).replace('LOOTY', '', 1).strip()
def vcost(n, v):
    if n == 'ナノガラス脱毛パッド':
        return VARC[n][0] if any(k in v for k in ('ホワイト', 'グリーン')) else VARC[n][1]
    if n == '壁掛けディスペンサー':
        return VARC[n][0] if '3本' in v else VARC[n][1]
    if n.startswith('VIP特典'):
        return 0
    return COST[n]
V = json.load(open('shop_var_1214_1440_raw.json', encoding='utf-8'))['data']['v']['tableData']['rows']
T = json.load(open('shop_prod_hour_1214_1440_raw.json', encoding='utf-8'))['data']['t']['tableData']['rows'][0]
PO = {nm(r['product_title']): int(r['orders']) for r in json.load(open('shop_prod_hour_1214_1440_raw.json', encoding='utf-8'))['data']['p']['tableData']['rows'] if r['product_title']}
H = json.load(open('shop_prod_hour_1214_1440_raw.json', encoding='utf-8'))['data']['h']['tableData']['rows']
P = {}
for r in V:
    if not r['product_title']:
        continue
    n = nm(r['product_title'])
    g, d, q = float(r['gross_sales']), float(r['discounts']), int(r['net_items_sold'])
    c = q * vcost(n, r['product_variant_title'])
    a = P.setdefault(n, [0, 0, 0.0, 0.0])
    a[0] += int(r['orders']); a[1] += q; a[2] += g + d; a[3] += c
sales = sum(a[2] for a in P.values()); cost = sum(a[3] for a in P.values())
assert abs(sales - (float(T['gross_sales']) + float(T['discounts']))) < 1, (sales, T)
out = []
pr = out.append
pr(f"12/14 0時〜14:4x（途中）・Shopify")
pr(f"注文 {T['orders']}件・売上（値引後） {sales:,.0f}・原価 {cost:,.0f}・粗利 {sales-cost:,.0f}")
pr("時間別の注文（JST）:")
import datetime
for r in H:
    t = datetime.datetime.fromisoformat(r['hour'].replace('Z', '+00:00')) + datetime.timedelta(hours=9)
    if t.date().isoformat() == '2026-12-14' and t.hour <= 14:
        pr(f"  {t.hour:2d}時台 {r['orders']}件 {float(r['gross_sales'])+float(r['discounts']):,.0f}")
pr("商品ごと（粗利の多い順）:")
for n, a in sorted(P.items(), key=lambda x: -(x[1][2] - x[1][3])):
    if n.startswith('VIP特典'):
        continue
    pr(f"  {n}: {PO[n]}注文 {a[1]}個 売上 {a[2]:,.0f} 粗利 {a[2]-a[3]:,.0f}")
open('profit_h14_1214.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
