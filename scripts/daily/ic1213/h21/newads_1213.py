# -*- coding: utf-8 -*-
"""12/13 22時 ユーザー「今日新規で出した広告のいま時点の評価をしてくれ」。
入力: meta_newads_1212_1213_2200_raw.json（Meta・広告ごと・12/12〜12/13 22:00 の途中）
      shop_newads_1212_1213_2200_raw.json（Shopify・utm 別の来訪〜購入・印つきの注文・12/13 の商品別）
原価・売価は w1212.py の COST・PRICE・バリエーション別原価（VC）から読む。
線（121／145円・1.25・③ 8%・150クリック・主より1割安い）は CLAUDE.md の決まり。"""
import json, re, ast, math, collections
D = 'scripts/daily/ic1213/h21/'
W = open('scripts/daily/w1212.py', encoding='utf-8').read()
_ci, _pi, _mi = W.index('COST={'), W.index('PRICE={'), W.index('MAP={')
class _Sec(dict):
    def __init__(self, txt): self.txt = txt
    def __getitem__(self, k): return int(re.search("'" + re.escape(k) + r"':(\d+)", self.txt).group(1))
COST, PRICE = _Sec(W[_ci:_pi]), _Sec(W[_pi:_mi])
CLOTH_VC = ast.literal_eval(re.search(r"'クリア仕上げガラスクロス':(\{'黒20':7\d\d[^}]*\})", W).group(1))
M = json.load(open(D + 'meta_newads_1212_1213_2200_raw.json', encoding='utf-8'))['data']['data']
lines = M.splitlines()
cols = lines[0].split('{')[1].split('}')[0].split(',')
rows = []
for l in lines[1:]:
    v = [x.strip().strip('"') for x in re.findall(r'"[^"]*"|[^,]+', l.strip())]
    r = dict(zip(cols, v))
    for k in ('cost', 'impressions', 'link_clicks', 'action_video_view', 'offsite_conversions_fb_pixel_add_to_cart', 'offsite_conversions_fb_pixel_purchase'):
        r[k] = 0.0 if r[k] in ('null', '') else float(r[k])
    rows.append(r)
S = json.load(open(D + 'shop_newads_1212_1213_2200_raw.json', encoding='utf-8'))['data']
sess = {r['utm_content']: r for r in S['sess']['tableData']['rows']}
utm = collections.defaultdict(lambda: [0, 0.0, 0])
for r in S['utm']['tableData']['rows']:
    u = utm[(r['order_utm_content'], r['day'])]
    u[0] += int(r['orders']); u[1] += float(r['gross_sales']) + float(r['discounts']); u[2] += int(r['net_items_sold'])
# Meta の広告ID → 来訪の印（違う番号で入る広告）
ALIAS = {'52592441998612': '52592442991012'}
def agg(sel):
    t = collections.Counter()
    for r in rows:
        if sel(r):
            for k in ('cost', 'impressions', 'link_clicks', 'action_video_view', 'offsite_conversions_fb_pixel_add_to_cart', 'offsite_conversions_fb_pixel_purchase'):
                t[k] += r[k]
    return t
def band(cost, n):
    lo, hi = n - 2 * math.sqrt(n), n + 2 * math.sqrt(n)
    return cost / hi, (cost / lo if lo > 0 else float('inf'))
out = []; pr = out.append
def line(name, t, ids, day='2026-12-13'):
    c, n = t['cost'], t['link_clicks']
    s = collections.Counter()
    for i in ids:
        r = sess.get(ALIAS.get(i, i))
        if r:
            for k in ('sessions', 'sessions_with_cart_additions', 'sessions_that_reached_checkout', 'sessions_that_completed_checkout'): s[k] += int(r[k])
    o = [0, 0.0, 0]
    for i in ids:
        for d in ([day] if day else ['2026-12-12', '2026-12-13']):
            u = utm.get((ALIAS.get(i, i), d))
            if u: o = [o[0] + u[0], o[1] + u[1], o[2] + u[2]]
    lo, hi = band(c, n) if n else (float('nan'), float('nan'))
    pr(f"■ {name}")
    pr(f"  広告費 {c:,.0f}・表示 {t['impressions']:,.0f}・1,000回見せる値段 {c / t['impressions'] * 1000:,.0f}円・クリック {n:.0f}（クリック率 {n / t['impressions']:.2%}）")
    pr(f"  1人呼ぶ値段 {c / n:.0f}円（クリック数のぶれ ±2σ で {lo:.0f}〜{hi:.0f}円）・② {t['action_video_view'] / t['impressions']:.1%}・③ {n / t['action_video_view']:.1%}")
    pr(f"  Meta のカート {t['offsite_conversions_fb_pixel_add_to_cart']:.0f}・購入 {t['offsite_conversions_fb_pixel_purchase']:.0f}")
    pr(f"  Shopify（この広告の印）来訪 {s['sessions']}・カート {s['sessions_with_cart_additions']}・決済画面 {s['sessions_that_reached_checkout']}・購入 {s['sessions_that_completed_checkout']}・注文 {o[0]}件 {o[2]}個・売上 {o[1]:,.0f}")
    return c, n, o, s
