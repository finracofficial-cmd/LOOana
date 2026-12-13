# -*- coding: utf-8 -*-
"""12/14 定例の深掘り（12/13 日 の終日）。数字は取得ファイル・data/daily から読む（このスクリプトに売上・広告費の数字は書かない）。
①前7日との差の中身 ②時間帯 ③着いたページ別 ④広告ごと（12/08〜09 に上げてから下げた4本 ↔ ほか）⑤印なしの注文・検索 ⑥前の晩（22〜23時台）
⑦広告の値段（同じキャンペーンどうし・押す人/1,000表示・表示1万回あたりの購入）⑧試し中の広告 ⑨商品ごとの注文数と見込み"""
import io, contextlib, json, csv, math, collections, datetime, glob, statistics as st, os
os.chdir('/home/user/LOOana'); D0 = 'scripts/daily/o1213/'; T = '2026-12-13'
out = []
def P(s=''): print(s); out.append(s)
def ple(k, l): return 1.0 if l <= 0 else min(1.0, sum(math.exp(-l + i * math.log(l) - math.lgamma(i + 1)) for i in range(int(k) + 1)))
def pge(k, l): return 1.0 if k <= 0 else max(0.0, 1 - ple(k - 1, l))
def ble(k, n, p): return sum(math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(int(k) + 1))
g = {}
with contextlib.redirect_stdout(io.StringIO()): exec(open('scripts/daily/w1213.py').read(), g)
WIN, agg, A, ACCT, ALLD, MAP = g['WIN'], g['agg'], g['A'], g['ACCT'], g['ALLD'], g['MAP']
def W(days):
    key = 'x' + '_'.join(days); WIN[key] = days; N, DC, Q, K = agg(days, key); return N, Q, K
def tot(days):
    N, Q, K = W(days); s = sum(N.values()); k = sum(K.values()); a = ACCT(days); return s, k, a, s - k - a
OR = {r['date']: int(r['orders']) for r in csv.DictReader(open('data/daily/daily_order_bands.csv'))}
MA = {}
for l in open(D0 + 'meta_acct_daily_1004_1213.txt'):
    if l[0] != '#': p = l.strip().split(','); MA[p[0]] = [int(x) for x in p[1:]]   # cost, imp, reach, clicks, lpv, atc, purchase
