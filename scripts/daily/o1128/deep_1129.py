# -*- coding: utf-8 -*-
"""11/29 定例の深掘り（11/28 の実績）。
① 11/28 の利益を、前7日（11/21〜27）の平均との差（倍率の分・量の分）に分ける。差の大きい商品も並べる
② 消化（広告費 ÷ その日の最終日予算の合計）を日ごとに並べる
③ 同じキャンペーンの中での CPM・クリック率・クリック1回の値段: 11/18〜24（上がる前）→ 11/25〜27 → 11/28（毎朝1行載せると決めた数字）と、11/28 の時間帯別
④ W固定スマホ車載ホルダー（4日続けて 1.25 未満）: 商品ページの段ごとの数を 11/25〜28 の4日でまとめて見る
⑤ 新商品2本の2日目（サンバイザー・ガラスクロス）: 基準5 のクリック率・出してからの通算・案の線（2日目までの通算 1.5／当たりの 1.94）／レインガードフィルム v2 の 3-A
⑥ アカウントのクリック1回の値段（日別）
⑦ 入口別（social／direct）の来訪と買う率: 11/28 ↔ 11/22〜27
入力: w1128.py（CSV）・budget-snapshots.csv・ad_level_1026_1128.txt・meta_ad_1127_raw.json・meta_ad_1128_raw.json・hourly_1128_raw.txt・lp_1128_raw.json・../o1127/lp_wfix_daily_1112_1127_raw.json・lp_new_products_1128_raw.json・
      ../o1127/lp_new_products_1127_raw.json・orders_by_product_1127_1128.txt・meta_acct_daily_1004_1128.txt・sess_source_1128_raw.json・../o11xx/sess_source_*_raw.json・../ic1127/cloth/products_recent_2156_raw.json"""
import io, contextlib, json, os, csv, math, collections, datetime, glob
D0 = os.path.dirname(os.path.abspath(__file__)) + '/'; os.chdir(D0 + '../../..')
g = {}
with contextlib.redirect_stdout(io.StringIO()): exec(open('scripts/daily/w1128.py').read(), g)
A, ALLD, agg, WIN, ACCT = g['A'], g['ALLD'], g['agg'], g['WIN'], g['ACCT']
out = []
def P(s=''): print(s); out.append(s)
T = '2026-11-28'; PV = ('2026-11-21', '2026-11-27')
def tot(days):
    k = 'x' + days[0] + days[-1]; WIN[k] = days; N, DC, Q, K = agg(days, k); return sum(N.values()), sum(K.values()), ACCT(days), N, K
ple = lambda k, l: sum(math.exp(-l + i * math.log(l) - math.lgamma(i + 1)) for i in range(k + 1))
bino = lambda k_, n_, p_: sum(math.comb(n_, i) * p_ ** i * (1 - p_) ** (n_ - i) for i in range(k_ + 1))
z = lambda x: 0 if x in ('null', '') else int(x)
def mrows(f): return [l.strip().split(',') for l in json.load(open(D0 + f))['data']['data'].split('\n')[1:] if l.strip()]
# ---- ① ----
s, k, a, N, K = tot([T]); p = s - k - a; D7p = ALLD[-8:-1]; assert (D7p[0], D7p[-1]) == PV; s7, k7, a7, N7, K7 = tot(D7p); m7 = (s7 - k7) / a7; m = (s - k) / a
P(f"■ ① 11/28 の利益 {p:,.0f}（倍率 {m:.2f}・広告費 {a:,.0f}・暫定）↔ 前の7日（11/21〜27）の平均 {(s7-k7-a7)/7:,.0f}/日（倍率 {m7:.2f}・広告費 {a7/7:,.0f}/日）")
P(f"  差 {p-(s7-k7-a7)/7:+,.0f} ＝ 倍率の分 {(m-m7)*a:+,.0f} ＋ 量の分 {(m7-1)*(a-a7/7):+,.0f}")
mv = []
for n in set(N) | set(N7) | {x for x in g['MAP'] if A([T], x) or A(D7p, x)}:
    gp = N.get(n, 0) - K.get(n, 0); ad = A([T], n); gp7 = N7.get(n, 0) - K7.get(n, 0); ad7 = A(D7p, n); mv.append((gp - ad - (gp7 - ad7) / 7, n, gp, ad, gp7, ad7))
