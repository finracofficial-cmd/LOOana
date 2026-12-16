# -*- coding: utf-8 -*-
"""12/16 22:27 ユーザー「なんか急にうれはじめたぞよくわかんんえーな」
今日 0時〜22:27 を時間帯ごとに「来訪×3%」の幅と比べる。数字は保存した取得結果から読む（手で写さない）。"""
import json, math, datetime
S = json.load(open('shop_h22_raw.json'))['data']
M = json.load(open('meta_h22_raw.json'))['data']['data'].splitlines()[1:]
M0 = json.load(open('../h20/meta_h20_raw.json'))['data']['data'].splitlines()[1:]
f = lambda v: float(v) if v not in ('null', '') else 0.0
def mp(rows):
    d = {}
    for l in rows:
        p = l.strip().split(','); d[int(p[1].strip('"')[:2])] = [f(x) for x in p[2:6]]
    return d
meta = mp(M); meta0 = mp(M0)
ses = {int(r['hour_of_day']): r for r in S['s']['tableData']['rows']}
odr = {int(r['hour_of_day']): r for r in S['o']['tableData']['rows']}
out = []; P = out.append
def blk(a, b):
    R = range(a, b + 1)
    s = sum(int(ses[h]['sessions']) for h in R if h in ses)
    c = sum(int(ses[h]['sessions_with_cart_additions']) for h in R if h in ses)
    k = sum(int(ses[h]['sessions_that_reached_checkout']) for h in R if h in ses)
    o = sum(int(odr[h]['orders']) for h in R if h in odr)
    n = sum(float(odr[h]['gross_sales']) + float(odr[h]['discounts']) for h in R if h in odr)
    m = [sum(meta[h][i] for h in R if h in meta) for i in range(4)]
    return s, c, k, o, n, m
P('■ 12/16 0時〜22:27（22時台は途中）')
P('時間帯｜来訪｜カート｜決済画面｜注文｜来訪×3%（幅 ±2√）｜注文÷来訪｜売上（値引後）｜広告費｜売上÷広告費｜1人呼ぶ値段｜1,000回見せる値段｜クリック率')
for nm, a, b in [('0〜12時台', 0, 12), ('13〜17時台', 13, 17), ('18〜22時台', 18, 22), ('うち19〜22時台', 19, 22), ('13〜22時台（穴＋山）', 13, 22), ('0〜22時台', 0, 22)]:
    s, c, k, o, n, m = blk(a, b); e = s * 0.03; w = 2 * math.sqrt(e)
    P(f"{nm}｜{s}｜{c}（{c/s:.1%}）｜{k}｜{o}｜{e:.1f}（{max(0,e-w):.0f}〜{e+w:.0f}）｜{o/s:.2%}｜{n:,.0f}｜{m[0]:,.0f}｜{n/m[0]:.2f}｜{m[0]/m[2]:.0f}円｜{m[0]/m[1]*1000:,.0f}円｜{m[2]/m[1]:.2%}")
# ポアソンの上側・下側
def pge(k, lam):
    return 1 - sum(math.exp(-lam) * lam ** i / math.factorial(i) for i in range(k))
def ple(k, lam):
    return sum(math.exp(-lam) * lam ** i / math.factorial(i) for i in range(k + 1))
s, c, k, o, n, m = blk(18, 22); P(''); P(f"18〜22時台: 注文 {o}・見込み {s*0.03:.1f} → この数以上 {pge(o, s*0.03):.2%}")
s, c, k, o, n, m = blk(13, 17); P(f"13〜17時台: 注文 {o}・見込み {s*0.03:.1f} → この数以下 {ple(o, s*0.03):.2%}")
s, c, k, o, n, m = blk(13, 22); P(f"13〜22時台: 注文 {o}・見込み {s*0.03:.1f} → この数以上 {pge(o, s*0.03):.0%}")
s, c, k, o, n, m = blk(0, 22); GM = 0.736
P(f"0〜22時台: 注文 {o}・見込み {s*0.03:.1f} → この数以上 {pge(o, s*0.03):.0%}｜倍率（粗利率 73.6% で置いた目安） {n*GM/m[0]:.2f}・利益（目安） {n*GM-m[0]:,.0f}円")
P(''); P('■ 1時間ごと（18時台〜）来訪｜カート｜注文｜広告費｜クリック｜着いた数')
for h in range(17, 23):
    P(f"{h}時台｜{ses[h]['sessions']}｜{ses[h]['sessions_with_cart_additions']}｜{odr.get(h,{}).get('orders','0')}｜{meta[h][0]:,.0f}｜{meta[h][2]:.0f}｜{meta[h][3]:.0f}")
P(''); P('■ Meta の「着いた数」は直近の時間が後から埋まる（20:44 の取得 → 22:27 の取得）')
for h in (19, 20):
    if h in meta0: P(f"{h}時台: クリック {meta0[h][2]:.0f} → {meta[h][2]:.0f}・着いた数 {meta0[h][3]:.0f} → {meta[h][3]:.0f}")
P('→ 21〜22時台の「着いた数」が少ないのは同じ形の途中の数字とみられる（Shopify の来訪は 21時台 100・22時台 55 で入っている）')
P(''); P('■ 18時台からの注文（商品ごと・注文｜個数）')
for r in S['p']['tableData']['rows']:
    t = r['product_title']
    if not t or t.startswith('VIP特典'): continue
    import re
    nm2 = re.sub(r'【[^】]*】', '', t).replace('LOOTY', '').strip()
    P(f"  {nm2}｜{r['orders']}｜{r['net_items_sold']}")
card = [x for x in S['orders']['nodes'] if 'shopify_payments' in x['paymentGatewayNames']]
P(''); P(f"■ 20:30 以降の注文 {len(S['orders']['nodes'])}件のうちカード {len(card)}件")
open('today_h22_1216.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