days = lambda a, b: [d for d in ALLD if a <= d <= b]
# ---- ① 前7日との差 ----
P7 = days('2026-12-06', '2026-12-12'); s1, k1, a1, p1 = tot([T]); s7, k7, a7, p7 = tot(P7)
m1 = (s1 - k1) / a1; m7 = (s7 - k7) / a7
o1 = OR[T]; o7 = sum(OR[d] for d in P7); c1 = MA[T][3]; c7 = sum(MA[d][3] for d in P7); i1 = MA[T][1]; i7 = sum(MA[d][1] for d in P7)
P(f'■ ① 12/13 と前7日（12/06〜12/12）: 利益 {p1:,.0f} ↔ {p7/7:,.0f}/日（差 {p1-p7/7:+,.0f}）＝ 倍率の分 {(m1-m7)*a1:+,.0f}・量の分 {(m7-1)*(a1-a7/7):+,.0f}')
P(f'  倍率 {m1:.2f} ↔ {m7:.2f}（×{m1/m7:.2f}）＝ 1注文の粗利 ×{((s1-k1)/o1)/((s7-k7)/o7):.2f}（{(s1-k1)/o1:,.0f}円 ↔ {(s7-k7)/o7:,.0f}円）× 注文÷クリック ×{(o1/c1)/(o7/c7):.2f}（{o1/c1:.2%} ↔ {o7/c7:.2%}）÷ クリック1回 ×{(a1/c1)/(a7/c7):.2f}（{a1/c1:.0f}円 ↔ {a7/c7:.0f}円｜CPM ×{(a1/i1)/(a7/i7):.2f}・クリック率 ×{(c1/i1)/(c7/i7):.2f}）')
e = c1 * o7 / c7; P(f'  クリック {c1:,} から前7日の買われ方で見込む注文 {e:.1f}件 → 実際 {o1}件（この数以下 {ple(o1, e):.2%}）')
P(f'  同じクリックで前7日どおり買われていたら: 利益 {e*(s7-k7)/o7 - a1:,.0f}・倍率 {e*(s7-k7)/o7/a1:.2f}')
sess = {r[0]: [int(x) for x in r[1:]] for r in json.load(open(D0 + 'sess_daily_1004_1213.json'))['rows']}
P(f'  来訪 {sess[T][0]:,} × 3% ＝ {sess[T][0]*0.03:.0f}件 ↔ 注文 {o1}件（{o1/sess[T][0]:.2%}）｜カートに入れた {sess[T][1]}（{sess[T][1]/sess[T][0]:.2%}）・決済画面 {sess[T][2]}・完了 {sess[T][3]}（決済画面から {sess[T][3]/sess[T][2]:.0%}）')
b7 = [sum(sess[d][i] for d in P7) for i in range(4)]
P(f'  前7日: カートに入れる割合 {b7[1]/b7[0]:.2%}・決済画面からの完了 {b7[3]/b7[2]:.0%}・来訪あたり購入 {b7[3]/b7[0]:.2%}')
last15 = ALLD[-15:]; P('  日ごと（来訪・注文・来訪あたり注文・カートに入れる割合・倍率）: ' + '｜'.join(f"{d[5:]} {sess[d][0]:,}・{OR[d]}・{OR[d]/sess[d][0]:.2%}・{sess[d][1]/sess[d][0]:.1%}・{(lambda t: (t[0]-t[1])/t[2])(tot([d])):.2f}" for d in last15[-8:]))
# ---- ② 時間帯 ----
N = json.load(open(D0 + 'night_hourly_0005_raw.json'))['data']
jst = lambda t: datetime.datetime.strptime(t, '%Y-%m-%dT%H:%M:%SZ') + datetime.timedelta(hours=9)
S = {}; H = {}
for r in N['s']['tableData']['rows']: S[jst(r['hour'])] = [int(r['sessions']), int(r['sessions_with_cart_additions']), int(r['sessions_that_reached_checkout']), int(r['sessions_that_completed_checkout'])]
for r in N['h']['tableData']['rows']: H[jst(r['hour'])] = int(r['orders'])
def blk(d, h0, h1):
    b = datetime.datetime.fromisoformat(d); hs = [b + datetime.timedelta(hours=h) for h in range(h0, h1 + 1)]
    return [sum(S.get(h, [0] * 4)[i] for h in hs) for i in range(4)] + [sum(H.get(h, 0) for h in hs)]
assert sum(blk(T, 0, 23)[4:]) == o1 and blk(T, 0, 23)[0] == sess[T][0], (blk(T, 0, 23), o1, sess[T])
PREV = days('2026-11-22', '2026-12-12')
P('')
P('■ ② 時間帯（12/13 ↔ 11/22〜12/12 の21日の同じ時間帯。来訪・カートに入れる割合・注文・来訪あたり注文）')
for lab, h0, h1 in (('0〜8時台', 0, 8), ('9〜17時台', 9, 17), ('18〜23時台', 18, 23)):
    x = blk(T, h0, h1); pv = [blk(d, h0, h1) for d in PREV]
    cr = sorted(v[1] / v[0] for v in pv); orr = sorted(v[4] / v[0] for v in pv); ex = x[0] * sum(v[4] for v in pv) / sum(v[0] for v in pv)
    P(f"  {lab}: 来訪 {x[0]}・カート {x[1]}（{x[1]/x[0]:.1%}｜21日 {cr[0]:.1%}〜{cr[-1]:.1%}・中央値 {st.median(cr):.1%}・今日より低い日 {sum(c < x[1]/x[0] for c in cr)}/21）・決済画面 {x[2]}・完了 {x[3]}・注文 {x[4]}（来訪あたり {x[4]/x[0]:.2%}｜21日 {orr[0]:.2%}〜{orr[-1]:.2%}・今日より低い日 {sum(c < x[4]/x[0] for c in orr)}/21｜来訪からの見込み {ex:.1f}件 → この数以下 {ple(x[4], ex):.1%}）")
