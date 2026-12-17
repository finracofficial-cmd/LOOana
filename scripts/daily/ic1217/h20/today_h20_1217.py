# -*- coding: utf-8 -*-
"""12/17 20:2x ユーザー「夕方からパフォーマンスわるいのなんでや」
今日 0時〜20:2x を時間帯ごとに「来訪×3%」の幅と比べ、落ちた場所（ページ）を探す。数字は保存した取得結果から読む（手で写さない）。"""
import json, math, collections, re
S = json.load(open('shop_h20_raw.json'))['data']
T = json.load(open('shop_two_pages_raw.json'))['data']
D = json.load(open('shop_two_pages_detail_raw.json'))['data']
M = json.load(open('meta_h20_raw.json'))['data']['data'].splitlines()[1:]
A = json.load(open('meta_adset_hourly_raw.json'))['data']['data'].splitlines()[1:]
f = lambda v: float(v) if v not in ('null', '', None) else 0.0
NANO, NOSE = '/products/washable-reusable-fuzz-remover', '/products/high-end-nose-massager-white'
NM = {NANO: 'ナノガラス脱毛パッド', NOSE: 'スマートノーズEMS美顔器'}
def ple(k, lam): return sum(math.exp(-lam) * lam ** i / math.factorial(i) for i in range(k + 1))
def pge(k, lam): return 1 - ple(k - 1, lam) if k > 0 else 1.0
meta = {}
for l in M:
    p = l.strip().split(','); meta[int(p[1].strip('"')[:2])] = [f(x) for x in p[2:6]]
ses = {int(r['hour_of_day']): r for r in S['s']['tableData']['rows']}
odr = {int(r['hour_of_day']): r for r in S['o']['tableData']['rows']}
out = []; P = out.append
def blk(a, b):
    R = range(a, b + 1)
    s = sum(int(ses[h]['sessions']) for h in R if h in ses); c = sum(int(ses[h]['sessions_with_cart_additions']) for h in R if h in ses)
    k = sum(int(ses[h]['sessions_that_reached_checkout']) for h in R if h in ses)
    o = sum(int(odr[h]['orders']) for h in R if h in odr); n = sum(float(odr[h]['gross_sales']) + float(odr[h]['discounts']) for h in R if h in odr)
    m = [sum(meta[h][i] for h in R if h in meta) for i in range(4)]
    return s, c, k, o, n, m
P('■ 12/17 0時〜20:2x（20時台は途中）')
P('時間帯｜来訪｜カート｜決済画面｜注文｜来訪×3%（幅 ±2√）｜注文÷来訪｜売上（値引後）｜広告費｜売上÷広告費｜1人呼ぶ値段｜1,000回見せる値段｜クリック率｜着いた数÷クリック')
for nm, a, b in [('0〜5時台', 0, 5), ('6〜11時台', 6, 11), ('12〜15時台', 12, 15), ('16〜19時台', 16, 19), ('12〜19時台', 12, 19), ('0〜19時台', 0, 19)]:
    s, c, k, o, n, m = blk(a, b); e = s * 0.03; w = 2 * math.sqrt(e)
    P(f"{nm}｜{s}｜{c}（{c/s:.1%}）｜{k}｜{o}｜{e:.1f}（{max(0,e-w):.0f}〜{e+w:.0f}）｜{o/s:.2%}｜{n:,.0f}｜{m[0]:,.0f}｜{n/m[0]:.2f}｜{m[0]/m[2]:.0f}円｜{m[0]/m[1]*1000:,.0f}円｜{m[2]/m[1]:.2%}｜{m[3]/m[2]:.2f}")
for nm, a, b, side in [('6〜11時台', 6, 11, 'ge'), ('12〜19時台', 12, 19, 'le'), ('16〜19時台', 16, 19, 'le'), ('0〜19時台', 0, 19, 'le')]:
    s, c, k, o, n, m = blk(a, b); e = s * 0.03
    P(f"{nm}: 注文 {o}・見込み {e:.1f} → この数{'以上' if side=='ge' else '以下'} {(pge(o,e) if side=='ge' else ple(o,e)):.1%}")
