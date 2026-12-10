# -*- coding: utf-8 -*-
"""12/11 定例: 12/10 に広告費が出た全商品を1行ずつ。注文数が偶然の範囲かは、その商品の直近7日（12/04〜12/10）の「注文÷広告費」× 12/10 の広告費 を見込みにして、ポアソンで見る。
入力: an1211_out.json・orders_7d_1204_1210_raw.json・orders_by_product_1209_1210.txt・daily_ad.csv（w1210.py 経由）"""
import io, contextlib, json, re, os, math
D0 = os.path.dirname(os.path.abspath(__file__)); os.chdir(os.path.join(D0, '..', '..', '..'))
g = {}
with contextlib.redirect_stdout(io.StringIO()): exec(open('scripts/daily/w1210.py').read(), g)
A, ALLD = g['A'], g['ALLD']; D7 = ALLD[-7:]; D1 = ALLD[-1:]
nm = lambda t: re.sub(r'【[^】]*】', '', t).replace('LOOTY', '', 1).strip()
IDN = {r[0]: nm(r[1]) for f in ('product_totals_1022_1120_raw.json', 'product_totals_0629_1120_raw.json') for r in json.load(open('scripts/daily/ic1121/aov/' + f))['rows'] if r[0]}
IDN.update({p_['id'].split('/')[-1]: nm(p_['title']) for p_ in json.load(open('scripts/daily/ic1127/cloth/products_recent_2156_raw.json'))['data']['products']['nodes']})   # 11/27 に出した2本（サンバイザー・ガラスクロス）など、11/20 より後に登録した商品
IDN.update({p_['id'].split('/')[-1]: nm(p_['title']) for p_ in json.load(open('scripts/daily/ic1129/nail/product_nail_1847_raw.json'))['data']['products']['nodes']})   # 11/29 に出した ナノガラス爪やすり
IDN.update({p_['id'].split('/')[-1]: nm(p_['title']) for p_ in json.load(open('scripts/daily/ic1201/earpick/product_earpick_1702_raw.json'))['data']['products']['nodes']})   # 12/01 に v2 を出した ビジュアル耳かき
IDN.update({p_['id'].split('/')[-1]: nm(p_['title']) for p_ in json.load(open('scripts/daily/ic1202/igshop/products_active_1935_raw.json'))['data']['products']['nodes']})   # 12/02 に出した ワイパーリフレッシュツール（公開中の全商品の一覧・12/02 19:35 取得）
IDN['15606965764338'] = 'ドアサイド収納ボックス'   # 12/04 に出した商品（ic1204/doorbox/product_doorbox_1719_raw.json の id）
IDN['15615279661298'] = 'スライド式スティック茶こし'   # 12/06 に出した商品（ic1206/teastick の記録・Shopify 12/06 11:55 登録）
IDN['15617305510130'] = '右打ち用グリップトレーナー'   # 12/07 に出した商品（ic1207/golf/products_recent_1504_raw.json の id）
assert '15617305510130' in open('scripts/daily/ic1207/golf/products_recent_1504_raw.json', encoding='utf-8').read()
IDN['15623061831922'] = '車用フロントガラス凍結防止カバー'   # 12/09 に出した商品（ic1209/frost/product_frost_1150_raw.json の id）
assert '15623061831922' in open('scripts/daily/ic1209/frost/product_frost_1150_raw.json', encoding='utf-8').read()
assert '15606965764338' in open('scripts/daily/ic1204/doorbox/product_doorbox_1719_raw.json', encoding='utf-8').read()
R7 = json.load(open(os.path.join(D0, 'orders_7d_1204_1210_raw.json')))['rows']; miss = [r for r in R7 if r[0] and r[0] not in IDN and int(r[3])]; assert not miss, ('名前の分からない商品ID', miss)
O7 = {IDN[r[0]]: int(r[1]) for r in R7 if r[0] in IDN}
O1 = {}
for l in open(os.path.join(D0, 'orders_by_product_1209_1210.txt')):
    if l[0] == '#': continue
    p = l.strip().split(',')
    if p[0] == '2026-12-10': O1[p[1]] = int(p[2])