# 夜（22時〜翌8時台）: 12/12 の夜まで（今夜は 23時台まで）
def night(d):
    b = datetime.datetime.fromisoformat(d) + datetime.timedelta(hours=22); hs = [b + datetime.timedelta(hours=h) for h in range(11)]
    return [sum(S.get(h, [0] * 4)[i] for h in hs) for i in range(4)] + [sum(H.get(h, 0) for h in hs)]
nv = [(d, night(d)) for d in days('2026-11-21', '2026-12-12')]
P('  夜（22時〜翌8時台）の注文・カートに入れる割合: ' + '・'.join(f"{d[5:]}の夜 {v[4]}件/{v[1]/v[0]:.1%}" for d, v in nv[-8:]) + f"｜12/08 までの19晩 {min(v[4] for _, v in nv[:-3])}〜{max(v[4] for _, v in nv[:-3])}件")
# ---- ⑥ 前の晩（22〜23時台だけ。0時台以降はまだ無い） ----
P('')
P('■ ⑥ 今夜（12/13 の 22〜23時台）と前の晩の同じ2時間: 来訪・カート・決済画面・完了・注文')
for d in days('2026-12-04', '2026-12-13'):
    x = blk(d, 22, 23); P(f"  {d[5:]}: 来訪 {x[0]}・カート {x[1]}（{x[1]/x[0]:.1%}）・決済画面 {x[2]}・完了 {x[3]}・注文 {x[4]}")
pv = [blk(d, 22, 23) for d in days('2026-11-21', '2026-12-08')]; x = blk(T, 22, 23)
P(f"  11/21〜12/08 の18晩: 注文 {min(v[4] for v in pv)}〜{max(v[4] for v in pv)}件（中央値 {st.median(v[4] for v in pv):.0f}）・カートに入れる割合 {min(v[1]/v[0] for v in pv):.1%}〜{max(v[1]/v[0] for v in pv):.1%}（中央値 {st.median(v[1]/v[0] for v in pv):.1%}）→ 今夜 注文 {x[4]}件・{x[1]/x[0]:.1%}")
P(f"  22〜23時台の注文のうちカード（Shopify Payments）: 12/11 {N['c1211']['count']}/{N['t1211']['count']}・12/12 {N['c1212']['count']}/{N['t1212']['count']}・12/13 {N['c1213']['count']}/{N['t1213']['count']}｜12/13 に連絡先まで入れて止めた決済 {N['d1213']['count']}件（11/27〜12/10 は 9〜15件）")
od = [o for o in N['od']['nodes'] if jst(o['createdAt']) >= datetime.datetime(2026, 12, 12, 22)]
P('  12/13 22:00 からの注文: ' + '・'.join(f"{o['name']} {jst(o['createdAt']).strftime('%H:%M')} {'カード' if 'shopify_payments' in o['paymentGatewayNames'] else '/'.join(o['paymentGatewayNames'])}" for o in od))
# ---- ③ 着いたページ別 ----
NAME = {'washable-reusable-fuzz-remover': 'ナノガラス脱毛パッド', 'vacuum-adsorption-car-mobile-phone-folding-360-rotating-suction-cup-bracket': 'W固定スマホ車載ホルダー', 'portable-small-wireless-mini-dust-blower': '4-in-1マルチクリーナー',
        'nano-fine-fiber-defogging-and-windproof-window-cleaning-brush': '伸縮ガラスクリーナー', 'high-end-nose-massager-white': 'スマートノーズEMS美顔器', 'car-day-and-night-sun-goggles': '2WAY防眩サンバイザー',
        'outdoor-warming-heated-blanket-shawl': '3WAY着る電気ブランケット', 'soft-silicone-car-squeegee-integrated-windshield-glass-scraper-tool-scratch-free-paint-safe-auto-washing-accessory-for-home-use': 'ワイド水切りワイパー',
        'student-children-cushion-chair-waist-support': '姿勢サポートチェア', 'soft-super-sports-shock-absorption-sweat-absorbent-sockliner-with-massage-function': '快適マジックインソール', 'car-phone-holder-in-car-dashboard': '360°マルチクリップ車載スマホホルダー',
        'waterproof-film-for-car-rearview-mirror': 'クリアビューレインガードフィルム', 'crystal-combination-glass-nail-file': 'ナノガラス爪やすり',
        'winter-sweatwear-men-plush-thick-fleece-sweatpant-lambswool-thermal-trousers-casual-pants-waterproof-windproof-warm-cotton-pants': '防風あったか裏起毛パンツ', 'heart-shaped-crystal-gua-sha-tool-for-facial-massage': 'むくみ取りかっさ'}
