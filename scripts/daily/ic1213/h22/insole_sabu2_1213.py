# -*- coding: utf-8 -*-
"""12/13 22時台 ユーザー「インソールは今ひとつ売れたわ。一応見てみて／sab2は出してからの累計はどうなの？」。
入力: meta_insole_sabu2_1212_1213_2213_raw.json（Meta・広告ごと・12/12〜12/13 22:13 の取り込み）
      shop_insole_sabu2_1212_1213_2215_raw.json（Shopify・印つきの注文と来訪・12/13 のインソールの注文）
      shop_orders_2215_raw.json（21:30 以降の注文の中身）
原価は w1212.py の COST から読む。線（121／145円・112円・92円）は CLAUDE.md の決まり。"""
import json, re, math, collections
D = 'scripts/daily/ic1213/h22/'
W = open('scripts/daily/w1212.py', encoding='utf-8').read()
_ci, _pi = W.index('COST={'), W.index('PRICE={')
def cost(k): return int(re.search("'" + re.escape(k) + r"':(\d+)", W[_ci:_pi]).group(1))
M = json.load(open(D + 'meta_insole_sabu2_1212_1213_2213_raw.json', encoding='utf-8'))['data']['data']
L = M.splitlines(); cols = L[0].split('{')[1].split('}')[0].split(',')
NUM = ('cost', 'impressions', 'link_clicks', 'action_video_view', 'offsite_conversions_fb_pixel_add_to_cart', 'offsite_conversions_fb_pixel_purchase')
rows = []
for l in L[1:]:
    r = dict(zip(cols, [x.strip().strip('"') for x in re.findall(r'"[^"]*"|[^,]+', l.strip())]))
    for k in NUM: r[k] = 0.0 if r[k] in ('null', '') else float(r[k])
    rows.append(r)
S = json.load(open(D + 'shop_insole_sabu2_1212_1213_2215_raw.json', encoding='utf-8'))['data']
ALIAS = {'52592441998612': '52592442991012'}
def shop(ids, days):
    o = collections.Counter(); s = collections.Counter()
    for r in S['utm']['tableData']['rows']:
        if r['order_utm_content'] in ids and r['day'] in days:
            o['orders'] += int(r['orders']); o['units'] += int(r['net_items_sold']); o['net'] += float(r['gross_sales']) + float(r['discounts'])
    for r in S['sess']['tableData']['rows']:
        if r['utm_content'] in ids and r['day'] in days:
            for k in ('sessions', 'sessions_with_cart_additions', 'sessions_that_reached_checkout', 'sessions_that_completed_checkout'): s[k] += int(r[k])
    return o, s
def meta(sel):
    t = collections.Counter()
    for r in rows:
        if sel(r):
            for k in NUM: t[k] += r[k]
    return t
def band(c, n):
    lo, hi = n - 2 * math.sqrt(n), n + 2 * math.sqrt(n)
    return c / hi, (c / lo if lo > 0 else float('inf'))
out = []; pr = out.append
def block(name, sel, ids, days, unit_cost, extra_units=0, extra_net=0.0):
    t = meta(sel); o, s = shop(ids, days)
    units, net = o['units'] + extra_units, o['net'] + extra_net
    c, n = t['cost'], t['link_clicks']
    gp = net - units * unit_cost
    lo, hi = band(c, n) if n else (float('nan'), float('nan'))
    pr(f"■ {name}")
    pr(f"  広告費 {c:,.0f}・クリック {n:.0f}・1人呼ぶ値段 {c / n:.0f}円（ぶれ ±2σ {lo:.0f}〜{hi:.0f}円）・③ {n / t['action_video_view']:.1%}・Meta のカート {t['offsite_conversions_fb_pixel_add_to_cart']:.0f}・購入 {t['offsite_conversions_fb_pixel_purchase']:.0f}")
    pr(f"  Shopify 来訪 {s['sessions']}・カート {s['sessions_with_cart_additions']}・決済画面 {s['sessions_that_reached_checkout']}・決済を終えた {s['sessions_that_completed_checkout']}")
    pr(f"  注文 {o['orders']}件 {units}個・売上 {net:,.0f}・粗利 {gp:,.0f}・倍率 {gp / c:.2f}・利益 {gp - c:+,.0f}・来た1人から残る粗利 {gp / n:.0f}円")
    return t, gp
D12, D13 = '2026-12-12', '2026-12-13'
GC = cost('伸縮ガラスクリーナー'); IC = cost('快適マジックインソール')
pr('=== 伸縮ガラスクリーナー（12/12〜12/13 22:13 の取り込みまで・印つきの注文だけ）===')
for d in (D12, D13):
    block(f"sabu2 {d}", lambda r, d=d: r['adset_name'].endswith('sabu2') and r['date'] == d, {ALIAS['52592441998612']}, {d}, GC)
block('sabu2 出してからの累計（12/12 18:20〜）', lambda r: r['adset_name'].endswith('sabu2'), {ALIAS['52592441998612']}, {D12, D13}, GC)
block('主の広告A（同じ2日）', lambda r: r['ad_id'] == '52565416390412', {'52565416390412'}, {D12, D13}, GC)
block('sabu の広告A（同じ2日）', lambda r: r['ad_id'] == '52574893796212', {'52574893796212'}, {D12, D13}, GC)
pr('')
pr('=== 快適マジックインソール v4-2（12/13 11:21〜）===')
ins = S['ins']['tableData']['rows']
pr('12/13 のインソールの注文（商品で数えた・時刻は UTC 表記）: ' + '／'.join(f"{r['hour']} {r['product_variant_title']} {r['net_items_sold']}個 印={r['order_utm_content']}" for r in ins))
O = json.load(open(D + 'shop_orders_2215_raw.json', encoding='utf-8'))['data']['orders']['nodes']
for o in O:
    if any('インソール' in li['title'] for li in o['lineItems']['nodes']):
        pr(f"  注文 {o['name']} {o['createdAt']}（UTC）・{o['paymentGatewayNames']}・{o['totalPriceSet']['shopMoney']['amount']}円・道筋の記録 ready={o['customerJourneySummary']['ready']}")
iu = sum(int(r['net_items_sold']) for r in ins); inet = sum(float(r['gross_sales']) + float(r['discounts']) for r in ins)
# 印がまだ付いていない注文は、来訪の記録で決済を終えた広告に入れる（ここでは広告B）
_, sB = shop({'52592594340212'}, {D13}); _, sA = shop({'52592575454012'}, {D13})
pr(f"  来訪の記録で決済を終えたのは 広告A {sA['sessions_that_completed_checkout']}・広告B {sB['sessions_that_completed_checkout']}")
untagged_u = iu - shop({'52592575454012', '52592594340212'}, {D13})[0]['units']
untagged_n = inet - shop({'52592575454012', '52592594340212'}, {D13})[0]['net']
block('v4-2 広告A', lambda r: r['ad_id'] == '52592575454012', {'52592575454012'}, {D13}, IC)
block('v4-2 広告B（印のない今夜の1件をこちらに入れた）', lambda r: r['ad_id'] == '52592594340212', {'52592594340212'}, {D13}, IC, untagged_u, untagged_n)
block('v4-2 まとめ', lambda r: r['adset_name'] == '快適マジックインソール v4-2', {'52592575454012', '52592594340212'}, {D13}, IC, untagged_u, untagged_n)
open(D + 'insole_sabu2_1213.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
print('\n'.join(out))
