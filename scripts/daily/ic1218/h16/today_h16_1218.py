# -*- coding: utf-8 -*-
"""12/18 16時台 ユーザー「今時点のパフォーマンスを分析してほしい」
今日 0〜15時台を過去21日（11/27〜12/17）の同じ時刻と並べる。数字は保存した取得結果から読む（手で写さない）。"""
import json, math, collections, csv
S = json.load(open('shop_h16_raw.json'))['data']
MH = json.load(open('meta_hourly_1127_1218_raw.json'))['data']['data'].splitlines()[1:]
AT = json.load(open('meta_ads_today_1218_raw.json'))['data']['data'].splitlines()[1:]
f = lambda v: float(v) if v not in ('null', '', None) else 0.0
def ple(k, lam): return sum(math.exp(-lam) * lam ** i / math.factorial(i) for i in range(int(k) + 1))
out = []; P = out.append
CUT = 15; TODAY = '2026-12-18'
meta = collections.defaultdict(lambda: [0, 0, 0, 0]); mh = {}
for l in MH:
    p = next(csv.reader([l.strip()])); h = int(p[1][:2]); v = [f(x) for x in p[2:6]]
    if p[0] == TODAY: mh[h] = v
    if h <= CUT:
        for i in range(4): meta[p[0]][i] += v[i]
hs = {r['day']: r for r in S['hist']['tableData']['rows']}; ho = {r['day']: r for r in S['histo']['tableData']['rows']}
days = sorted(d for d in hs if d != TODAY)
def row(d):
    s = int(hs[d]['sessions']); c = int(hs[d]['sessions_with_cart_additions']); k = int(hs[d]['sessions_that_reached_checkout']); b = int(hs[d]['sessions_that_completed_checkout'])
    o = int(ho[d]['orders']); n = float(ho[d]['gross_sales']) + float(ho[d]['discounts']); m = meta[d]
    return dict(s=s, c=c, k=k, b=b, o=o, n=n, ad=m[0], imp=m[1], clk=m[2], cart=c / s, cvr=o / s, comp=b / k if k else 0, roas=n / m[0] if m[0] else 0, cpc=m[0] / m[2] if m[2] else 0, cpm=m[0] / m[1] * 1000 if m[1] else 0, ctr=m[2] / m[1] if m[1] else 0)
