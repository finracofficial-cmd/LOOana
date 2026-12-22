# 12/22 11時台 ユーザー「需要減退したってこと？この商品」: 伸縮ガラスクリーナーのページに着いた人の買う割合を週・入口で並べる
import json
D = json.load(open('shop_glass4_raw.json'))['data']
R = D['se']['tableData']['rows']; O = D['od']['tableData']['rows']; A = D['al']['tableData']['rows']
P = [('9/7〜10/4', '2026-09-07', '2026-09-28'), ('10/5〜11/1', '2026-10-05', '2026-10-26'), ('11/2〜11/29', '2026-11-02', '2026-11-23'), ('11/30〜12/20', '2026-11-30', '2026-12-14'), ('12/21', '2026-12-21', '2026-12-21')]
out = ['# 伸縮ガラスクリーナーのページに着いた人（週は月〜日）: 来訪｜カートの割合｜来た100人の購入']
def f(rows):
    s, c, b = (sum(int(r[k]) for r in rows) for k in ('sessions', 'sessions_with_cart_additions', 'sessions_that_completed_checkout'))
    return f'{s:,}｜{c/s:.1%}｜{b/s*100:.2f}件（{b}）' if s else '0'
for n, a, z in P:
    x = [r for r in R if a <= r['week'] <= z]
    out.append(f"  {n}: 全部 {f(x)} ／ 広告など SNS から {f([r for r in x if r['referrer_source']=='social'])} ／ 参照元なし {f([r for r in x if r['referrer_source']=='direct'])} ／ 検索 {sum(int(r['sessions']) for r in x if r['referrer_source']=='search')}来訪")
out.append('# 商品の注文（週）: この広告の印つき｜カタログ全部（テスト）｜印なし｜ほか')
for w in sorted({r['week'] for r in O}):
    g = {'52565416390612': 0, '6966272711008': 0, None: 0, 'x': 0}
    for r in O:
        if r['week'] == w:
            k = r['order_utm_campaign']; g[k if k in g else 'x'] += int(r['orders'])
    out.append(f"  {w[5:]}〜 {g['52565416390612']}｜{g['6966272711008']}｜{g[None]}｜{g['x']}｜計 {sum(g.values())}")
open('demand_1222.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