s, c, k, o, n, m = blk(0, 19); GM = 0.736
P(f"0〜19時台: 倍率（粗利率 73.6% で置いた目安） {n*GM/m[0]:.2f}・利益（目安） {n*GM-m[0]:,.0f}円")
# 過去21日の同じ16〜19時台
P(''); P('■ 16〜19時台を過去21日（11/26〜12/16）と並べる')
hs = {r['day']: r for r in S['hist']['tableData']['rows']}; ho = {r['day']: r for r in S['histo']['tableData']['rows']}
days = sorted(d for d in hs if d != '2026-12-17')
oo = [int(ho[d]['orders']) for d in days]; ss = [int(hs[d]['sessions']) for d in days]; cc = [int(hs[d]['sessions_with_cart_additions']) / int(hs[d]['sessions']) for d in days]
t = hs['2026-12-17']; to = int(ho['2026-12-17']['orders']); ts = int(t['sessions']); tc = int(t['sessions_with_cart_additions']) / ts
med = lambda x: sorted(x)[len(x) // 2]
P(f"注文: 今日 {to}｜21日 {min(oo)}〜{max(oo)}・真ん中 {med(oo)}・今日より少ない日 {sum(1 for x in oo if x < to)}/21")
P(f"来訪: 今日 {ts}｜21日 {min(ss)}〜{max(ss)}・真ん中 {med(ss)}・今日より少ない日 {sum(1 for x in ss if x < ts)}/21")
P(f"カートに入れる割合: 今日 {tc:.1%}｜21日 {min(cc):.1%}〜{max(cc):.1%}・真ん中 {med(cc):.1%}・今日より低い日 {sum(1 for x in cc if x < tc)}/21")
# 2ページ
P(''); P('■ 2つのページ（今日・時間ごと）来訪｜カート｜すぐ帰った割合｜平均の滞在｜1来訪のページ数')
eng = collections.defaultdict(dict)
for r in D['eng']['tableData']['rows']: eng[r['landing_page_path']][int(r['hour_of_day'])] = r
print(D['eng']['tableData']['columns'], D['eng']['tableData']['rows'][0])
def agg(pg, a, b):
    R = [eng[pg][h] for h in range(a, b + 1) if h in eng[pg]]
    s = sum(int(r['sessions']) for r in R); c = sum(int(r['sessions_with_cart_additions']) for r in R)
    br = sum(f(r['bounce_rate']) * int(r['sessions']) for r in R) / s if s else 0
    du = sum(f(r['average_session_duration']) * int(r['sessions']) for r in R) / s if s else 0
    pv = sum(f(r['pageviews']) for r in R) / s if s else 0
    return s, c, br, du, pv
CUT = {NANO: 14, NOSE: 12}
for pg in (NANO, NOSE):
    for nm, a, b in [(f'0〜{CUT[pg]-1}時台', 0, CUT[pg] - 1), (f'{CUT[pg]}〜19時台', CUT[pg], 19), ('20時台（途中）', 20, 20)]:
        s, c, br, du, pv = agg(pg, a, b)
        P(f"{NM[pg]}｜{nm}｜来訪 {s}｜カート {c}（{(c/s if s else 0):.1%}）｜すぐ帰った {br:.1%}｜滞在 {du:.1f}秒｜ページ {pv:.2f}")
# ふだんの割合（12/03〜12/16）
P(''); P('■ 2つのページのふだん（12/03〜12/16・1日ごとの合計）')
base = {}
for key, pg in (('nano', NANO), ('nose', NOSE)):
    R = [r for r in T[key]['tableData']['rows'] if r['day'] != '2026-12-17']
    s = sum(int(r['sessions']) for r in R); c = sum(int(r['sessions_with_cart_additions']) for r in R); b = sum(int(r['sessions_that_completed_checkout']) for r in R)
    base[pg] = c / s
    td = [r for r in T[key]['tableData']['rows'] if r['day'] == '2026-12-17'][0]
    P(f"{NM[pg]}: 来訪 {s}・カート {c}（{c/s:.1%}）・購入 {b}（{b/s:.2%}）｜今日 来訪 {td['sessions']}・カート {td['sessions_with_cart_additions']}・購入 {td['sessions_that_completed_checkout']}")
    s2, c2, *_ = agg(pg, CUT[pg], 19); lam = s2 * base[pg]
    P(f"  今日 {CUT[pg]}〜19時台: 来訪 {s2}・カート {c2}｜ふだんの割合なら {lam:.1f} → この数以下 {ple(c2, lam):.2%}")
# 過去の同じ形（6時間・8時間の窓で来訪が同じくらいあってカート0）がどれだけあったか
P(''); P('■ 過去21日（11/26〜12/16）に同じ形があったか（続いた時間の窓で、来訪が今日以上・カートが今日以下）')
for key, pg, L in (('nanoh', NANO, 6), ('noseh', NOSE, 8)):
    g = collections.defaultdict(dict)
    for r in D[key]['tableData']['rows']: g[r['day']][int(r['hour_of_day'])] = (int(r['sessions']), int(r['sessions_with_cart_additions']))
    s2, c2, *_ = agg(pg, CUT[pg], 19)
    n = hit = 0; ex = []; alls = 0; allc = 0
    for d in sorted(g):
        for h0 in range(0, 24 - L + 1):
            s = sum(g[d].get(h, (0, 0))[0] for h in range(h0, h0 + L)); c = sum(g[d].get(h, (0, 0))[1] for h in range(h0, h0 + L))
            if s >= s2 * 0.8:
                n += 1
                if c <= c2: hit += 1; ex.append(f"{d[5:]} {h0}〜{h0+L-1}時台 来訪{s}・カート{c}")
        alls += sum(v[0] for v in g[d].values()); allc += sum(v[1] for v in g[d].values())
    P(f"{NM[pg]}: {L}時間の窓（来訪 {s2*0.8:.0f} 以上）{n}個のうち、カート {c2} 以下は {hit}個｜21日のカートの割合 {allc/alls:.1%}（来訪 {alls}）" + (f"｜例: {'／'.join(ex[:4])}" if ex else ''))
# 入口・OS・国（今日の2ページ・前半と後半）
P(''); P('■ 2つのページに来た人の入口・端末・国（今日・前半 ↔ 落ちた時間）')
for pg in (NANO, NOSE):
    for dim in ('referrer_name', 'session_device_os', 'session_country'):
        a = collections.Counter(); b = collections.Counter(); ca = collections.Counter(); cb = collections.Counter()
        for r in D['src']['tableData']['rows']:
            if r['landing_page_path'] != pg: continue
            h = int(r['hour_of_day']); k = r[dim] or '（なし）'
            if h < CUT[pg]: a[k] += int(r['sessions']); ca[k] += int(r['sessions_with_cart_additions'])
            elif h <= 19: b[k] += int(r['sessions']); cb[k] += int(r['sessions_with_cart_additions'])
        ta, tb = sum(a.values()), sum(b.values())
        keys = [k for k, _ in (a + b).most_common(5)]
        P(f"{NM[pg]}｜{dim}｜" + '・'.join(f"{k} {a[k]/ta:.0%}（カート{ca[k]}）→ {b[k]/tb:.0%}（カート{cb[k]}）" for k in keys))
# ほかのページ（16時〜）
P(''); P('■ 16時〜20:2x の着いたページ別（2つのページ ↔ ほか）')
lp = S['lp']['tableData']['rows']; tot = blk(16, 20)
two = [r for r in lp if r['landing_page_path'] in (NANO, NOSE)]
s2 = sum(int(r['sessions']) for r in two); c2 = sum(int(r['sessions_with_cart_additions']) for r in two); b2 = sum(int(r['sessions_that_completed_checkout']) for r in two)
P(f"2つのページ: 来訪 {s2}・カート {c2}・購入 {b2}")
bt = sum(int(ses[h]['sessions_that_completed_checkout']) for h in range(16, 21) if h in ses)
P(f"ほかのページ: 来訪 {tot[0]-s2}・カート {tot[1]-c2}（{(tot[1]-c2)/(tot[0]-s2):.1%}）・購入 {bt-b2}（{(bt-b2)/(tot[0]-s2):.2%}）｜来訪×3% ＝ {(tot[0]-s2)*0.03:.1f}")
# Meta（広告セット・時間ごと）
P(''); P('■ Meta（今日・広告セット）前半 ↔ 落ちた時間: 広告費｜表示｜クリック｜1人呼ぶ値段｜クリック率｜着いた数÷クリック｜Meta のカート')
ad = collections.defaultdict(dict)
for l in A:
    p = next(iter(__import__('csv').reader([l.strip()])))
    ad[p[1]][int(p[2][:2])] = [f(x) for x in p[3:8]]
for nm, pg in (('ナノガラス脱毛パッド２', NANO), ('スマートノーズEMS美顔器v2', NOSE)):
    for lab, a, b in [(f'0〜{CUT[pg]-1}時台', 0, CUT[pg] - 1), (f'{CUT[pg]}〜19時台', CUT[pg], 19)]:
        v = [sum(ad[nm].get(h, [0] * 5)[i] for h in range(a, b + 1)) for i in range(5)]
        P(f"{nm}｜{lab}｜{v[0]:,.0f}｜{v[1]:,.0f}｜{v[2]:.0f}｜{v[0]/v[2]:.0f}円｜{v[2]/v[1]:.2%}｜{v[3]/v[2]:.2f}｜{v[4]:.0f}")
tw = sum(sum(ad[nm].get(h, [0] * 5)[0] for h in range(CUT[pg], 20)) for nm, pg in (('ナノガラス脱毛パッド２', NANO), ('スマートノーズEMS美顔器v2', NOSE)))
P(f"落ちた時間に2つの広告セットで使った広告費: {tw:,.0f}円")
# 故障の印
P(''); P('■ 故障の印')
card = [x for x in S['orders']['nodes'] if 'shopify_payments' in x['paymentGatewayNames']]
import datetime
def jst(z): return (datetime.datetime.strptime(z, '%Y-%m-%dT%H:%M:%SZ') + datetime.timedelta(hours=9)).strftime('%H:%M')
P(f"①カードの注文（13時〜）: {len(card)}/{len(S['orders']['nodes'])}件・時刻 {' '.join(sorted(jst(x['createdAt']) for x in card))}")
P('②着いた数÷クリック: ' + '・'.join(f"{h}時台 {meta[h][3]/meta[h][2]:.2f}" for h in range(14, 20)))
P('③広告費: ' + '・'.join(f"{h}時台 {meta[h][0]:,.0f}" for h in range(14, 21)))
open('today_h20_1217.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