L1 = {r[0]: [int(x) for x in r[1:]] for r in json.load(open(D0 + 'lp_1213_raw.json'))['rows']}; L7 = {r[0]: [int(x) for x in r[1:]] for r in json.load(open(D0 + 'lp_1206_1212_raw.json'))['rows']}
P('')
P('■ ③ 着いた商品ページ別（12/13 ↔ 12/06〜12/12）: 来訪・カート（割合｜前7日の割合・見込み・この数以下）・決済画面・購入（前7日の買う割合からの見込み・この数以下）')
tc = te = tp = tpe = 0
for pth, v in sorted(L1.items(), key=lambda x: -x[1][0]):
    k = pth.replace('/products/', '')
    if k not in NAME or pth not in L7 or v[0] < 20: continue
    b = L7[pth]; ec = v[0] * b[1] / b[0]; ep = v[0] * b[3] / b[0]; tc += v[1]; te += ec; tp += v[3]; tpe += ep
    P(f"  {NAME[k]}: 来訪 {v[0]}・カート {v[1]}（{v[1]/v[0]:.1%}｜{b[1]/b[0]:.1%}・見込み {ec:.1f}・{ple(v[1], ec):.0%}）・決済画面 {v[2]}・購入 {v[3]}（見込み {ep:.1f}・{ple(v[3], ep):.0%}）")
P(f"  上の合計: カート {tc}（見込み {te:.1f}・この数以下 {ple(tc, te):.1%}）・購入 {tp}（見込み {tpe:.1f}・{ple(tp, tpe):.1%}）")
# ---- ④ 広告ごと ----
V = collections.defaultdict(lambda: collections.defaultdict(lambda: [0, 0, 0]))   # ad_id → date → cost, imp, clicks
NM = {}
for r in csv.DictReader(open('data/daily/daily_ad_video.csv', encoding='utf-8')):
    x = V[r['ad_id']][r['date']]; x[0] += int(r['cost']); x[1] += int(r['imp']); x[2] += int(r['link_clicks']); NM[r['ad_id']] = (r['campaign'], r['adset'], r['ad'])
ALIAS = {'52575817432012': '52550574687012', '52575817434812': '52550574687012'}   # W固定スマホ車載ホルダー（主）の印
U = collections.defaultdict(lambda: collections.defaultdict(int))
for r in csv.DictReader(open('data/daily/daily_utm_content.csv', encoding='utf-8')):
    c = r['utm_content']
    if c == 'Facebook_UA' and r['utm_campaign'] == '6966272711008': c = '6966272711208'
    U[ALIAS.get(c, c)][r['date']] += int(r['orders'])
F = collections.defaultdict(lambda: [0, 0, 0, 0])
for r in json.load(open(D0 + 'extras_1213_raw.json'))['data']['adfun_1213']['tableData']['rows']:
    c = r['utm_content']
    if c == 'Facebook_UA' and r['utm_campaign'] == '6966272711008': c = '6966272711208'
    c = ALIAS.get(c, c)
    for i, kx in enumerate(('sessions', 'sessions_with_cart_additions', 'sessions_that_reached_checkout', 'sessions_that_completed_checkout')): F[c][i] += int(r[kx])