P('  前7日の平均との差が大きい商品（±8,000円以上）:')
for dlt, n, gp, ad, gp7, ad7 in sorted(mv):
    if abs(dlt) >= 8000: P(f"    {n}: 利益 {gp-ad:+,.0f}（倍率 {gp/ad if ad else 0:.2f}・広告費 {ad:,.0f}）↔ 前7日の平均 {(gp7-ad7)/7:+,.0f}/日（{gp7/ad7 if ad7 else 0:.2f}・{ad7/7:,.0f}）＝ {dlt:+,.0f}")
# ---- ② 消化 ----
SN = collections.defaultdict(dict)
for r in csv.DictReader(open('data/budget-snapshots.csv')): SN[r['snapshot_date']][(r['campaign'], r['adset'])] = int(r['daily_budget'])
nxt = lambda d: (datetime.date.fromisoformat(d) + datetime.timedelta(1)).isoformat()
P('■ ② 消化（その日の広告費 ÷ 翌日 00時台の記録の日予算の合計。途中で出した・止めた商品がある日はずれる）')
line = []
for d in ALLD[-14:]:
    b = sum(SN[nxt(d)].values()) if nxt(d) in SN else 0; line.append(f"{d[5:]}（{g['wd'](d)}）{ACCT([d])/b:.0%}" if b else f"{d[5:]} —")
P('  ' + '・'.join(line))
b28 = sum(SN['2026-11-29'].values()); P(f"  11/28: {a:,.0f} ÷ {b28:,} ＝ {a/b28:.1%}（広告費は暫定・途中の出稿や停止はなし）")
# ---- ③ 同じキャンペーンの中（3つの時期） ----
R = collections.defaultdict(lambda: collections.defaultdict(lambda: [0, 0, 0]))
for l in open(D0 + 'ad_level_1026_1128.txt'):
    if l[0] == '#': continue
    d, c, a_, ad, cost, imp, clk = l.strip().split(','); x = R[c][d]; x[0] += int(cost); x[1] += int(imp); x[2] += int(clk)
PER = (('11/18〜24', '2026-11-18', '2026-11-24'), ('11/25〜27', '2026-11-25', '2026-11-27'), ('11/28', T, T))
def per(c, lo, hi): v = [x for d, x in R[c].items() if lo <= d <= hi]; return [sum(x[i] for x in v) for i in range(3)]
P('■ ③ 同じキャンペーンの中: CPM｜クリック率｜クリック1回の値段（11/18〜24 → 11/25〜27 → 11/28）')
W8 = {}; agg3 = [[0, 0, 0] for _ in PER]
for c in sorted(R, key=lambda c: -R[c].get(T, [0])[0]):
    v = [per(c, lo, hi) for _, lo, hi in PER]
    if v[2][0] < 1000: continue
    if v[0][1] < 5000 or v[1][1] < 2000: P(f"  {c}: （前の配信が少ない）→ 11/28 CPM {v[2][0]/v[2][1]*1000:,.0f}・クリック率 {v[2][2]/v[2][1]:.2%}・クリック1回 {v[2][0]/max(1,v[2][2]):.0f}円"); continue
    w = v[2][1]
    for i in range(3): agg3[i][0] += v[i][0] / v[i][1] * w; agg3[i][2] += v[i][2] / v[i][1] * w; agg3[i][1] += w   # どの時期も「11/28 の表示の割合」で重みをつける（顔ぶれの違いを除く）
    P(f"  {c}: CPM " + ' → '.join(f"{x[0]/x[1]*1000:,.0f}" for x in v) + '｜クリック率 ' + ' → '.join(f"{x[2]/x[1]:.2%}" for x in v) + '｜クリック1回 ' + ' → '.join(f"{x[0]/max(1,x[2]):.0f}" for x in v) + f"円（11/28 は 11/18〜24 の {(v[2][0]/v[2][2])/(v[0][0]/v[0][2])-1:+.0%}）")
