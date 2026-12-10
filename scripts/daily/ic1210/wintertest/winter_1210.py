# -*- coding: utf-8 -*-
"""12/10 16:1x ユーザー「冬テストのパフォーマンスは結論どうなのよ」
ナノガラス脱毛パッド２冬テスト（広告 52591064841012・12/06 15:28〜）↔ 今の広告A（6982375685008・ナノガラス脱毛パッド２）を同じ日で並べる。
売上は Shopify の utm_content（広告の印）つきの注文だけ（印のない注文はどちらにも入らない）。原価は色ごと（白・緑 757／黒・ピンク 740）。12/10 は 16:1x までの途中。"""
import json, math, collections
U = json.load(open('shop_utm_daily_1201_1210_raw.json'))['data']; V = json.load(open('shop_utm_variant_1206_1210_raw.json'))['data']
M = json.load(open('meta_nano_adset_daily_1201_1210_raw.json'))['data']['data'][1:]
COST = {'ピュアホワイト': 757, 'セージグリーン': 757, 'マットブラック': 740, 'ベイビーピンク': 740}
out = []
def pr(s=''): print(s); out.append(s)
W, A = '52591064841012', '6982375685008'; NAME = {W: 'ナノガラス脱毛パッド２冬テスト', A: 'ナノガラス脱毛パッド２'}
sh = collections.defaultdict(lambda: [0, 0.0, 0])  # (content, day) -> orders, sales, lines
for r in U['u']['tableData']['rows']:
    x = sh[(r['order_utm_content'], r['day'])]; x[0] += int(r['orders']); x[1] += float(r['gross_sales']) + float(r['discounts']); x[2] += int(r['net_items_sold'])
me = collections.defaultdict(lambda: [0.0, 0, 0, 0, 0, 0])
for d, a, c, im, cl, atc, pu, vv in M:
    x = me[(a, d)]; x[0] += c or 0; x[1] += im or 0; x[2] += cl or 0; x[3] += atc or 0; x[4] += pu or 0; x[5] += vv or 0
def cogs(rows):
    q = c = 0
    for r in rows:
        v = r['product_variant_title']
        if r['product_title'] and 'ナノガラス脱毛パッド' in r['product_title']: q += int(r['net_items_sold']); c += int(r['net_items_sold']) * COST[v]
    return q, c
qw, cw = cogs(V and json.load(open('shop_utm_daily_1201_1210_raw.json'))['data']['v']['tableData']['rows']); qa, ca = cogs(V['a']['tableData']['rows'])
qw2, cw2 = cogs(V['w2']['tableData']['rows']); qa2, ca2 = cogs(V['a2']['tableData']['rows'])
D = ['2026-12-06', '2026-12-07', '2026-12-08', '2026-12-09', '2026-12-10']
def tot(k, days):
    o = sum(sh[(k, d)][0] for d in days); s = sum(sh[(k, d)][1] for d in days)
    m = [sum(me[(NAME[k], d)][i] for d in days) for i in range(6)]
    return o, s, m
pois_ge = lambda k, lam: 1 - sum(math.exp(-lam + i * math.log(lam) - math.lgamma(i + 1)) for i in range(k))
pois_le = lambda k, lam: sum(math.exp(-lam + i * math.log(lam) - math.lgamma(i + 1)) for i in range(k + 1))
pr('■ 日ごと（広告費・クリック・1人呼ぶ値段｜印つきの注文・売上）')
for k in (W, A):
    pr(f'  {NAME[k]}')
    for d in D:
        m = me[(NAME[k], d)]; x = sh[(k, d)]
        pr(f"    {d[5:]}: 広告費 {m[0]:,.0f}・クリック {m[2]}（1人 {m[0]/max(1,m[2]):.0f}円）・Meta カート {m[3]}・購入 {m[4]}｜印つき {x[0]}注文・{x[1]:,.0f}円")
pr('■ 通算（12/06〜12/10 16:1x）')
res = {}
for k, q, c in ((W, qw, cw), (A, qa, ca)):
    o, s, m = tot(k, D); gp = s - c
    res[k] = (o, s, m, gp)
    pr(f"  {NAME[k]}: 広告費 {m[0]:,.0f}・クリック {m[2]}（1人 {m[0]/m[2]:.0f}円）・CPM {m[0]/m[1]*1000:,.0f}・クリック率 {m[2]/m[1]:.2%}・②3秒まで見た {m[5]/m[1]:.1%}・③見た人が押す {m[2]/m[5]:.1%}｜印つき {o}注文 {q}個・売上 {s:,.0f}・原価 {c:,.0f}・粗利 {gp:,.0f}｜倍率 {gp/m[0]:.2f}・利益 {gp-m[0]:+,.0f}・注文÷クリック {o/m[2]:.2%}・1注文の広告費 {m[0]/o:,.0f}円・来た1人から残る粗利 {gp/m[2]:.0f}円")
