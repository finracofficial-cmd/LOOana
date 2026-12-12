# -*- coding: utf-8 -*-
"""12/12 11時ごろ ユーザー「チェアは止めるべき？」: 姿勢サポートチェア（12/08 15:24 再開・旧キャンペーン 6950740700608・8,000円/日）
入力: meta_chair_1208_1212_raw.json（Meta・日ごと・12/12 は途中）・shop_chair_1208_1212_raw.json（Shopify: p=商品の売上・u=印つきの注文・s=印つきの来訪）
原価は scripts/product_tabs.py の COST。数字はここに書かない"""
import json, math, os, sys, io, contextlib, re
os.chdir(os.path.dirname(os.path.abspath(__file__)))
out = []
def P(s=''): print(s); out.append(s)
src = open('../../../product_tabs.py', encoding='utf-8').read()
m = re.search(r"'姿勢サポートチェア'\s*:\s*(\d+)", src); COSTU = int(m.group(1))
M = {}
for l in json.load(open('meta_chair_1208_1212_raw.json'))['data']['data'].splitlines()[1:]:
    q = l.strip().split(','); f = lambda s: 0.0 if s in ('null', '') else float(s)
    M[q[0]] = dict(cost=f(q[3]), imp=f(q[4]), clk=f(q[5]), atc=f(q[6]), pur=f(q[7]))
S = json.load(open('shop_chair_1208_1212_raw.json'))['data']
SAL = {r['day']: r for r in S['p']['tableData']['rows']}
SES = {r['day']: r for r in S['s']['tableData']['rows']}
days = sorted(M); TD = days[-1]
P(f'■ 姿勢サポートチェア（原価 {COSTU:,}円）日ごと')
tot = dict(cost=0, clk=0, units=0, orders=0, sales=0)
for d in days:
    a = M[d]; s = SAL.get(d); se = SES.get(d, {})
    units = int(s['net_items_sold']) if s else 0; orders = int(s['orders']) if s else 0
    sales = (float(s['gross_sales']) + float(s['discounts'])) if s else 0
    gp = sales - units * COSTU
    tot['cost'] += a['cost']; tot['clk'] += a['clk']; tot['units'] += units; tot['orders'] += orders; tot['sales'] += sales
    P(f"  {d[5:]}{'（途中）' if d == TD else ''}: 広告費 {a['cost']:,.0f}・クリック {a['clk']:.0f}（1人 {a['cost']/a['clk']:.0f}円）・来訪 {se.get('sessions','0')}・カート {se.get('sessions_with_cart_additions','0')}・注文 {orders}件 {units}個・粗利 {gp:,.0f}・倍率 {gp/a['cost']:.2f}")
gp = tot['sales'] - tot['units'] * COSTU
P(f"  通算（12/08 15:24〜{TD[5:]} 途中）: 広告費 {tot['cost']:,.0f}・クリック {tot['clk']:.0f}・1人呼ぶ値段 {tot['cost']/tot['clk']:.0f}円・{tot['orders']}注文 {tot['units']}個・売上 {tot['sales']:,.0f}・粗利 {gp:,.0f}・倍率 {gp/tot['cost']:.2f}・利益 {gp-tot['cost']:,.0f}")
rpc = gp / tot['clk']; cpc = tot['cost'] / tot['clk']
P(f"  来た1人から残る粗利 {rpc:.0f}円 ↔ 1人呼ぶ値段 {cpc:.0f}円（倍率 1.25 に要る1人呼ぶ値段 {rpc/1.25:.0f}円以下）")
# 最後の注文のあと
last = max(d for d in days if d in SAL)
after = [d for d in days if d > last]
P(f"  最後に売れた日 {last[5:]} のあと（{'・'.join(x[5:] for x in after)}）: 広告費 {sum(M[d]['cost'] for d in after):,.0f}・クリック {sum(M[d]['clk'] for d in after):.0f}・来訪 {sum(int(SES[d]['sessions']) for d in after if d in SES)}・カート {sum(int(SES[d]['sessions_with_cart_additions']) for d in after if d in SES)}・注文 0")
# 7日判定（12/08〜12/14）まで続けた場合
BUD = 8000
rest_today = max(0, BUD - M[TD]['cost']); rest = rest_today + BUD * 2
need_gp = 1.25 * (tot['cost'] + rest); gpu = gp / tot['units']
need_units = math.ceil((need_gp - gp) / gpu)
lam = rest / cpc * (tot['units'] / tot['clk'])
p_ge = 1 - sum(math.exp(-lam) * lam ** k / math.factorial(k) for k in range(need_units))
P(f"■ 7日判定（12/08〜12/14・12/15 朝）まで続けた場合: 残りの広告費 約{rest:,.0f}（日予算 {BUD:,} で計算）")
P(f"  倍率 1.25 に届くには あと {need_units}個（1個の粗利 {gpu:,.0f}円）。これまでの売れ方なら残りで {lam:.1f}個＝届く確率 {p_ge:.2%}")
P(f"  これまでの売れ方が続いた場合の残りの利益の見込み: {rest/cpc*rpc - rest:,.0f}円")
open('chair_1212.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