OUT = json.load(open(os.path.join(D0, 'an1211_out.json')))
pois = lambda k, l: math.exp(-l + k * math.log(l) - math.lgamma(k + 1))
L = []
def P(*x):
    t = ' '.join(str(i) for i in x); print(t); L.append(t)
P('■ 12/10 に広告費が出た商品（広告費の多い順）: 注文・個数・広告費・倍率（12/10）・7日の倍率・12/10 の利益｜注文数の見込み（7日の 注文÷広告費 × 12/10 の広告費）と、その数以下／以上になる確率')
tot = 0
for o in sorted(OUT, key=lambda o: -o['a1']):
    if not o['a1']: continue
    n = o['n']; a1 = A(D1, n); a7 = A(D7, n); k = O1.get(n, 0); e = a1 * O7.get(n, 0) / a7 if a7 else 0
    lo = sum(pois(i, e) for i in range(k + 1)) if e else 1; hi = 1 - sum(pois(i, e) for i in range(k)) if e else 1; p = min(lo, hi)
    j = '偶然の範囲内' if p >= 0.16 else ('偶然でも起きるが端' if p >= 0.025 else '偶然では起きにくい')
    P(f"  {n}: 注文 {k}・{o['q1']}個・広告費 {a1:,.0f}・倍率 {o['m1']:.2f}・7日 {o['m7']:.2f}・利益 {o['p1']:+,.0f}｜見込み {e:.1f}件・{'以下' if lo <= hi else '以上'} {p:.0%} → {j}"); tot += o['p1']
# カタログ全部（テスト）: 広告のリンクの utm_campaign（6966272711008）で数えた売上（12/06 に決めた見方）。原価は w1210.py の原価表（組み合わせで違う商品は組み合わせ別）
CV = {'クリア仕上げガラスクロス': {'ブラック / 20x30cm': 717, 'ブラック / 30x30cm': 757, 'グレー / 30x30cm': 757, 'グレー / 20x30cm': 836}, 'ナノガラス脱毛パッド': {'ピュアホワイト': 757, 'セージグリーン': 757, 'マットブラック': 740, 'ベイビーピンク': 740}, '壁掛けディスペンサー': {'シルバー　3本セット': 2604}, '防風あったか裏起毛パンツ': {'ブラック / XXL': 1251}}   # ディスペンサー 3本 2,604・パンツ XXL 1,251（w1210.py の VARC・VCOST と同じ）
def cat(fn):
    o = sg = dc = cost = 0; tot_o = None
    for t, v, oo, gg, dd, q in json.load(open(os.path.join(D0, fn)))['rows']:
        if not t or t.startswith('VIP特典') or not int(gg): continue
        n = nm(t); n = {'ネックマッサージャー': 'ネックマッサージャー'}.get(n, n)
        c = CV[n][v] if n in CV else g['COST'][n]; qq = int(gg) // g['PRICE'][n] if n in g['PRICE'] else None
        assert qq and qq * g['PRICE'][n] == int(gg), (n, v, gg)
        sg += int(gg); dc += -int(dd); cost += qq * c
    return sg, dc, cost
U = {r[0]: r for r in json.load(open(os.path.join(D0, 'utm_camp_1210_raw.json')))['rows']}; U7 = {r[0]: r for r in json.load(open(os.path.join(D0, 'utm_camp_1204_1210_raw.json')))['rows']}
for lab, fn, u, days in (('12/10', 'utm_cat_prod_1210_raw.json', U, D1), ('7日', 'utm_cat_prod_1204_1210_raw.json', U7, D7)):
    sg, dc, cost = cat(fn); r = u['6966272711008']; assert int(r[2]) == sg and -int(r[3]) == dc, (lab, r, sg, dc)
    ad = g['CAT'](days); net = sg - dc
    P(f"  カタログ全部（テスト）{lab}: utm の注文 {r[1]}・売上 {net:,}・原価 {cost:,}・広告費 {ad:,.0f}・売上÷広告費 {net/ad:.2f}・倍率 {(net-cost)/ad:.2f}・利益 {net-cost-ad:+,.0f}")
open(os.path.join(D0, 'prod_1211.txt'), 'w').write('\n'.join(L) + '\n')