ow, sw, mw, gw = res[W]; oa, sa, ma, ga = res[A]
ra = oa / ma[2]
pr(f"  冬テストが今の広告A と同じ買われ方（注文÷クリック {ra:.2%}）なら 見込み {mw[2]*ra:.1f}件 → 実際 {ow}件・この数以上になる確率 {pois_ge(ow, mw[2]*ra):.1%}")
pool = (ow + oa) / (mw[2] + ma[2]); pr(f"  2つを合わせた買われ方（{pool:.2%}）なら 見込み {mw[2]*pool:.1f}件・この数以上 {pois_ge(ow, mw[2]*pool):.1%}")
pr('■ 前半（12/06〜08）と後半（12/09〜10）')
for lbl, days, cw_, ca_ in (('12/06〜08', D[:3], cw - cw2, ca - ca2), ('12/09〜10', D[3:], cw2, ca2)):
    for k, c in ((W, cw_), (A, ca_)):
        o, s, m = tot(k, days); gp = s - c
        pr(f"  {lbl} {NAME[k]}: 広告費 {m[0]:,.0f}・クリック {m[2]}（1人 {m[0]/m[2]:.0f}円）・印つき {o}注文・注文÷クリック {o/m[2]:.2%}・倍率 {gp/m[0]:.2f}・利益 {gp-m[0]:+,.0f}")
o1, s1, m1 = tot(W, D[:3]); o2, s2, m2 = tot(W, D[3:]); oa2_, sa2_, ma2_ = tot(A, D[3:])
pr(f"  冬テストの後半: 前半と同じ買われ方（{o1/m1[2]:.2%}）なら 見込み {m2[2]*o1/m1[2]:.1f}件 → 実際 {o2}件・この数以下 {pois_le(o2, m2[2]*o1/m1[2]):.1%}｜今の広告A の後半の買われ方（{oa2_/ma2_[2]:.2%}）なら 見込み {m2[2]*oa2_/ma2_[2]:.1f}件・この数以下 {pois_le(o2, m2[2]*oa2_/ma2_[2]):.0%}")
pr('■ 7日判定（12/13 朝・12/06〜12/12）までに要る数')
per_day = sum(me[(NAME[W], d)][0] for d in D[1:4]) / 3; rest_today = max(0, per_day - me[(NAME[W], D[4])][0]); spend7 = mw[0] + rest_today + per_day * 2
gp_o = gw / ow; cl_rest = (rest_today + per_day * 2) / (mw[0] / mw[2])
for line_ in (1.25, ga / ma[0]):
    need = (line_ * spend7 - gw) / gp_o; k = max(0, math.ceil(need))
    pr(f"  倍率 {line_:.2f} に届くには: 7日の広告費の見込み {spend7:,.0f}（今 {mw[0]:,.0f}＋残り {rest_today + per_day*2:,.0f}・約{cl_rest:.0f}クリック）→ あと {need:.1f}注文＝{k}件以上｜今の広告A の買われ方（{ra:.2%}）なら見込み {cl_rest*ra:.1f}件・届く確率 {pois_ge(k, cl_rest*ra):.0%}／冬テストの5日の買われ方（{ow/mw[2]:.2%}）なら {cl_rest*ow/mw[2]:.1f}件・{pois_ge(k, cl_rest*ow/mw[2]):.0%}")
pr(f"  冬テストの買われ方が今の広告A と同じ（{ra:.2%}）で 1人 {mw[0]/mw[2]:.0f}円 のままなら 倍率 {gp_o*ra/(mw[0]/mw[2]):.2f}")
pr('■ 商品全体（印の有無を問わない・ナノガラス脱毛パッドを含む注文）と広告費')
for r in U['all']['tableData']['rows']:
    d = r['day']; c = sum(me[(n, d)][0] for n in NAME.values())
    pr(f"  {d[5:]}: {r['orders']}注文 {r['net_items_sold']}個 {float(r['gross_sales'])+float(r['discounts']):,.0f}円・広告費 {c:,.0f}（うち冬テスト {me[(NAME[W], d)][0]:,.0f}）")
open('winter_1210.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
