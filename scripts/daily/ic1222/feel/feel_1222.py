# -*- coding: utf-8 -*-
"""12/22 15時台 ユーザー「感覚と支持されてる事がなんか違う」「高見えレザーとか売れてないのに広告入れない理由がわからない、この2日だと売れてなくない？」
商品ごとに、この2日（12/21 終日＋12/22 途中）と、その前の7日（12/14〜12/20）・7日（12/15〜12/21）を並べる。
・1人呼ぶ値段・来た1人から残る粗利・赤字の日数・「いちばん良かった1日を除くと」も出す（日ごとの商品の粗利は product_tabs の series・12/22 は Shopify の途中の数字）。
日中の数字なので予算の提案には使わない。出力 feel_1222.txt"""
import csv, sys, collections, datetime, math, json, io, re
R = '/home/user/LOOana/'; H = R + 'scripts/daily/ic1222/feel/'
src = open(R + 'scripts/product_tabs.py', encoding='utf-8').read()
g = dict(csv=csv, sys=sys, collections=collections, datetime=datetime, SALES=R + 'data/daily/daily_sales.csv', AD=R + 'data/daily/daily_ad.csv', SNAP=R + 'data/budget-snapshots.csv', INTO=None)
exec(src[src.index('COST = {'):src.index('# ---- スタイル ----')], g); exec(src[src.index('def _mixed_qty'):src.index('def block(')], g)
D = lambda s, k: (datetime.date.fromisoformat(s) + datetime.timedelta(k)).isoformat()
NAMES = ['ナノガラス脱毛パッド', '伸縮ガラスクリーナー', 'ソーラー充電式トランクセンサーライト', '油膜除去＆撥水ガラスクリーナー', 'W固定スマホ車載ホルダー', 'スマートノーズEMS美顔器', '高見えレザードアポケット', '電動スピンスクラバー', 'ホットビューラー', '快適マジックインソール', 'ワイド水切りワイパー', '4-in-1マルチクリーナー', 'クリアビューレインガードフィルム']
CP = {'高見えレザードアポケットv2': '高見えレザードアポケット', 'スマートノーズEMS美顔器v2': 'スマートノーズEMS美顔器', 'クリアビューレインガードフィルムv2': 'クリアビューレインガードフィルム', '快適マジックインソール v4': '快適マジックインソール'}
PP = {n: {r['date']: r for r in g['series'](n)} for n in NAMES}
# クリック（Meta・キャンペーン単位）と今日の広告費
clk = collections.defaultdict(int); cost = collections.defaultdict(float)
for r in csv.DictReader(open(R + 'data/daily/daily_ad_video.csv', encoding='utf-8')):
    k = CP.get(r['campaign'], r['campaign']); clk[(k, r['date'])] += int(float(r['link_clicks'] or 0)); cost[(k, r['date'])] += float(r['cost'] or 0)
T = '2026-12-22'
for l in json.load(open(H + 'meta_ad_1221_1222_1537_raw.json'))['data']['data'].splitlines()[1:]:
    p = next(csv.reader(io.StringIO(l.strip())))
    if p[0] == T: k = CP.get(p[1], p[1]); cost[(k, T)] += float(p[5]); clk[(k, T)] += int(p[7]) if p[7] not in ('null', '') else 0
short = lambda t: re.sub(r'【[^】]*】', '', t).replace('LOOTY', '').strip()
VAR = {('ナノガラス脱毛パッド', 'ピュアホワイト'): 757, ('ナノガラス脱毛パッド', 'セージグリーン'): 757, ('ナノガラス脱毛パッド', 'マットブラック'): 740, ('ナノガラス脱毛パッド', 'ローズピンク'): 740}
sh = json.load(open(H + 'shop_prod_utm_1220_1222_raw.json'))['data']; TD = collections.defaultdict(lambda: [0, 0, 0.0, 0.0]); OD = collections.defaultdict(int)
for r in sh['p']['tableData']['rows']:
    if not r['product_title'] or 'VIP' in r['product_title']: continue
    s = short(r['product_title']); OD[(s, r['day'])] += int(r['orders'])
    if r['day'] == T:
        u = int(r['net_items_sold']); c = VAR.get((s, r['product_variant_title']), g['COST'].get(s)); assert c, (s, r['product_variant_title'])
        a = TD[s]; a[0] += int(r['orders']); a[1] += u; a[2] += float(r['gross_sales']) + float(r['discounts']); a[3] += u * c