BASE = days('2026-11-27', '2026-12-07'); MID = days('2026-12-08', '2026-12-10')
FOUR = ['52565416390412', '52574893796212', '6982375685008', '52573510000212']
full = lambda a: f"{NM[a][1]} 広告{NM[a][2]}"
rows = []
for a in V:
    kb = sum(V[a][d][2] for d in BASE if d in V[a]); k1_ = V[a].get(T, [0, 0, 0])[2]
    if kb < 300 or not k1_: continue
    ob = sum(U[a].get(d, 0) for d in BASE); rows.append((a, k1_, V[a][T][0], U[a].get(T, 0), k1_ * ob / kb, ob / kb, sum(U[a].get(d, 0) for d in MID), sum(V[a][d][2] for d in MID if d in V[a])))
P('')
P('■ ④ 広告ごと（12/13・印つきの注文）: クリック・広告費・注文（11/27〜12/07 の買われ方からの見込み）・来訪→カート→決済画面→購入（Shopify sessions の印）')
for grp, sel in (('12/08〜09 に上げて 12/10 に下げた4本', [r for r in rows if r[0] in FOUR]), ('ほかの続けて出ている広告', [r for r in rows if r[0] not in FOUR])):
    o = sum(r[3] for r in sel); e = sum(r[4] for r in sel); k = sum(r[1] for r in sel); c = sum(r[2] for r in sel)
    f = [sum(F[r[0]][i] for r in sel) for i in range(4)]; om = sum(r[6] for r in sel); km = sum(r[7] for r in sel); em = sum(r[5] * r[7] for r in sel)
    P(f"  {grp}（{len(sel)}本）: クリック {k:,}・広告費 {c:,}・注文 {o}（見込み {e:.1f}・この数以下 {ple(o, e):.1%}｜来た100人に {o/k*100:.2f}件）｜来訪 {f[0]}・カート {f[1]}（{f[1]/f[0]:.1%}）・決済画面 {f[2]}・購入 {f[3]}（決済画面から {f[3]/max(1,f[2]):.0%}）｜12/08〜12/10 は 注文 {om}（見込み {em:.1f}・{ple(om, em):.1%}）")
    for r in sorted(sel, key=lambda r: -r[2]):
        a = r[0]; P(f"    {full(a)}: クリック {r[1]}・{r[2]:,}円（1人 {r[2]/r[1]:.0f}円）・注文 {r[3]}（見込み {r[4]:.1f}・{ple(r[3], r[4]):.0%}｜前は来た100人に {r[5]*100:.2f}件）｜来訪 {F[a][0]}・カート {F[a][1]}・決済画面 {F[a][2]}・購入 {F[a][3]}")
