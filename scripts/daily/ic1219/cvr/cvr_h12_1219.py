# 12/19 13時台 ユーザー「昨日の打ち手がきいてcvrあがってるのかな？」
# 今日 0〜12時台を、過去21日（11/28〜12/18）の同じ時刻と並べる。比べる前の期間は 12/12〜12/18（セール前の価格の表示の前）。
# 着いたページの顔ぶれの分と、同じページの中の分も分ける。
import json, math, statistics as st, os
HERE = os.path.dirname(os.path.abspath(__file__))
x = json.load(open(os.path.join(HERE, 'h12_1128_1219_raw.json')))
x = x.get('data', x)
def rows(a): return x[a]['tableData']['rows']
D = {}
for r in rows('ha'): D.setdefault(r['day'], {})['a'] = r
for r in rows('hp'): D.setdefault(r['day'], {})['p'] = r
for r in rows('hs'): D.setdefault(r['day'], {})['s'] = r
for r in rows('hv'): D.setdefault(r['day'], {})['v'] = r
def m(d):
    r = D[d]; a, p, s, v = r['a'], r['p'], r['s'], r['v']
    ses = int(a['sessions']); cart = int(a['sessions_with_cart_additions']); chk = int(a['sessions_that_reached_checkout']); done = int(a['sessions_that_completed_checkout'])
    pses = int(p['sessions']); pcart = int(p['sessions_with_cart_additions']); pdone = int(p['sessions_that_completed_checkout'])
    o = int(s['orders']); u = int(s['net_items_sold']); net = float(s['gross_sales']) + float(s['discounts']); vip = int(v['orders'])
    return dict(ses=ses, cart=cart, chk=chk, done=done, pses=pses, pcart=pcart, pdone=pdone, o=o, u=u, net=net, vip=vip)
def rates(z):
    return {'カートに入れる割合': z['cart'] / z['ses'], '広告から来た人のカート': z['pcart'] / z['pses'],
            '決済画面からの完了': z['done'] / z['chk'], '来訪あたりの注文': z['o'] / z['ses'],
            '2個以上か7,000円以上の注文': z['vip'] / z['o'], '1注文の個数': (z['u'] - z['vip']) / z['o'], '1注文の売上': z['net'] / z['o']}
days = sorted(D)
past = [d for d in days if d < '2026-12-19']
T = m('2026-12-19'); RT = rates(T)
out = []
def p(*a): out.append(' '.join(str(i) for i in a))
p('■ 今日 0〜12時台 ↔ 過去21日（11/28〜12/18）の同じ時刻')
p(f"  今日: 来訪 {T['ses']}・カート {T['cart']}・決済画面 {T['chk']}・完了 {T['done']}・注文 {T['o']}・個数 {T['u']}（VIP特典の行 {T['vip']}）・売上（値引後）{T['net']:,.0f}")
for k, v in RT.items():
    vals = [rates(m(d))[k] for d in past]
    lower = sum(1 for y in vals if y < v)
    fmt = (lambda y: f'{y:,.0f}円') if k == '1注文の売上' else ((lambda y: f'{y:.2f}') if k == '1注文の個数' else (lambda y: f'{y*100:.2f}%'))
    p(f"  {k}: 今日 {fmt(v)}｜21日 {fmt(min(vals))}〜{fmt(max(vals))}・真ん中 {fmt(st.median(vals))}｜今日より低い日 {lower}/21")
# 前の期間 12/12〜12/18・昨日
def sumz(ds):
    z = {}
    for d in ds:
        for k, v in m(d).items(): z[k] = z.get(k, 0) + v
    return z
B = sumz(['2026-12-12', '2026-12-13', '2026-12-14', '2026-12-15', '2026-12-16', '2026-12-17', '2026-12-18'])
Y = m('2026-12-18'); RB = rates(B); RY = rates(Y)
p('■ 前の期間（12/12〜12/18・同じ 0〜12時台）・昨日 12/18 ↔ 今日')
for k in RT:
    fmt = (lambda y: f'{y:,.0f}円') if k == '1注文の売上' else ((lambda y: f'{y:.2f}') if k == '1注文の個数' else (lambda y: f'{y*100:.2f}%'))
    p(f"  {k}: 前 {fmt(RB[k])}｜昨日 {fmt(RY[k])}｜今日 {fmt(RT[k])}｜今日÷前 ×{RT[k]/RB[k]:.2f}")
