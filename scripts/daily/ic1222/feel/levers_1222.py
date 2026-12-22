# -*- coding: utf-8 -*-
"""12/22 商品ごと「どこが弱いか」: 広告から来た人（Shopify の sessions・utm_campaign）のカートに入れた割合・来た100人の購入と、1人呼ぶ値段（Meta の広告費 ÷ クリック）。
12/14〜12/22（今日は途中）。広告1本ずつの行も出す。出力 levers_1222.txt"""
import json, csv, io, collections
R = '/home/user/LOOana/'; H = R + 'scripts/daily/ic1222/feel/'
v = json.load(open(H + 'shop_prod_utm_1220_1222_raw.json'))['data']['v']['tableData']['rows']
IDS = {'6982162094208': 'ナノガラス脱毛パッド', '52565416390612': '伸縮ガラスクリーナー', '52593614043412': 'ソーラー充電式トランクセンサーライト', '52593610180412': '油膜除去＆撥水ガラスクリーナー', '52550574686812': 'W固定スマホ車載ホルダー', '52592748435012': '高見えレザードアポケットv2', '6966272711008': 'カタログ全部（テスト）', '52592440552412': '快適マジックインソール v4', '52587769765412': 'クリアビューレインガードフィルムv2', '52593798714612': '電動スピンスクラバー', '52594099103412': 'ホットビューラー', '52585638480412': 'スマートノーズEMS美顔器v2', '52564932932612': '4-in-1マルチクリーナー', '52583270619412': 'ワイド水切りワイパー', '52588964154012': '2WAY防眩サンバイザー', '52585951025212': '360°マルチクリップ車載スマホホルダー'}
M = collections.defaultdict(lambda: [0.0, 0])
for r in csv.DictReader(open(R + 'data/daily/daily_ad_video.csv', encoding='utf-8')):
    if r['date'] >= '2026-12-14': x = M[(r['campaign'], r['date'])]; x[0] += float(r['cost'] or 0); x[1] += int(float(r['link_clicks'] or 0))
for l in json.load(open(H + 'meta_ad_1221_1222_1537_raw.json'))['data']['data'].splitlines()[1:]:
    p = next(csv.reader(io.StringIO(l.strip())))
    if p[0] == '2026-12-22': x = M[(p[1], p[0])]; x[0] += float(p[5]); x[1] += int(p[7]) if p[7] not in ('null', '') else 0
S = collections.defaultdict(lambda: [0, 0, 0, 0]); un = collections.Counter()
for r in v:
    k = r['utm_campaign']
    if not k: continue
    w = '2日' if r['day'] >= '2026-12-21' else '前7日'
    if k not in IDS: un[k] += int(r['sessions'])
    for kk in ((IDS.get(k, k), w), (IDS.get(k, k), '9日')):
        x = S[kk]
        for i, f in enumerate(('sessions', 'sessions_with_cart_additions', 'sessions_that_reached_checkout', 'sessions_that_completed_checkout')): x[i] += int(r[f])
out = []; O = out.append; print('名前の無いキャンペーン', un.most_common(12))
O('商品（キャンペーン）｜9日 12/14〜12/22: 来訪・カート・購入（来た100人）・1人呼ぶ値段｜この2日: 来訪・カート・購入（来た100人）・1人呼ぶ値段')
tot = collections.defaultdict(lambda: [0, 0, 0, 0])
for c in sorted({k[0] for k in S}, key=lambda c: -S[(c, '9日')][0]):
    z = []
    for w, ds in (('9日', lambda d: True), ('2日', lambda d: d >= '2026-12-21')):
        s, ca, ch, co = S[(c, w)]; a = sum(x[0] for (k, d), x in M.items() if k == c and ds(d)); n = sum(x[1] for (k, d), x in M.items() if k == c and ds(d))
        for i, y in enumerate((s, ca, ch, co)): tot[w][i] += y
        z.append(f"来訪 {s}・カート {ca}（{ca/s if s else 0:.1%}）・購入 {co}（{co/s*100 if s else 0:.1f}）・1人 {a/n if n else 0:.0f}円")
    if S[(c, '9日')][0] >= 15: O(f"  {c}｜" + '｜'.join(z))
for w in ('9日', '2日'): s, ca, ch, co = tot[w]; O(f"  広告から来た人の合計 {w}: 来訪 {s}・カート {ca/s:.1%}・来た100人の購入 {co/s*100:.2f}")
open(H + 'levers_1222.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