# ---- ⑤ 印なしの注文・検索 ----
EX = json.load(open(D0 + 'extras_1213_raw.json'))['data']
un = collections.defaultdict(lambda: collections.defaultdict(int))
for r in EX['untag_day']['tableData']['rows']: un[r['day'][:10]][r['order_referrer_source'] or '参照元なし'] += int(r['orders'])
P('')
P('■ ⑤ 広告の印（utm）が無い注文（日ごと・参照元別）')
P('  ' + '｜'.join(f"{d[5:]} {sum(un[d].values())}（" + '・'.join(f'{k} {v}' for k, v in sorted(un[d].items())) + '）' for d in days('2026-12-06', '2026-12-13')))
bs = days('2026-11-27', '2026-12-07'); rate = sum(sum(un[d].values()) for d in bs) / len(bs)
n2 = sum(sum(un[d].values()) for d in ('2026-12-10', '2026-12-11')); P(f"  11/27〜12/07 は 1日 {rate:.1f}件 → 12/10〜12/11 の2日で {n2}件（見込み {rate*2:.1f}・この数以下 {ple(n2, rate*2):.2%}）→ 12/13 は {sum(un[T].values())}件（この数以下 {ple(sum(un[T].values()), rate):.0%}）")
sd = {r['day'][:10]: [int(r[k]) for k in ('sessions', 'sessions_with_cart_additions', 'sessions_that_reached_checkout', 'sessions_that_completed_checkout')] for r in EX['search_day']['tableData']['rows']}
bs2 = days('2026-11-27', '2026-12-09'); bsum = [sum(sd[d][i] for d in bs2) for i in range(4)]; t2 = [sd['2026-12-10'][i] + sd['2026-12-11'][i] for i in range(4)]
P(f"  検索から来た人: 11/27〜12/09 来訪 {bsum[0]}・カート {bsum[1]}（{bsum[1]/bsum[0]:.1%}）・購入 {bsum[3]}（{bsum[3]/bsum[0]:.1%}）→ 12/10〜12/11 の2日で 来訪 {t2[0]}・購入 {t2[3]}（見込み {t2[0]*bsum[3]/bsum[0]:.1f}・この数以下 {ple(t2[3], t2[0]*bsum[3]/bsum[0]):.1%}）→ 12/13 来訪 {sd[T][0]}・カート {sd[T][1]}（{sd[T][1]/sd[T][0]:.1%}）・購入 {sd[T][3]}（見込み {sd[T][0]*bsum[3]/bsum[0]:.1f}）")
md = collections.defaultdict(dict)
for r in EX['medium_day']['tableData']['rows']: md[r['day'][:10]][r['utm_medium'] or 'なし'] = [int(r[k]) for k in ('sessions', 'sessions_with_cart_additions', 'sessions_that_reached_checkout', 'sessions_that_completed_checkout')]
pb = [sum(md[d]['paid'][i] for d in bs) for i in range(4)]; pm = [sum(md[d]['paid'][i] for d in MID) for i in range(4)]; p1_ = md[T]['paid']
P(f"  広告から来た人（utm_medium=paid）: 11/27〜12/07 カート {pb[1]/pb[0]:.2%}・来訪あたり購入 {pb[3]/pb[0]:.2%}・決済画面からの完了 {pb[3]/pb[2]:.0%} → 12/08〜12/10 {pm[1]/pm[0]:.2%}・{pm[3]/pm[0]:.2%}・{pm[3]/pm[2]:.0%} → 12/13 来訪 {p1_[0]}・カート {p1_[1]}（{p1_[1]/p1_[0]:.2%}）・購入 {p1_[3]}（{p1_[3]/p1_[0]:.2%}・見込み {p1_[0]*pb[3]/pb[0]:.1f}／12/08〜10 の割合なら {p1_[0]*pm[3]/pm[0]:.1f} → この数以下 {ple(p1_[3], p1_[0]*pm[3]/pm[0]):.1%}）・決済画面からの完了 {p1_[3]/p1_[2]:.0%}")
dl = sorted((md[d]['paid'][3] / md[d]['paid'][0], d) for d in md if 'paid' in md[d]); P('  広告から来た人の来訪あたり購入（11/27〜12/13 の16日・低い順）: ' + '・'.join(f"{d[5:]} {v:.2%}" for v, d in dl[:5]))
# ---- ⑦ 広告の値段 ----
C = collections.defaultdict(lambda: collections.defaultdict(lambda: [0, 0, 0]))
for l in open(D0 + 'ad_level_1026_1213.txt'):
    if l[0] == '#': continue
    d, c, a_, ad, cost, imp, clk = l.strip().split(','); x = C[c][d]; x[0] += int(cost); x[1] += int(imp); x[2] += int(clk)
B0 = days('2026-11-18', '2026-11-24')
def same(ds):
    cs = [c for c in C if sum(C[c][d][0] for d in B0 if d in C[c]) > 0 and sum(C[c][d][0] for d in ds if d in C[c]) > 0]
    w = {c: sum(C[c][d][1] for d in ds if d in C[c]) for c in cs}; tw = sum(w.values())
    f = lambda dd, j: sum(w[c] / tw * (sum(C[c][d][j] for d in dd if d in C[c]) / sum(C[c][d][1] for d in dd if d in C[c])) for c in cs)
    return f(B0, 0) * 1000, f(ds, 0) * 1000, f(B0, 2), f(ds, 2), len(cs)