def day(n, d):
    if d == T: a = TD.get(n, [0, 0, 0.0, 0.0]); return cost[(n, d)], a[2] - a[3], a[2]
    r = PP[n].get(d); return (r['ad'], r['sales'] - (r['cost'] or 0), r['sales']) if r else (0, 0, 0)
out = []; O = out.append
O('■ 商品ごと: この2日（12/21 終日＋12/22 の15時台まで）｜その前の7日（12/14〜12/20）。倍率＝粗利÷広告費（商品の全部の注文・決済手数料の前）')
W7 = [D('2026-12-14', k) for k in range(7)]; W2 = ['2026-12-21', T]; res = {}
for n in NAMES:
    f = lambda ds: [sum(x) for x in zip(*[day(n, d) for d in ds])]
    a2, g2, s2 = f(W2); a7, g7, s7 = f(W7); c2 = sum(clk[(n, d)] for d in W2); c7 = sum(clk[(n, d)] for d in W7)
    days = [(d, *day(n, d)) for d in W7 + W2 if day(n, d)[0] >= 1000]; red = [d for d, a, gp, s in days if gp < a]
    best = max(days, key=lambda x: x[2] - x[1]); ax = sum(a for d, a, gp, s in days if d != best[0]); gx = sum(gp for d, a, gp, s in days if d != best[0])
    res[n] = dict(a2=a2, g2=g2, c2=c2, a7=a7, g7=g7, c7=c7)
    O(f"  {n}: この2日 広告費 {a2:,.0f}・{c2}人・1人 {a2/c2 if c2 else 0:.0f}円・残る粗利 {g2/c2 if c2 else 0:.0f}円・倍率 {g2/a2 if a2 else 0:.2f}・利益 {g2-a2:+,.0f}｜前の7日 {a7:,.0f}・{c7}人・1人 {a7/c7 if c7 else 0:.0f}円・残る粗利 {g7/c7 if c7 else 0:.0f}円・倍率 {g7/a7 if a7 else 0:.2f}・利益 {g7-a7:+,.0f}｜赤字の日 {len(red)}/{len(days)}（{'・'.join(d[5:] for d in red)}）｜いちばん良かった日 {best[0][5:]} を除くと {gx/ax if ax else 0:.2f}")
ta, tg = sum(r['a2'] for r in res.values()), sum(r['g2'] for r in res.values()); O(f'  13商品の合計（カタログ全部（テスト）の広告費と、広告なしの商品は入っていない）: この2日 広告費 {ta:,.0f}・倍率 {tg/ta:.2f}｜前の7日 {sum(r["g7"] for r in res.values())/sum(r["a7"] for r in res.values()):.2f}')
O(''); O('■ 高見えレザードアポケット v2: 日ごと（広告費｜来た人｜1人呼ぶ値段｜売上（値引後）｜倍率｜利益）')
n = '高見えレザードアポケット'
for d in W7 + W2:
    a, gp, s = day(n, d); c = clk[(n, d)]; O(f"  {d[5:]}: {a:,.0f}｜{c}｜{a/c if c else 0:.0f}円｜{s:,.0f}｜{gp/a if a else 0:.2f}｜{gp-a:+,.0f}")
for lab, ds in (('12/14〜12/22', W7 + W2), ('12/20 を除く', [d for d in W7 + W2 if d != '2026-12-20']), ('12/17〜12/22 で 12/20 を除く', [d for d in W7 + W2 if d >= '2026-12-17' and d != '2026-12-20'])):
    a, gp, s = [sum(x) for x in zip(*[day(n, d) for d in ds])]; c = sum(clk[(n, d)] for d in ds); O(f"  {lab}: 広告費 {a:,.0f}・{c}人・1人 {a/c:.0f}円・残る粗利 {gp/c:.0f}円・倍率 {gp/a:.2f}・利益 {gp-a:+,.0f}")
open(H + 'feel_1222.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
