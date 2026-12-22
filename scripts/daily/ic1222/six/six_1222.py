# -*- coding: utf-8 -*-
"""12/22 12時台 ユーザー「マジックインソール、ドアポケット、クリアビュー、ワイパー、ガラスクリーナーは本日の状況も踏まえてどうする？広告追加？」「スピンスクラブーも追加したほうがいいかな広告」
6商品の広告1本ずつ: 出してから／7日（12/15〜21）／12/21／今日（12/22 0時〜12:43・途中）。
Meta（広告費・表示・クリック・3秒）＋ Shopify（印つきの来訪 → カート → 決済画面 → 完了・印つきの注文）。日中の数字なので予算の提案には使わない。"""
import json, csv, re, collections, math, io
R = '/home/user/LOOana/'
D = json.load(open('shop_h12_raw.json')); D = D.get('data', D)
def T(k): return D[k]['tableData']['rows']
def num(x): return float(x or 0)
# --- Meta 広告×日（12/19 までは保存ファイル、12/20〜22 は取り直し） ---
M = collections.defaultdict(lambda: collections.defaultdict(lambda: [0, 0, 0, 0]))   # (campaign, adset, ad, id) -> date -> cost, imp, clk, v3
for r in csv.DictReader(open(R + 'data/daily/daily_ad_video.csv', encoding='utf-8')):
    if r['date'] < '2026-11-04' or r['date'] >= '2026-12-20': continue
    M[(r['campaign'], r['adset'], r['ad'], r['ad_id'])][r['date']] = [int(r['cost']), int(r['imp']), int(r['link_clicks']), int(r['video_3s'])]
t = json.load(open('meta_ad_1220_1222_raw.json'))['data']['data'].splitlines()[1:]
for l in t:
    p = next(csv.reader(io.StringIO(l.strip())))
    d, c, s, a, i = p[:5]; v = [0 if x in ('null', '') else int(float(x)) for x in p[5:9]]
    M[(c, s, a, i)][d] = v
# --- Shopify 印つきの来訪・注文 ---
S = collections.defaultdict(lambda: collections.defaultdict(lambda: [0, 0, 0, 0]))
for r in T('u1'):
    x = S[r['utm_content']][r['day']]
    for j, k in enumerate(('sessions', 'sessions_with_cart_additions', 'sessions_that_reached_checkout', 'sessions_that_completed_checkout')): x[j] += int(float(r[k] or 0))
O = collections.defaultdict(lambda: collections.defaultdict(lambda: [0, 0, 0]))   # utm_content -> date -> orders, net, items
for r in csv.DictReader(open(R + 'data/daily/daily_utm_content.csv', encoding='utf-8')):
    O[r['utm_content']][r['date']] = [int(r['orders']), int(r['gross']) - int(r['disc']), int(r['gross'])]   # 3つ目は値引き前の売上（個数＝これ÷売価。items は VIP特典の行が混ざる）
for r in T('o1'):
    O[r['order_utm_content'] or '']['2026-12-22'] = [int(float(r['orders'])), round(num(r['gross_sales']) + num(r['discounts'])), round(num(r['gross_sales']))]
# 原価（1個）と売価
UC = {'快適マジックインソール': 0, '高見えレザードアポケット': 666, 'クリアビューレインガードフィルム': 0, 'ワイド水切りワイパー': 0, '伸縮ガラスクリーナー': 0, '電動スピンスクラバー': 2605}
src = open(R + 'scripts/product_tabs.py', encoding='utf-8').read()
g = {}; exec(src[src.index('COST = {'):src.index('PRICE = {')], g)
for k in UC: UC[k] = g['COST'].get(k, UC[k])
TARGET = [('快適マジックインソール v4', '快適マジックインソール', ['快適マジックインソール v4-2']), ('高見えレザードアポケットv2', '高見えレザードアポケット', ['高見えレザードアポケットv2']),
          ('クリアビューレインガードフィルムv2', 'クリアビューレインガードフィルム', ['クリアビューレインガードフィルムv2 - コピー']), ('ワイド水切りワイパー', 'ワイド水切りワイパー', ['ワイド水切りワイパー']),
          ('伸縮ガラスクリーナー', '伸縮ガラスクリーナー', ['伸縮ガラスクリーナー', '伸縮ガラスクリーナー sabu', '伸縮ガラスクリーナー sabu 3']), ('電動スピンスクラバー', '電動スピンスクラバー', ['電動スピンスクラバー'])]