P('  上の合計（11/28 の表示の割合でそろえた）: CPM ' + ' → '.join(f"{x[0]/x[1]*1000:,.0f}" for x in agg3) + '｜クリック率 ' + ' → '.join(f"{x[2]/x[1]:.2%}" for x in agg3) + '｜クリック1回 ' + ' → '.join(f"{x[0]/x[2]:.0f}" for x in agg3) + f"円（11/28 は 11/18〜24 の CPM {agg3[2][0]/agg3[0][0]-1:+.0%}・クリック1回 {(agg3[2][0]/agg3[2][2])/(agg3[0][0]/agg3[0][2])-1:+.0%}）")
MH = {}
for l in open(D0 + 'hourly_1128_raw.txt'):
    if l.startswith('MH,'): _, h, c_, i_, lpv, atc, pu, lk_ = l.strip().split(','); MH[int(h)] = (int(c_), int(i_), int(lk_))
for lab, hs in (('0〜10時台', range(0, 11)), ('11〜16時台', range(11, 17)), ('17〜23時台', range(17, 24))):
    c_, i_, k_ = (sum(MH[h][j] for h in hs) for j in range(3)); out.append(f"    11/28 の {lab}: 広告費 {c_:,}・CPM {c_/i_*1000:,.0f}・クリック率 {k_/i_:.2%}・クリック1回 {c_/k_:.0f}円"); print(out[-1])
# ---- ④ W固定（4日まとめて） ----
wd_ = [[r_[0][:10]] + [int(x) for x in r_[1:]] for r_ in json.load(open('scripts/daily/o1127/lp_wfix_daily_1112_1127_raw.json'))['rows']]; assert wd_[-1][0] == '2026-11-27' and wd_[0][0] == '2026-11-12'
lw = [r_ for r_ in json.load(open(D0 + 'lp_1128_raw.json'))['rows'] if 'vacuum-adsorption-car-mobile-phone' in r_[0]]; assert len(lw) == 1; wd_.append([T] + [int(x) for x in lw[0][1:]])
l4 = [r_ for r_ in wd_ if r_[0] >= '2026-11-25']; b13 = [r_ for r_ in wd_ if r_[0] <= '2026-11-24']; assert len(l4) == 4 and len(b13) == 13
s4, c4, k4, d4 = (sum(r_[i] for r_ in l4) for i in (1, 2, 3, 4)); sb, cb, kb, db = (sum(r_[i] for r_ in b13) for i in (1, 2, 3, 4))
cw = 'W固定スマホ車載ホルダー'; mw = {d: (lambda x: (x[3].get(cw, 0) - x[4].get(cw, 0)) / A([d], cw))(tot([d])) for d in ALLD[-4:]}
t = R[cw][T]; pvw = per(cw, '2026-11-18', '2026-11-24')
P('■ ④ W固定スマホ車載ホルダー（倍率 ' + '・'.join(f'{d[5:]} {v:.2f}' for d, v in mw.items()) + '＝4日続けて 1.25 未満。11/27 00:17 に -sab を 10,400→8,500 にしたので、次に動かせるのは 11/30）')
P(f"  Meta（11/28）: 広告費 {t[0]:,}・クリック {t[2]}（クリック率 {t[2]/t[1]:.2%}・クリック1回 {t[0]/t[2]:.0f}円）↔ 11/18〜24 は {pvw[0]/7:,.0f}/日・{pvw[2]/7:.0f}クリック/日（{pvw[2]/pvw[1]:.2%}・{pvw[0]/pvw[2]:.0f}円）")
P('  商品ページに着いた来訪（Shopify・日別）: ' + '・'.join(f'{r_[0][5:]} 来訪 {r_[1]}／カート {r_[2]}／決済画面 {r_[3]}／購入 {r_[4]}' for r_ in l4))
e4 = s4 * db / sb; ec4 = s4 * cb / sb
P(f"  4日の計: 来訪 {s4}・カート {c4}（{c4/s4:.1%}）・決済画面 {k4}・購入 {d4}（{d4/s4:.2%}）↔ 11/12〜24 の13日: カート {cb/sb:.1%}・購入 {db/sb:.2%}・購入÷決済画面 {db/kb:.0%}")
P(f"  来訪 {s4} × 13日の買う率 ＝ 見込み {e4:.1f}件 → 実際 {d4}件（{d4}件以下 {ple(d4, e4):.1%}）｜カートは見込み {ec4:.1f} → {c4}（{c4}以下 {ple(c4, ec4):.0%}）｜決済画面 {k4}人のうち購入 {d4}（13日の完了率 {db/kb:.0%} なら {d4}人以下 {bino(d4, k4, db/kb):.1%}）")
# ---- ⑤ 新商品の2日目 ----
M27 = mrows('meta_ad_1127_raw.json'); M = mrows('meta_ad_1128_raw.json')
PR = {p_['handle']: p_ for p_ in json.load(open('scripts/daily/ic1127/cloth/products_recent_2156_raw.json'))['data']['products']['nodes']}
OB = collections.defaultdict(lambda: [0, 0, 0])   # (date,name) -> orders, 売上（値引後）, 個数
for l in open(D0 + 'orders_by_product_1127_1128.txt', encoding='utf-8'):
    if l[0] == '#': continue
    d, n, o, gr, dc, q = l.strip().split(','); OB[(d, n)] = [int(o), int(gr) - int(dc), int(q)]