P('')
P('■ ⑦ 広告の値段（同じキャンペーンどうし・今の表示の割合でそろえた値。11/18〜24 → その日）')
for lab, ds in (('12/11', ['2026-12-11']), ('12/12', ['2026-12-12']), ('12/13', [T])):
    c0, c1_, r0, r1, n = same(ds); P(f"  {lab}（{n}本）: CPM {c0:,.0f} → {c1_:,.0f}（{c1_/c0-1:+.0%}）・クリック率 {r0:.2%} → {r1:.2%}（{r1/r0-1:+.0%}）・クリック1回 {c0/r0/1000:.0f} → {c1_/r1/1000:.0f}円（{(c1_/r1)/(c0/r0)-1:+.0%}）")
def acct(ds): return [sum(MA[d][i] for d in ds) for i in (0, 1, 3, 6)]
b = acct(B0)
for lab, ds in (('11/18〜24', B0), ('11/30〜12/07', days('2026-11-30', '2026-12-07')), ('12/08〜12/10', MID), ('12/11〜12/12', ['2026-12-11', '2026-12-12']), ('12/13', [T])):
    x = acct(ds); P(f"  アカウント {lab}: 1,000回で押す人 {x[2]/x[1]*1000:.1f}人・表示1万回あたりの購入（Meta 計上）{x[3]/x[1]*1e4:.2f}件・CPM {x[0]/x[1]*1000:,.0f}・クリック1回 {x[0]/x[2]:.0f}円")
P('  アカウントのクリック1回（15日）: ' + '・'.join(f"{d[5:]} {MA[d][0]/MA[d][3]:.0f}" for d in last15))
# ---- ⑧ 試し中の広告 ----
P('')
P('■ ⑧ 試し中（出してからの通算・Meta と印つきの注文）')
def trial(ad, since, lab, extra=''):
    ds = [d for d in sorted(V[ad]) if d >= since]; c = sum(V[ad][d][0] for d in ds); i = sum(V[ad][d][1] for d in ds); k = sum(V[ad][d][2] for d in ds); o = sum(U[ad].get(d, 0) for d in ds)
    P(f"  {lab}（{since[5:]}〜・{len(ds)}日）: 広告費 {c:,}・クリック {k}（クリック率 {k/i:.2%}・1人呼ぶ値段 {c/k:.0f}円）・印つきの注文 {o}件{extra}｜12/13 だけ: {V[ad].get(T, [0, 0, 0])[0]:,}円・{V[ad].get(T, [0, 0, 0])[2]}クリック（{V[ad].get(T, [0, 0, 0])[0]/max(1,V[ad].get(T, [0, 0, 0])[2]):.0f}円）・注文 {U[ad].get(T,0)}・来訪 {F[ad][0]}／カート {F[ad][1]}／決済画面 {F[ad][2]}／購入 {F[ad][3]}")
