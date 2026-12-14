# -*- coding: utf-8 -*-
"""12/14 09時台 ユーザー「尻のシートはダメってこと？もう」。車用ヒートシートクッション（12/13 16時台〜）の通算。
原価・売価は scripts/daily/w1213.py から読む。店のカートに入れる割合は o1213/an1214_out.json から読む"""
import json, re, math
src = open('../../w1213.py', encoding='utf-8').read()
COST = int(re.search(r"'車用ヒートシートクッション':(\d+)", src).group(1)); PRICE = int(re.findall(r"'車用ヒートシートクッション':(\d+)", src)[1])
GP = PRICE - COST
f = lambda s: 0.0 if s in ('null', '', None) else float(s)
rows = json.load(open('meta_heatseat_1213_1214_raw.json'))['data']['data'].splitlines()[1:]
cost = imp = clk = v3 = 0.0
for l in rows:
    c = l.strip().split(','); cost += f(c[3]); imp += f(c[4]); clk += f(c[5]); v3 += f(c[6])
s = json.load(open('shop_heatseat_1213_1214_raw.json'))['data']
vis = sum(int(r['sessions']) for r in s['s']['tableData']['rows']); cart = sum(int(r['sessions_with_cart_additions']) for r in s['s']['tableData']['rows'])
out = []; P = out.append
P(f"■ 車用ヒートシートクッション（12/13 16時台〜12/14 09時台・12/14 は途中）: 広告費 {cost:,.0f}・表示 {imp:,.0f}・クリック {clk:.0f}・クリック率 {clk/imp:.2%}・1人 {cost/clk:.0f}円・3秒まで見た {v3/imp:.1%}・見た人が押す {clk/v3:.1%}")
P(f"  来訪 {vis}・カート {cart}・注文 0｜1個の粗利 {GP:,}円")
P(f"  事故停止の線: 今の基準（粗利×3）{GP*3:,}円（残り {GP*3-cost:,.0f}）／返事待ちの案（粗利×1.5）{GP*1.5:,.0f}円（残り {GP*1.5-cost:,.0f}）")
for p in (0.05, 0.06, 0.07): P(f"  カートに入れる割合 {p:.0%} なら 来訪 {vis} でカート 0 は {(1-p)**vis:.0%}")
for m in (1.25, 1.5, 1.94):
    lam = clk * (cost/clk) * m / GP
    P(f"  倍率 {m} で売れる商品なら、{clk:.0f}クリックで見込み {lam:.1f}個・0個は {math.exp(-lam):.0%}")
open('heatseat_0915.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