def lpsum(f, hd):
    r_ = [x for x in json.load(open(f))['rows'] if hd in x[0]]; return [sum(int(x[i]) for x in r_) for i in (2, 3, 4, 5)]
P('■ ⑤ 新商品2本の2日目（11/28・広告費は暫定）')
for nm_, hd, cg in (('2WAY防眩サンバイザー', 'car-day-and-night-sun-goggles', None), ('クリア仕上げガラスクロス', 'thickened-magic-cleaning-cloth', '30')):
    r1 = [r_ for r_ in M27 if r_[1] == nm_]; r2 = [r_ for r_ in M if r_[1] == nm_]; assert len(r1) == 1 and len(r2) == 1
    c1, i1, k1 = z(r1[0][4]), z(r1[0][5]), z(r1[0][6]); c2, i2, k2, lpv2, atc2, pu2 = (z(r2[0][j]) for j in (4, 5, 6, 7, 8, 9))
    o2, n2, q2 = OB[(T, nm_)]; o1, n1, q1 = OB[('2026-11-27', nm_)]; assert o1 == 0
    days = ['2026-11-27', T]; _, _, _, Nn, Kn = tot(days); gp = Nn.get(nm_, 0) - Kn.get(nm_, 0); ad = A(days, nm_); assert abs(ad - c1 - c2) < 1
    lp = lpsum(D0 + 'lp_new_products_1128_raw.json', hd)
    P(f"  {nm_}: 11/28 広告費 {c2:,}（日予算の {c2/8000:.0%}）・表示 {i2:,}・クリック {k2}（クリック率 {k2/i2:.2%}）・クリック1回 {c2/k2:.0f}円・カート（Meta）{atc2}・購入（Meta）{pu2}｜Shopify 注文 {o2}件・{q2}個・売上 {n2:,}｜商品ページの来訪 {lp[0]}・カート {lp[1]}・決済画面 {lp[2]}・購入まで行った来訪 {lp[3]}")
    P(f"    基準5（2日目のクリック率: 4.5% 超で延長／2.5% 未満かつカート 0 で停止）: {k2/i2:.2%} → {'延長' if k2/i2 > 0.045 else '停止' if (k2/i2 < 0.025 and atc2 == 0) else 'そのまま'}")
    gpo = gp / (o1 + o2) if o1 + o2 else 0; cpc = ad / (k1 + k2)
    P(f"    出してからの通算（11/27〜28）: 広告費 {ad:,.0f}・クリック {k1+k2}（クリック1回 {cpc:.0f}円）・注文 {o1+o2}件・{q1+q2}個・粗利 {gp:,.0f} → 倍率 {gp/ad:.2f}・利益 {gp-ad:+,.0f}｜案の線: 1.5 は {'届いた' if gp/ad >= 1.5 else '届いていない'}・過去の当たり6本の下の端 1.94 は {'届いた' if gp/ad >= 1.94 else '届いていない'}")
    if o1 + o2: P(f"    1注文の粗利 {gpo:,.0f}円 → 倍率 1.25 に要る注文は {ad*1.25/gpo:.1f}件・1.5 は {ad*1.5/gpo:.1f}件。実際 {o1+o2}件（本当は 1.25 の買われ方だとして {o1+o2}件以下になる確率 {ple(o1+o2, ad*1.25/gpo):.0%}・1.5 なら {ple(o1+o2, ad*1.5/gpo):.0%}）")
    P(f"    基準 3-A（出して10日以内: 前日 1.86 以上・通算 1.86 以上・消化 95% 以上で +4,000円まで）: 前日 {((n2 - (Kn.get(nm_,0) if o1 == 0 else 0)) / c2) if c2 else 0:.2f}・通算 {gp/ad:.2f}・消化 {c2/8000:.0%} → {'上げる' if (gp/ad >= 1.86 and (n2 - Kn.get(nm_,0))/c2 >= 1.86 and c2/8000 >= 0.95) else '上げない'}")
