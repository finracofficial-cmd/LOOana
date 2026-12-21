# 12/21 16時台 ユーザー「ドアポケットはなんでよくなったんだろう？」
# 高見えレザードアポケット v2 を 広告A だけの4日（12/15〜12/18）↔ 広告B を足したあと（12/19〜12/21途中）で並べる
import json, collections, math
COST = 666  # 原価（5色とも・CLAUDE.md の出稿記録）
M = json.load(open('meta_door_ads_1214_1221_raw.json'))['data']['data'].splitlines()[1:]
ad = collections.defaultdict(lambda: [0.0]*6)   # (day, ad) -> cost, imp, clk, v3, cart, pur
for l in M:
    p = [x.strip().strip('"') for x in l.strip().split(',')]
    k = (p[0], p[1]); v = [float(x) if x not in ('null', '') else 0.0 for x in p[3:]]
    for i in range(6): ad[k][i] += v[i]
S = json.load(open('shop_door_1214_1221_raw.json'))['data']
prod = {r['day']: r for r in S['p']['tableData']['rows'] if r['order_utm_campaign'] == '52592748435012'}
tag = collections.defaultdict(int)
for r in S['u']['tableData']['rows']:
    if r['order_utm_content'] != 'Facebook_UA': tag[(r['day'], r['order_utm_content'])] += int(r['orders'])
ses = collections.defaultdict(lambda: [0, 0, 0])
for r in S['s']['tableData']['rows']:
    if r['utm_content'] in ('52592748447212', '52593667485212'):
        ses[r['day']][0] += int(r['sessions']); ses[r['day']][1] += int(r['sessions_with_cart_additions']); ses[r['day']][2] += int(r['sessions_that_completed_checkout'])
days = ['2026-12-%02d' % d for d in range(15, 22)]
out = ['高見えレザードアポケット v2（この広告の印つきの注文・原価 666円・12/21 は 16時台までの途中）', '']
out.append('日付｜広告費｜クリック｜1人呼ぶ値段｜3秒まで見た｜見た人が押す｜来訪（印）｜カート｜購入｜個数｜倍率')
def row(name, c, imp, clk, v3, sess, cart, done, units, sales):
    return (f"{name}｜{c:,.0f}｜{clk:.0f}｜{c/clk:.0f}円｜{v3/imp:.1%}｜{clk/v3:.1%}｜{sess}｜{cart}｜{done}｜{units}｜"
            + (f"{(sales - units*COST)/c:.2f}" if c else '-'))
T = {}
for d in days:
    c = sum(ad[(d, a)][0] for a in 'AB'); imp = sum(ad[(d, a)][1] for a in 'AB'); clk = sum(ad[(d, a)][2] for a in 'AB'); v3 = sum(ad[(d, a)][3] for a in 'AB')
    r = prod.get(d); units = int(r['net_items_sold']) if r else 0; sales = (float(r['gross_sales']) + float(r['discounts'])) if r else 0
    out.append(row(d[5:], c, imp, clk, v3, *ses[d], units, sales)); T[d] = (c, imp, clk, v3, *ses[d], units, sales)
def per(ds, label):
    s = [sum(T[d][i] for d in ds) for i in range(9)]
    out.append(row(label, *s)); return s
out.append('')
b = per(days[:4], '前 12/15〜18（A だけ）'); a = per(days[4:], '後 12/19〜21（A＋B）'); a2 = per(days[4:6], '後 12/19〜20（終日）')
out.append('')
out.append('広告ごと（12/19〜12/21途中）: 広告費｜表示1,000回の値段｜クリック｜1人呼ぶ値段｜3秒まで見た｜見た人が押す｜印つきの注文')
for a_ in 'AB':
    c = sum(ad[(d, a_)][0] for d in days[4:]); imp = sum(ad[(d, a_)][1] for d in days[4:]); clk = sum(ad[(d, a_)][2] for d in days[4:]); v3 = sum(ad[(d, a_)][3] for d in days[4:])
    o = sum(tag[(d, {'A': '52592748447212', 'B': '52593667485212'}[a_])] for d in days[4:])
    out.append(f"  広告{a_}: {c:,.0f}｜{c/imp*1000:,.0f}円｜{clk:.0f}｜{c/clk:.0f}円｜{v3/imp:.1%}｜{clk/v3:.1%}｜{o}件")
out.append('')
# 買われ方: 前の「クリックあたりの注文」で後を見込む
ob = sum(tag[(d, '52592748447212')] for d in days[:4]); cb = b[2]
for label, ds in (('後 12/19〜21', days[4:]), ('12/20 だけ', ['2026-12-20']), ('12/19＋12/21', ['2026-12-19', '2026-12-21'])):
    o = sum(tag[(d, x)] for d in ds for x in ('52592748447212', '52593667485212')); c = sum(T[d][2] for d in ds); e = ob / cb * c
    pge = 1 - sum(math.exp(-e) * e**k / math.factorial(k) for k in range(o))
    out.append(f"{label}: 印つきの注文 {o}件／クリック {c:.0f}（前の割合 {ob}/{cb:.0f} なら見込み {e:.1f}件・この数以上 {pge:.1%}）")
gpc = (b[8] - b[7]*COST) / b[2]
out.append(f"前の買われ方（来た1人から残る粗利 {gpc:.0f}円）なら: 1人 {b[0]/b[2]:.0f}円で倍率 {gpc/(b[0]/b[2]):.2f}・{a[0]/a[2]:.0f}円で {gpc/(a[0]/a[2]):.2f}")
open('door_why_1221.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