trial('52591064841012', '2026-12-06', 'ナノガラス脱毛パッド２冬テスト'); trial('6982375685008', '2026-12-06', 'ナノガラス脱毛パッド２（今の広告A・同じ期間）')
trial('52592441998612', '2026-12-12', '伸縮ガラスクリーナー sabu2（12/12 18:20〜12/13 22:23 停止）'); trial('52565416390412', '2026-12-12', '伸縮ガラスクリーナー（主）の広告A（同じ2日）'); trial('52592441284412', '2026-12-12', '快適マジックインソール v4（12/12 18:09〜12/13 01:37 停止）')
trial('52592575454012', '2026-12-13', '快適マジックインソール v4-2 広告A（11:21〜22:22 停止）'); trial('52592594340212', '2026-12-13', '快適マジックインソール v4-2 広告B（15:47〜）'); trial('52592577642612', '2026-12-13', 'クリア仕上げガラスクロス v2（11:29〜22:12 停止）'); trial('52592597754212', '2026-12-13', '車用ヒートシートクッション（16時台〜）')
trial('52591066737012', '2026-12-06', '360°マルチクリップ車載スマホホルダー 広告C'); trial('52585953590612', '2026-12-06', '360°マルチクリップ車載スマホホルダー 広告B（同じ期間）')
nano = {r[0]: r for r in json.load(open(D0 + 'utm_content_nano_1213_raw.json'))['rows']}
for adid, lab in (('52591064841012', '冬テスト'), ('6982375685008', '今の広告A')):
    r = nano[adid]; gross = int(r[2]); disc = -int(r[3]); ks = [k for k in range(4) if (gross - 790 * k) % 3980 == 0]; assert ks, gross; units = (gross - 790 * ks[0]) // 3980   # 有料の優先配送（790円）が混ざる注文がある
    c = sum(V[adid][d][0] for d in V[adid] if '2026-12-06' <= d <= T); gp = gross - disc - units * 757
    P(f"  {lab} 12/06〜12/13（8日・印つき）: {r[1]}注文・{units}個・売上（値引後）{gross-disc:,}・広告費 {c:,} → 売上÷広告費 {(gross-disc)/c:.2f}・倍率 {gp/c:.2f}（原価は1個 757円＝高いほうの色で置いた）・利益 {gp-c:+,.0f}")
# ---- ⑨ 商品ごとの注文数 ----
OB = collections.defaultdict(dict)
for f in sorted(glob.glob('scripts/daily/o1*/orders_by_product_*.txt')):
    for l in open(f):
        if l[0] == '#': continue
        q = l.strip().split(',')
        if len(q) >= 3 and q[0][:5] == '2026-' and q[2].isdigit(): OB[q[1]][q[0]] = int(q[2])
AN = json.load(open(D0 + 'an1214_out.json'))
P('')
P('■ ⑨ 商品ごと（12/13）: 注文・個数・倍率・利益（広告費）｜前7日の「広告費あたりの注文」からの見込みと、この数以下（以上）になる確率')
for o in AN:
    n = o['n']
    if not o['a1']: continue
    a7_ = A(P7, n); o7_ = sum(OB[n].get(d, 0) for d in P7); k = OB[n].get(T, 0)
    if a7_ and o7_:
        e = o['a1'] * o7_ / a7_; pr = f"見込み {e:.1f}件・{'以下 ' + format(ple(k, e), '.0%') if k <= e else '以上 ' + format(pge(k, e), '.0%')}"
    else: pr = '前7日の注文なし'
    m = '—' if o['m1'] is None else f"{o['m1']:.2f}"
    P(f"  {n}: {k}注文・{o['q1']}個・倍率 {m}・利益 {o['p1']:+,.0f}（広告 {o['a1']:,.0f}）｜{pr}｜12/12 {('—' if o['m0'] is None else format(o['m0'], '.2f'))}・7日 {('—' if o['m7'] is None else format(o['m7'], '.2f'))}（{o['p7']:+,.0f}）")
cat = json.load(open(D0 + 'utm_camp_1213_raw.json'))['rows']; c7 = json.load(open(D0 + 'utm_camp_1207_1213_raw.json'))['rows']
P('  カタログ全部（テスト）の印つきの注文（utm_campaign 6966272711008）: 12/13 ' + '・'.join(f"{r[1]}注文・売上 {int(r[2])+int(r[3]):,}" for r in cat if r[0] == '6966272711008') + f"・広告費 {g['CAT']([T]):,.0f}｜7日 " + '・'.join(f"{r[1]}注文・売上 {int(r[2])+int(r[3]):,}" for r in c7 if r[0] == '6966272711008') + f"・広告費 {g['CAT'](days('2026-12-06', T)):,.0f}")
open(D0 + 'deep_1214.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