R = {d: row(d) for d in days + [TODAY]}; t = R[TODAY]
med = lambda x: sorted(x)[len(x) // 2]
P(f'■ 今日（12/18 金）0〜{CUT}時台 ↔ 過去21日（11/27〜12/17）の同じ時刻　※12/14 は Meta の障害の日')
def line(nm, key, fmt, hi_good=True):
    xs = [R[d][key] for d in days]; v = t[key]
    P(f"{nm}: 今日 {fmt(v)}｜21日 {fmt(min(xs))}〜{fmt(max(xs))}・真ん中 {fmt(med(xs))}・今日より低い日 {sum(1 for x in xs if x < v)}/21")
line('注文', 'o', lambda v: f'{v:.0f}件'); line('来訪', 's', lambda v: f'{v:.0f}')
line('売上（値引後）', 'n', lambda v: f'{v:,.0f}円'); line('広告費', 'ad', lambda v: f'{v:,.0f}円')
line('売上÷広告費', 'roas', lambda v: f'{v:.2f}'); line('来訪あたり注文', 'cvr', lambda v: f'{v:.2%}')
line('カートに入れる割合', 'cart', lambda v: f'{v:.2%}'); line('決済画面からの完了', 'comp', lambda v: f'{v:.1%}')
line('1人呼ぶ値段', 'cpc', lambda v: f'{v:.0f}円'); line('1,000回見せる値段', 'cpm', lambda v: f'{v:,.0f}円'); line('クリック率', 'ctr', lambda v: f'{v:.2%}')
e = t['s'] * 0.03; w = 2 * math.sqrt(e)
P(f"来訪×3% ＝ {e:.1f}件（幅 {e-w:.0f}〜{e+w:.0f}）↔ 注文 {t['o']}件 → この数以下 {ple(t['o'], e):.0%}")
GM = 0.736
P(f"倍率（粗利率 73.6% で置いた目安） {t['n']*GM/t['ad']:.2f}・利益（目安） {t['n']*GM-t['ad']:,.0f}円")
# 時間帯
ses = {int(r['hour_of_day']): r for r in S['s']['tableData']['rows']}; odr = {int(r['hour_of_day']): r for r in S['o']['tableData']['rows']}
P(''); P('■ 今日の時間帯: 来訪｜カート｜決済画面｜注文｜来訪×3%（幅）｜売上÷広告費｜1人呼ぶ値段')
for nm, a, b in [('0〜5時台', 0, 5), ('6〜11時台', 6, 11), ('12〜15時台', 12, 15)]:
    Rg = range(a, b + 1); s = sum(int(ses[h]['sessions']) for h in Rg if h in ses); c = sum(int(ses[h]['sessions_with_cart_additions']) for h in Rg if h in ses)
    k = sum(int(ses[h]['sessions_that_reached_checkout']) for h in Rg if h in ses); o = sum(int(odr[h]['orders']) for h in Rg if h in odr)
    n = sum(float(odr[h]['gross_sales']) + float(odr[h]['discounts']) for h in Rg if h in odr); m = [sum(mh[h][i] for h in Rg if h in mh) for i in range(4)]
    e = s * 0.03; w = 2 * math.sqrt(e)
    P(f"{nm}｜{s}｜{c}（{c/s:.1%}）｜{k}｜{o}｜{e:.1f}（{max(0,e-w):.0f}〜{e+w:.0f}）｜{n/m[0]:.2f}｜{m[0]/m[2]:.0f}円")
# カートに入れる割合の日ごと（0〜15時台）
P(''); P('■ カートに入れる割合（0〜15時台・日ごと）と決済画面÷カート')
P('  '.join(f"{d[5:]} {R[d]['cart']:.1%}" for d in days[-12:] + [TODAY]))
P('  '.join(f"{d[5:]} {R[d]['k']/R[d]['c']:.2f}" for d in days[-12:] + [TODAY]))
A = [d for d in days if d <= '2026-12-13']; B = [d for d in days + [TODAY] if d >= '2026-12-16']
for nm, D in (('11/27〜12/13', A), ('12/16〜12/18', B)):
    s = sum(R[d]['s'] for d in D); c = sum(R[d]['c'] for d in D); k = sum(R[d]['k'] for d in D); b = sum(R[d]['b'] for d in D); o = sum(R[d]['o'] for d in D)
    P(f"{nm}: 来訪 {s}・カート {c}（{c/s:.2%}）・決済画面 {k}（{k/s:.2%}）・完了 {b}（{b/s:.2%}）・注文 {o}（{o/s:.2%}）")
import statistics as st
xs = [R[d]['cart'] for d in A]; P(f"11/27〜12/13 の日ごとのカート率: 平均 {st.mean(xs):.2%}・標準偏差 {st.pstdev(xs):.2%}・最小 {min(xs):.2%}")
# 広告ごと（今日・取得時点まで）
P(''); P('■ 今日（0時〜16:3x）広告ごと: 広告費｜クリック｜1人呼ぶ値段｜Meta のカート｜Meta の購入｜印つきの注文（Shopify）｜印つきの売上')
utm = {(r['order_utm_content'] or ''): r for r in S['utm']['tableData']['rows']}
ALIAS = {'52550574687012': ['52575817432012', '52575817434812'], '6966272711208': ['Facebook_UA']}
tot = [0, 0, 0, 0]
rows = []
for l in AT:
    p = next(csv.reader([l.strip()])); camp, aset, ad, aid = p[0], p[1], p[2], p[3]; v = [f(x) for x in p[4:11]]
    ids = [aid] + ALIAS.get(aid, []); o = sum(int(utm[i]['orders']) for i in ids if i in utm); n = sum(float(utm[i]['gross_sales']) + float(utm[i]['discounts']) for i in ids if i in utm)
    rows.append((v[0], f"{aset}／{ad}｜{v[0]:,.0f}｜{v[2]:.0f}｜{(v[0]/v[2] if v[2] else 0):.0f}円｜{v[4]:.0f}｜{v[5]:.0f}｜{o}｜{n:,.0f}"))
    tot[0] += v[0]; tot[1] += v[2]; tot[2] += o; tot[3] += n
for _, s in sorted(rows, reverse=True): P(s)
P(f"合計: 広告費 {tot[0]:,.0f}・クリック {tot[1]:.0f}・印つきの注文 {tot[2]}・印つきの売上 {tot[3]:,.0f}")
un = [r for r in S['utm']['tableData']['rows'] if not r['order_utm_campaign']]
P('印なしの注文: ' + '・'.join(f"{r['orders']}件 {float(r['gross_sales'])+float(r['discounts']):,.0f}円" for r in un))
# 着いたページ
P(''); P('■ 今日の着いたページ（来訪 25 以上）: 来訪｜カート｜決済画面｜購入')
for r in S['lp']['tableData']['rows']:
    if int(r['sessions']) >= 25:
        P(f"{r['landing_page_path'][:60]}｜{r['sessions']}｜{r['sessions_with_cart_additions']}｜{r['sessions_that_reached_checkout']}｜{r['sessions_that_completed_checkout']}")
open('today_h16_1218.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
