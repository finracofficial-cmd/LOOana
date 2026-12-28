# -*- coding: utf-8 -*-
"""12/28 11時 ユーザー「昨日はその見せ方で整理するとどうだったん？」
12/27（日）を「1件の広告費（広告費÷注文）」と倍率で並べる。注文は商品の全部の注文（印つき・印なし・カタログ経由を含む）。
広告費・粗利・倍率は quick_1228.txt（同じ取得）から。線は 1注文の粗利 ÷ 1.25／1.5（1個買いで数えた線）。"""
import json, re, collections
D = json.load(open('scripts/daily/o1227/shop_1227_raw.json'))['data']
st = {r['day']: r for r in D['st']['tableData']['rows']}['2026-12-27']
O = collections.Counter(); U = collections.Counter()
for r in D['w']['tableData']['rows']:
    if r['day'] != '2026-12-27': continue
    O[r['product_title']] += int(r['orders']); U[r['product_title']] += int(r['net_items_sold'])
def find(key):
    ks = [k for k in O if k and key in k]; return sum(O[k] for k in ks), sum(U[k] for k in ks)
# 商品名・広告費・粗利（quick_1228.txt の当日の商品行から転記・突き合わせ済み）・線（1.25｜1.5）
P = [('クリップ式ソーラーセンサーライト', 11657, 36373, 2744, 2287),
     ('ナノガラス脱毛パッド', 15492, 30473, 2584, 2153),
     ('ソーラー充電式トランクセンサーライト', 16007, 29132, 3013, 2511),
     ('伸縮ガラスクリーナー', 4979, 17952, 2394, 1995),
     ('W固定スマホ車載ホルダー', 17448, 26199, 2329, 1941),
     ('4-in-1マルチクリーナー', 10232, 16076, 3215, 2679),
     ('快適マジックインソール', 5896, 8118, 2642, 2202),
     ('クリアビューレインガードフィルム', 6071, 6364, 2546, 2121),
     ('ワイド水切りワイパー', 9346, 9051, 2414, 2011),
     ('油膜除去＆撥水ガラスクリーナー', 13946, 9309, 2482, 2069),
     ('フェイスかっさプレート', 3291, 0, None, None),
     ('バランスケアスリッパ', 207, 0, 2941, 2451),
     ('高見えレザーヘッドレストフック', 140, 0, None, None)]
out = []
cat = 21001; ad_total = 135713; orders = int(st['orders'])
out.append(f"店全体 12/27（日）: 広告費 {ad_total:,}円（うちカタログ全部（テスト）{cat:,}）・注文 {orders}件 → 1件 {ad_total/orders:,.0f}円｜倍率 1.53・利益 +71,836")
out.append("商品 ｜ 広告費 ｜ 注文（個）｜ 1件の広告費 ｜ 線 1.25｜1.5 ｜ 倍率 ｜ 判定")
for n, ad, gp, l125, l15 in P:
    o, u = find(n)
    cpa = ad / o if o else None
    r = gp / ad if ad else 0
    if l125 is None: mark = '停止済み'
    elif not o: mark = '×（0件）' if ad > 1000 else '少額'
    elif r >= 1.5: mark = '◎'
    elif r >= 1.25: mark = '○'
    elif r >= 1.0: mark = '△'
    else: mark = '×'
    out.append(f"{n} ｜ {ad:,} ｜ {o}（{u}）｜ {f'{cpa:,.0f}円' if cpa else '—'} ｜ {l125 or '—'}｜{l15 or '—'} ｜ {r:.2f} ｜ {mark}")
out.append(f"カタログ全部（テスト）｜ {cat:,} ｜ 印つき9件 ｜ {cat/9:,.0f}円 ｜ 倍率 1.41（印つき）")
open('scripts/daily/ic1228/h11/cpa_1227.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
