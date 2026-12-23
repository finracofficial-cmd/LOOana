# -*- coding: utf-8 -*-
"""12/23 15:2x までの今日（途中）と、この3日の数字。車まわりを2つに分けた特徴も。"""
import json, math, statistics as st, io, contextlib
with contextlib.redirect_stdout(io.StringIO()): exec(open('/home/user/LOOana/scripts/daily/ic1223/ctrcvr/ctrcvr_1223.py', encoding='utf-8').read())
out2 = []
def P2(s=''): print(s); out2.append(s)
D = json.load(open('/home/user/LOOana/scripts/daily/ic1223/ctrcvr/shop_1520_raw.json'))['data']
C = W['g']['COST']; nm = W['nm']; VAR = {'ピュアホワイト': 757, 'ミントグリーン': 757, 'セージグリーン': 757, 'マットブラック': 740, 'ピンク': 740}
sale = cogs = units = 0
for r in D['p']['tableData']['rows']:
    if not r['product_title'] or 'VIP特典' in r['product_title']: continue
    x = nm(r['product_title']); q = int(r['net_items_sold'])
    if x == '優先配送': c = 0
    elif x == 'ナノガラス脱毛パッド': c = VAR[r['product_variant_title']]
    else: c = C[x]
    sale += int(r['gross_sales']) + int(r['discounts']); cogs += q * c; units += q if x != '優先配送' else 0
ad = sum(float(l.rsplit(',', 4)[1]) for l in json.load(open('/home/user/LOOana/scripts/daily/ic1223/ctrcvr/meta_1520_raw.json'))['data']['data'].splitlines()[1:])
clk = sum(int(l.rsplit(',', 4)[3]) for l in json.load(open('/home/user/LOOana/scripts/daily/ic1223/ctrcvr/meta_1520_raw.json'))['data']['data'].splitlines()[1:])
imp = sum(int(l.rsplit(',', 4)[2]) for l in json.load(open('/home/user/LOOana/scripts/daily/ic1223/ctrcvr/meta_1520_raw.json'))['data']['data'].splitlines()[1:])
H = [(int(r['hour_of_day']), int(r['sessions']), int(r['sessions_with_cart_additions'])) for r in D['h']['tableData']['rows']]
O = {int(r['hour_of_day']): int(r['orders']) for r in D['o']['tableData']['rows']}
tot_o = sum(O.values())
P2(f'12/23 0時〜15:2x（途中）: {tot_o}注文・{units}個・売上 {sale:,}・原価 {cogs:,}・粗利 {sale-cogs:,}・広告費 {ad:,.0f}・利益 {sale-cogs-ad:+,.0f}・倍率 {(sale-cogs)/ad:.2f}・1件売る広告費 {ad/tot_o:,.0f}・1人 {ad/clk:.0f}円・1,000回 {ad/imp*1000:,.0f}円・CTR {clk/imp:.2%}')
for lab, a, b in (('0〜11時台', 0, 11), ('12時〜15:2x', 12, 15), ('全部', 0, 15)):
    s = sum(x[1] for x in H if a <= x[0] <= b); c = sum(x[2] for x in H if a <= x[0] <= b); o = sum(v for k, v in O.items() if a <= k <= b)
    P2(f'  {lab}: 来た人 {s}・カート {c}（{c/s:.1%}）・注文 {o}（来た100人 {o/s*100:.2f}件）')
P2('\n車まわり14本を使い方で2つに（分け方は Claude の判断・最初の14日の真ん中）')
wash = ['伸縮ガラスクリーナー', '伸縮ワックス洗車ブラシ', 'ワイド水切りワイパー', '2WAY防眩サンバイザー', 'ワイパーリフレッシュツール', 'クリアビューレインガードフィルム', '油膜除去＆撥水ガラスクリーナー']
car = [r for r in R2 if r['kind'] == '車まわり']; assert len(car) == 14
for lab, rs in (('洗う・拭く・見えやすくする', [r for r in car if r['x'] in wash]), ('置く・掛ける・固定・明かり', [r for r in car if r['x'] not in wash])):
    m = lambda f: st.median(r[f] for r in rs)
    P2(f"  {lab} {len(rs)}本（当たり {sum(r['nh'] >= 1 for r in rs)}）: 見た人が押す {m('v3'):.1%}・来た100人 {m('u100'):.1f}個・1人 {m('cpc'):.0f}円・残る粗利 {m('gpc'):.0f}円・倍率 {m('rat'):.2f}")
b = lambda f: [r for r in R2 if f(r)]
for lab, rs in (('買われる側（4.3個以上）', b(lambda r: r['u100'] >= mu)), ('買われない側', b(lambda r: r['u100'] < mu)), ('押される側（8%以上）', b(lambda r: r['v3'] >= mv)), ('押されない側', b(lambda r: r['v3'] < mv))):
    P2(f"  {lab} {len(rs)}本: 当たり {sum(r['nh'] >= 1 for r in rs)}本・倍率の真ん中 {st.median(r['rat'] for r in rs):.2f}・1.25以上 {sum(r['rat'] >= 1.25 for r in rs)}本")
open('/home/user/LOOana/scripts/daily/ic1223/ctrcvr/now_1223.txt', 'w', encoding='utf-8').write('\n'.join(out2) + '\n')