out = []
def w(s=''): out.append(s)
def agg(m, s, o, days):
    a = [0] * 4; b = [0] * 4; c = [0] * 3
    for d in days:
        for j in range(4): a[j] += m.get(d, [0] * 4)[j]; b[j] += s.get(d, [0] * 4)[j]
        for j in range(3): c[j] += o.get(d, [0] * 3)[j]
    return a, b, c
def rng(a, b):
    import datetime
    d0 = datetime.date.fromisoformat(a); d1 = datetime.date.fromisoformat(b); r = []
    while d0 <= d1: r.append(d0.isoformat()); d0 += datetime.timedelta(1)
    return r
def line(lab, a, b, c, uc):
    if not a[0] and not b[0]: return f'    {lab}: 配信なし'
    lo = a[0] / (a[2] + 2 * math.sqrt(a[2])) if a[2] else 0; hi = a[0] / (a[2] - 2 * math.sqrt(a[2])) if a[2] > 4 else 0
    u = round(c[2] / PR); gp = c[1] - u * uc
    return (f'    {lab}: 広告費 {a[0]:,}｜見せる値段 {a[0]/a[1]*1000 if a[1] else 0:,.0f}円｜クリック率 {a[2]/a[1]*100 if a[1] else 0:.2f}%｜1人呼ぶ値段 {a[0]/a[2] if a[2] else 0:,.0f}円（ぶれ {lo:,.0f}〜{hi:,.0f}円・{a[2]}クリック）｜② {a[3]/a[1]*100 if a[1] else 0:.1f}%・③ {a[2]/a[3]*100 if a[3] else 0:.1f}%'
            f'｜来訪 {b[0]}・カート {b[1]}（{b[1]/b[0]*100 if b[0] else 0:.1f}%）・決済画面 {b[2]}・完了 {b[3]}｜印つき {c[0]}注文{u}個・売上 {c[1]:,}｜粗利÷広告費 {gp/a[0] if a[0] else 0:.2f}・来た1人から残る粗利 {gp/a[2] if a[2] else 0:,.0f}円')
w('# 12/22 12時台 6商品の広告（今日は 0時〜12:43 の途中・印つきの注文だけの粗利÷広告費）')
for camp, name, sets in TARGET:
    PR = 7980 if 'スピン' in name else 3980
    w(''); w(f'■ {name}（原価 1個 {UC[name]:,}円）')
    tot = [[0] * 4, [0] * 4, [0] * 3]
    for (c, s, a, i), m in sorted(M.items(), key=lambda kv: (kv[0][1], kv[0][2])):
        if c != camp or s not in sets: continue
        if not any(d >= '2026-12-15' for d in m): continue
        s_ = S.get(i, {}); o_ = O.get(i, {})
        w(f'  ● {s}｜広告{a}（{i}・{min(m)}〜）')
        first = min(m)
        if first >= '2026-12-12': w(line('出してから〜12/21', *agg(m, s_, o_, rng(first, '2026-12-21')), UC[name]))
        w(line('7日 12/15〜21', *agg(m, s_, o_, rng('2026-12-15', '2026-12-21')), UC[name]))
        w(line('3日 12/19〜21', *agg(m, s_, o_, rng('2026-12-19', '2026-12-21')), UC[name]))
        w(line('12/21', *agg(m, s_, o_, ['2026-12-21']), UC[name]))
        w(line('今日（途中）', *agg(m, s_, o_, ['2026-12-22']), UC[name]))
w(''); w('■ 商品ぜんぶの注文（Shopify・印の無い注文も入れる・日ごと）')
P = collections.defaultdict(lambda: collections.defaultdict(lambda: [0, 0, 0]))
for r in T('p1'):
    P[r['product_title'] or '（印なし）'][r['day']] = [int(float(r['orders'])), round(num(r['gross_sales'])), round(num(r['gross_sales']) + num(r['discounts']))]
for camp, name, sets in TARGET:
    PR = 7980 if 'スピン' in name else 3980
    key = {'高見えレザードアポケット': 'レザードアポケット', 'クリアビューレインガードフィルム': 'レインガードフィルム'}.get(name, name)
    tt = [t_ for t_ in P if key in t_]
    assert len(tt) == 1, (name, tt)
    row = []
    for d in rng('2026-12-15', '2026-12-22'):
        o_, gr, nt = P[tt[0]].get(d, [0, 0, 0]); ad = sum(m.get(d, [0])[0] for (c, s_, a, i), m in M.items() if c == camp)
        u = round(gr / PR); gp = nt - u * UC[name]
        row.append(f'{d[5:]} {o_}注文{u}個・広告費 {ad:,}・粗利÷広告費 {gp/ad if ad else 0:.2f}')
    w(f'  {name}: ' + '｜'.join(row))
open('six_1222.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
