# 12/19 13時: 弱い広告セットの「印つきの倍率（3日）」と「倍率 1.25 に要る1人呼ぶ値段」
# 原価は product_tabs.py の COST（1個の原価・色の差は入れていない目安）。1個の数は 印つきの売上 ÷ 売価
import json, csv, collections, datetime, re, ast
exec(open('swing_1219.py', encoding='utf-8').read().split('D = json.load')[0])   # grab・COST・PRICE を同じ読み方で使う
src2 = open('/home/user/LOOana/scripts/daily/ic1219/bad3/bad3_1219.py', encoding='utf-8').read()
AS = eval(src2[src2.index('AS = [') + 5: src2.index(']\nnum =') + 1])
D = json.load(open('shop_1205_1219_raw.json'))['data']
exec(open('adset_days_1219.py', encoding='utf-8').read().split('sess = collections')[0].split("D = json.load")[1].split('\n', 1)[1])  # meta を作る
PROD = {'伸縮ガラスクリーナー sabu': '伸縮ガラスクリーナー', '伸縮ガラスクリーナー（主）': '伸縮ガラスクリーナー', 'ナノガラス脱毛パッド２冬テスト': 'ナノガラス脱毛パッド',
        'ナノガラス脱毛パッド２': 'ナノガラス脱毛パッド', '高見えレザードアポケット v2': '高見えレザードアポケット', '快適マジックインソール v4-2': '快適マジックインソール',
        'ワイド水切りワイパー': 'ワイド水切りワイパー'}
sess = collections.defaultdict(lambda: [0] * 4); F = ['sessions', 'sessions_with_cart_additions', 'sessions_that_reached_checkout', 'sessions_that_completed_checkout']
for r in D['s']['tableData']['rows']:
    for name, _, keys in AS:
        if (r['utm_campaign'], r['utm_content']) in keys:
            for i, f in enumerate(F): sess[(name, r['day'])][i] += int(r[f])
odr = collections.defaultdict(lambda: [0, 0.0, 0.0])
for r in D['u']['tableData']['rows']:
    for name, _, keys in AS:
        if (r['order_utm_campaign'], r['order_utm_content']) in keys:
            o = odr[(name, r['day'])]; o[0] += int(r['orders']); o[1] += float(r['gross_sales']) + float(r['discounts']); o[2] += float(r['gross_sales'])
def win(name, d0, d1):
    ds = [d for d in sorted({k[1] for k in meta}) if d0 <= d <= d1]
    p = PROD[name]; c1, pr1 = COST[next(k for k in COST if k == p or k in p)], PRICE[next(k for k in PRICE if k == p or k in p)]
    sp = sum(meta[(name, d)][0] for d in ds); clk = sum(meta[(name, d)][2] for d in ds)
    vis = sum(sess[(name, d)][0] for d in ds); o = sum(odr[(name, d)][0] for d in ds)
    net = sum(odr[(name, d)][1] for d in ds); units = sum(odr[(name, d)][2] for d in ds) / pr1
    gp = net - units * c1
    return sp, clk, vis, o, gp
out = []
for name, (a0, a1), (b0, b1) in [
    ('伸縮ガラスクリーナー sabu', ('2026-12-17', '2026-12-19'), ('2026-12-05', '2026-12-16')),
    ('伸縮ガラスクリーナー（主）', ('2026-12-17', '2026-12-19'), ('2026-12-05', '2026-12-16')),
    ('ナノガラス脱毛パッド２冬テスト', ('2026-12-17', '2026-12-19'), ('2026-12-06', '2026-12-16')),
    ('ナノガラス脱毛パッド２', ('2026-12-17', '2026-12-19'), ('2026-12-05', '2026-12-16')),
    ('高見えレザードアポケット v2', ('2026-12-17', '2026-12-19'), ('2026-12-14', '2026-12-19')),
    ('快適マジックインソール v4-2', ('2026-12-17', '2026-12-19'), ('2026-12-13', '2026-12-19')),
    ('ワイド水切りワイパー', ('2026-12-17', '2026-12-19'), ('2026-12-05', '2026-12-16'))]:
    sp, clk, vis, o, gp = win(name, a0, a1)
    bsp, bclk, bvis, bo, bgp = win(name, b0, b1)
    keep = bgp / bvis if bvis else 0      # 来た1人から残る粗利（印つきの注文だけ・比べる元の期間）
    out.append(f"{name}: 3日（12/17〜12/19途中）広告費 {sp:,.0f}・1人 {sp/clk:,.0f}円・来訪 {vis}・印つき {o}注文・印つきの倍率 {gp/sp:.2f}"
               f"｜比べる元（{b0[5:]}〜{b1[5:]}）来た1人から残る粗利 {keep:,.0f}円 → 倍率 1.25 に要る1人呼ぶ値段 {keep/1.25:,.0f}円以下（来訪 {bvis}・{bo}注文）")
open('lines_1219.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