# 偶然の確率（前の期間の割合で見込み）
def pois_ge(k, lam): return 1 - sum(math.exp(-lam) * lam ** i / math.factorial(i) for i in range(k))
for nm, num, den in [('カート', 'cart', 'ses'), ('注文', 'o', 'ses'), ('完了', 'done', 'chk')]:
    lam = T[den] * B[num] / B[den]
    p(f"  {nm}: 前の割合なら見込み {lam:.1f} → 実際 {T[num]}・この数以上になる確率 {pois_ge(T[num], lam)*100:.0f}%")
lamv = T['o'] * B['vip'] / B['o']
p(f"  2個以上か7,000円以上の注文: 前の割合なら見込み {lamv:.1f} → 実際 {T['vip']}・この数以上 {pois_ge(T['vip'], lamv)*100:.0f}%")
# 日ごとの揺れ（過去21日のカートに入れる割合の標準偏差）と今日の位置
cr = [rates(m(d))['カートに入れる割合'] for d in past]
mu, sd = st.mean(cr), st.pstdev(cr)
p(f"  カートに入れる割合の日ごとの揺れ: 平均 {mu*100:.2f}%・±{sd*100:.2f}%（1σ）→ 今日 {(RT['カートに入れる割合']-mu)/sd:+.1f}σ")
orr = [rates(m(d))['来訪あたりの注文'] for d in past]
mu2, sd2 = st.mean(orr), st.pstdev(orr)
p(f"  来訪あたりの注文の日ごとの揺れ: 平均 {mu2*100:.2f}%・±{sd2*100:.2f}% → 今日 {(RT['来訪あたりの注文']-mu2)/sd2:+.1f}σ")
# 着いたページの顔ぶれの分と同じページの中の分（カート）
LT = {r['landing_page_path']: r for r in rows('lt')}; LB = {r['landing_page_path']: r for r in rows('lb')}
tot_b_ses = B['ses']; tot_b_cart = B['cart']
base_rate = tot_b_cart / tot_b_ses
exp_mix = 0; exp_same = 0; got = 0; cov = 0
lines = []
for path, r in LT.items():
    s = int(r['sessions']); c = int(r['sessions_with_cart_additions'])
    b = LB.get(path)
    if b and int(b['sessions']) >= 30:
        br = int(b['sessions_with_cart_additions']) / int(b['sessions'])
    else:
        br = base_rate
    exp_same += s * br; got += c; cov += s
    lines.append((s, path, c, br, b))
rest = T['ses'] - cov
p('■ カートの見込み: 今日の着いたページの顔ぶれ × 前の期間（12/12〜18・0〜12時台）のページごとの割合')
p(f"  今日の上位20ページ 来訪 {cov}・カート {got} ↔ 見込み {exp_same:.1f}（ページの顔ぶれをそろえた見込み）・残り {rest} 来訪は前の店全体の割合で {rest*base_rate:.1f}")
p(f"  店全体: 実際 {T['cart']} ↔ 顔ぶれをそろえた見込み {exp_same + (T['cart']-got)*0 + rest*base_rate:.1f}・顔ぶれをそろえない見込み {T['ses']*base_rate:.1f}")
names = {'washable-reusable-fuzz-remover': 'ナノガラス脱毛パッド', 'nano-fine-fiber-defogging-and-windproof-window-cleaning-brush': '伸縮ガラスクリーナー',
         'high-end-nose-massager-white': 'スマートノーズEMS美顔器', 'vacuum-adsorption-car-mobile-phone-folding-360-rotating-suction-cup-bracket': 'W固定スマホ車載ホルダー',
         'soft-silicone-car-squeegee': 'ワイド水切りワイパー', 'solar-powered-auto-sensor-trunk-light': 'ソーラー充電式トランクセンサーライト',
         'portable-small-wireless-mini-dust-blower': '4-in-1マルチクリーナー', 'anti-freeze-glass-oil-film': '油膜除去＆撥水ガラスクリーナー',
         'vehicle-mounted-storage-of-car-door-storage-box': '高見えレザードアポケット', 'soft-super-sports-shock-absorption': '快適マジックインソール',
         'waterproof-film-for-car-rearview-mirror': 'クリアビューレインガードフィルム'}
def nm(path):
    for k, v in names.items():
        if k in path: return v
    return path[:40]
for s, path, c, br, b in sorted(lines, reverse=True)[:11]:
    bs = f"{int(b['sessions_with_cart_additions'])}/{int(b['sessions'])}={br*100:.1f}%" if b else '前なし'
    p(f"  {nm(path)}: 今日 {c}/{s}={c/s*100:.1f}%｜前 {bs}｜見込み {s*br:.1f}")
open(os.path.join(HERE, 'cvr_h12_1219.txt'), 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