nf = 'クリアビューレインガードフィルム'; df = [d for d in ALLD if d >= '2026-11-23']; _, _, _, Nf, Kf = tot(df); _, _, _, N1, K1 = tot([T]); af = A(df, nf); a1 = A([T], nf); bf = SN['2026-11-29'][('クリアビューレインガードフィルムv2', 'クリアビューレインガードフィルムv2')]
P(f"  レインガードフィルム v2（11/23〜・{len(df)}日目）: 前日 {(N1[nf]-K1[nf])/a1:.2f}・通算 {(Nf[nf]-Kf[nf])/af:.2f}・消化 {a1/bf:.0%}（{a1:,.0f} ÷ {bf:,}）→ 基準 3-A: {'上げる（+4,000円まで）' if ((N1[nf]-K1[nf])/a1 >= 1.86 and (Nf[nf]-Kf[nf])/af >= 1.86 and a1/bf >= 0.95) else '上げない'}")
# ---- ⑥ アカウントのクリック1回の値段 ----
AC = [l.strip().split(',') for l in open(D0 + 'meta_acct_daily_1004_1128.txt') if l[0] != '#']; AC = [(r_[0], int(r_[1]), int(r_[2]), int(r_[4])) for r_ in AC][-14:]; assert AC[-1][0] == T
P('■ ⑥ アカウント（日別・14日）CPM｜クリック1回: ' + '・'.join(f'{d[5:]} {c/i_*1000:,.0f}｜{c/k_:.0f}円' for d, c, i_, k_ in AC))
# ---- ⑦ 入口別 ----
src = {r_[0]: [int(x) for x in r_[1:]] for r_ in json.load(open(D0 + 'sess_source_1128_raw.json'))['rows']}
prev = collections.defaultdict(lambda: [0, 0, 0, 0]); nday = 0
for d in ('1122', '1123', '1124', '1125', '1126', '1127'):
    f = glob.glob(f'scripts/daily/o{d}/sess_source_{d}_raw.json')
    if not f: continue
    nday += 1
    for r_ in json.load(open(f[0]))['rows']:
        for i in range(4): prev[r_[0]][i] += int(r_[1 + i])
P(f'■ ⑦ 入口別（11/28 ↔ 11/22〜27 の {nday}日の平均）')
for k_ in ('social', 'direct'):
    t_ = src[k_]; pv_ = prev[k_]
    P(f"  {k_}: 来訪 {t_[0]:,}（平均 {pv_[0]/nday:,.0f}）・カート率 {t_[1]/t_[0]:.2%}（{pv_[1]/pv_[0]:.2%}）・買う率 {t_[3]/t_[0]:.2%}（{pv_[3]/pv_[0]:.2%}）")
ts = sum(v[0] for v in src.values()); lk = sum(z(r_[6]) for r_ in M)
P(f"  direct の割合: 11/28 {src['direct'][0]/ts:.0%}｜{nday}日の平均 {prev['direct'][0]/sum(v[0] for v in prev.values()):.0%}｜Meta のリンククリック（11/28）{lk:,} → social の来訪 ÷ クリック {src['social'][0]/lk:.2f}・全部の来訪 ÷ クリック {ts/lk:.2f}")
open(D0 + 'deep_1129.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
