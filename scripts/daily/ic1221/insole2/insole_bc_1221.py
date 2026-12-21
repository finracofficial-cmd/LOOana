# 12/21 16時台 ユーザー「インソールはそんな動画ふやしてだいじょうぶなの？ちなみにさっきうれた」
# 快適マジックインソール v4-2 の広告B（12/13〜）と広告C（12/18 23:27〜）を並べる。印つきの注文だけ・原価 677円/足
import json, collections
M = json.load(open('meta_insole_1213_1221_raw.json'))['data']['data'].splitlines()[1:]
S = json.load(open('shop_insole_1213_1221_raw.json'))['data']
COST, PRICE = 677, 3980
meta = collections.defaultdict(lambda: [0, 0, 0, 0])  # (ad, day) -> cost, imp, clicks, 3sec
for l in M:
    f = [x.strip().strip('"') for x in l.split(',')]
    d, ad, cost, imp, clk, v3 = f[0], f[1], f[3], f[4], f[5], f[6]
    k = (ad, d)
    for i, x in enumerate((cost, imp, clk, v3)):
        meta[k][i] += float(x) if x not in ('null', '') else 0
ID = {'52592594340212': 'B', '52593663466412': 'C'}
odr = collections.defaultdict(lambda: [0, 0, 0])  # (ad, day) -> orders, sales, pairs
for r in S['u']['tableData']['rows']:
    ad = ID.get(r['order_utm_content'])
    if not ad: continue
    g = float(r['gross_sales']); k = (ad, r['day'])
    odr[k][0] += int(r['orders']); odr[k][1] += g + float(r['discounts']); odr[k][2] += round(g / PRICE)
def win(ad, a, b):
    c = i = k = v = o = s = p = 0
    for (x, d), m in meta.items():
        if x == ad and a <= d <= b: c += m[0]; i += m[1]; k += m[2]; v += m[3]
    for (x, d), m in odr.items():
        if x == ad and a <= d <= b: o += m[0]; s += m[1]; p += m[2]
    gp = s - p * COST
    return (f"{ad} {a[5:]}〜{b[5:]}: 広告費 {c:,.0f}・表示 {i:,.0f}・クリック {k:.0f}・1人呼ぶ値段 {c/k:.0f}円・"
            f"1,000回 {c/i*1000:,.0f}円・3秒まで見た {v/i:.1%}・見た人が押す {k/v:.1%}・印つき {o}注文{p}足・"
            f"注文÷クリック {o/k:.1%}・倍率 {gp/c:.2f}・来た1人から残る粗利 {gp/k:.0f}円")
out = ['快適マジックインソール v4-2（12/21 は 16:4x までの途中）・印つきの注文だけ（カタログ全部（テスト）や印なしの注文は入らない）', '']
out += [win('B', '2026-12-13', '2026-12-18'), win('B', '2026-12-19', '2026-12-21'), win('C', '2026-12-18', '2026-12-21')]
out.append('')
for d in ('2026-12-19', '2026-12-20', '2026-12-21'):
    b, c = meta[('B', d)], meta[('C', d)]
    out.append(f"{d[5:]} 取り分 C {c[0]/(b[0]+c[0]):.0%}｜1人 B {b[0]/b[2]:.0f}円・C {c[0]/c[2]:.0f}円｜印つきの注文 B {odr[('B', d)][0]}・C {odr[('C', d)][0]}")
open('insole_bc_1221.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