# 1) 快適マジックインソール v4-2
A = agg(lambda r: r['date'] == '2026-12-13' and r['ad_id'] == '52592575454012')
B = agg(lambda r: r['date'] == '2026-12-13' and r['ad_id'] == '52592594340212')
AB = A + B
for nm, t, ids in (('快適マジックインソール v4-2 広告A（11:21〜）', A, ['52592575454012']), ('快適マジックインソール v4-2 広告B（15:47〜）', B, ['52592594340212']), ('快適マジックインソール v4-2 広告セットのまとまり', AB, ['52592575454012', '52592594340212'])):
    line(nm, t, ids)
pr(f"  取り分（広告費）A {A['cost'] / AB['cost']:.0%}・B {B['cost'] / AB['cost']:.0%}")
pr(f"  事故停止の線 9,909円 まで あと {9909 - AB['cost']:,.0f}円（購入0のまま）・12/15 朝の線 1人 121円以下で続け／145円超で止め")
pr('')
# 2) クリア仕上げガラスクロス v2
t = agg(lambda r: r['date'] == '2026-12-13' and r['ad_id'] == '52592577642612')
c, n, o, s = line('クリア仕上げガラスクロス v2（11:29〜）', t, ['52592577642612'])
prod = [r for r in S['prod']['tableData']['rows'] if r['product_title'] and 'ガラスクロス' in r['product_title']]
cg = 0.0
for r in prod:
    k = '30' if '30x30' in r['product_variant_title'] else ('黒20' if 'ブラック' in r['product_variant_title'] else '灰20')
    cg += int(r['net_items_sold']) * CLOTH_VC[k]
gp = o[1] - cg
pr(f"  今日の商品の注文 {sum(int(r['orders']) for r in prod)}件（{', '.join(r['product_variant_title'] for r in prod)}）・原価 {cg:,.0f}・粗利 {gp:,.0f}・倍率 {gp / c:.2f}・利益 {gp - c:,.0f}")
pr(f"  来た1人から残る粗利 {gp / n:.0f}円（{n:.0f}人で1注文）・1人呼ぶ値段 {c / n:.0f}円")
pr(f"  前回 v1（11/27〜29）の数字: 1,000回 10,194円・クリック率 8.16%・③ 17.2%・1人 133円・92人で1〜2注文（CLAUDE.md）")
pr('')
# 3) 車用ヒートシートクッション
t = agg(lambda r: r['date'] == '2026-12-13' and r['ad_id'] == '52592597754212')
c, n, o, s = line('車用ヒートシートクッション（16時台〜）', t, ['52592597754212'])
g1 = PRICE['車用ヒートシートクッション'] - COST['車用ヒートシートクッション']
for ratio in (1.25, 1.5):
    per = c / n * ratio
    pr(f"  今の1人呼ぶ値段で倍率 {ratio} に要る売れ方: 来た {g1 / per:.1f}人に1個（{n:.0f}人なら {n * per / g1:.2f}個・0個になる確率 {math.exp(-n * per / g1):.0%}）")
pr(f"  事故停止 {g1 * 3:,.0f}円（案 ×1.5 なら {g1 * 1.5:,.0f}円）まで あと {g1 * 3 - c:,.0f}円")
pr('')
# 4) 参考: 伸縮ガラスクリーナー sabu2（12/12 18:20〜）と同じ日の主・sabu
s2 = agg(lambda r: r['ad_id'] == '52592441998612')
c2, n2, o2, ss2 = line('参考: 伸縮ガラスクリーナー sabu2（12/12 18:20〜12/13）', s2, ['52592441998612'], day=None)
g = o2[1] - o2[2] * COST['伸縮ガラスクリーナー']
pr(f"  粗利 {g:,.0f}・倍率 {g / c2:.2f}")
for nm, i in (('主の広告A', '52565416390412'), ('sabu の広告A', '52574893796212')):
    tt = agg(lambda r, i=i: r['date'] == '2026-12-13' and r['ad_id'] == i)
    pr(f"  12/13 の{nm}: 1人 {tt['cost'] / tt['link_clicks']:.0f}円・② {tt['action_video_view'] / tt['impressions']:.1%}・③ {tt['link_clicks'] / tt['action_video_view']:.1%}・クリック率 {tt['link_clicks'] / tt['impressions']:.2%}")
pr(f"  約150クリックの判定まで あと {150 - n2:.0f}クリック・線は 92円以下で続け／112円超で止め")
open(D + 'newads_1213.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
print('\n'.join(out))
