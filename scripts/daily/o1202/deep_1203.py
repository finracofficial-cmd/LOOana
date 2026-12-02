# -*- coding: utf-8 -*-
"""12/03 定例の深掘り（12/02 水 の実績・広告費は 12/03 00時台の暫定）。
① 12/02 の利益を、前7日（11/25〜12/01）の平均との差（倍率の分・量の分）に分ける。差の大きい商品も並べる
② 消化（広告費 ÷ その日の最終日予算の合計）を日ごとに並べる
③ 同じキャンペーンの中での CPM・クリック率・クリック1回の値段: 11/18〜24（上がる前）→ 11/25〜27 → 11/28 → 11/29 → 11/30 → 12/01 → 12/02（毎朝1行載せると決めた数字）と、12/02 の時間帯別
④ 伸縮ガラスクリーナー（12/01 1.05・12/02 0.98＝2日続けて 1.25 未満）・快適マジックインソール v3（0.52）・スマートノーズEMS美顔器 v2（0.97）の商品ページの段ごとの数: 12/02 ↔ 11/25〜12/01
⑤ 予算の基準の当てはめに要る数字: 3-A（クリアビューレインガードフィルム v2・2WAY防眩サンバイザー・ナノガラス爪やすり・裏起毛タッチ防寒グローブ V2・ビジュアル耳かき v2）・3-B（7日を小数4桁で）・基準5（ビジュアル耳かき v2 の2日目・裏起毛タッチ防寒グローブ V2 の丸2日）
⑥ アカウントのクリック1回の値段（日別）
⑦ 入口別（social／direct）の来訪と買う率: 12/02 ↔ 11/26〜12/01
入力: w1202.py（CSV）・budget-snapshots.csv・ad_level_1026_1202.txt・../o1201/meta_ad_1130_raw.json・meta_ad_1201_raw.json・meta_ad_1202_raw.json・hourly_1202_raw.txt・lp_1202_raw.json・lp_1125_1201_raw.json・
      product_glass_insole_nose_0035_raw.json・meta_acct_daily_1004_1202.txt・sess_source_1202_raw.json・../o11xx/sess_source_*_raw.json"""
import io, contextlib, json, os, csv, math, collections, datetime, glob
D0 = os.path.dirname(os.path.abspath(__file__)) + '/'; os.chdir(D0 + '../../..')
g = {}
with contextlib.redirect_stdout(io.StringIO()): exec(open('scripts/daily/w1202.py').read(), g)
A, ALLD, agg, WIN, ACCT = g['A'], g['ALLD'], g['agg'], g['WIN'], g['ACCT']
out = []
def P(s=''): print(s); out.append(s)
T = '2026-12-02'; PV = ('2026-11-25', '2026-12-01')
def tot(days):
    k = 'x' + days[0] + days[-1]; WIN[k] = days; N, DC, Q, K = agg(days, k); return sum(N.values()), sum(K.values()), ACCT(days), N, K
ple = lambda k, l: sum(math.exp(-l + i * math.log(l) - math.lgamma(i + 1)) for i in range(k + 1))
bino = lambda k_, n_, p_: sum(math.comb(n_, i) * p_ ** i * (1 - p_) ** (n_ - i) for i in range(k_ + 1))
z = lambda x: 0 if x in ('null', '') else int(x)
def mrows(f): return [l.strip().split(',') for l in json.load(open(D0 + f))['data']['data'].split('\n')[1:] if l.strip()]
# ---- ① ----
s, k, a, N, K = tot([T]); p = s - k - a; D7p = ALLD[-8:-1]; assert (D7p[0], D7p[-1]) == PV; s7, k7, a7, N7, K7 = tot(D7p); m7 = (s7 - k7) / a7; m = (s - k) / a
P(f"■ ① 12/02 の利益 {p:,.0f}（倍率 {m:.2f}・広告費 {a:,.0f}・暫定）↔ 前の7日（11/25〜12/01）の平均 {(s7-k7-a7)/7:,.0f}/日（倍率 {m7:.2f}・広告費 {a7/7:,.0f}/日）")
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
b28 = sum(SN['2026-12-03'].values()); P(f"  12/02: {a:,.0f} ÷ {b28:,} ＝ {a/b28:.1%}（広告費は 12/03 00時台の暫定。01:41 にスマートノーズEMS美顔器 v2 を +2,000・07:56 に伸縮ガラスクリーナーを −8,000・19:22 にワイパーリフレッシュツール（8,000）を出した＝日予算の合計は 12/03 の記録。ワイパーリフレッシュツールを除くと {(a-A([T],'ワイパーリフレッシュツール'))/(b28-8000):.1%}）")
# ---- ③ 同じキャンペーンの中（6つの時期） ----
R = collections.defaultdict(lambda: collections.defaultdict(lambda: [0, 0, 0]))
for l in open(D0 + 'ad_level_1026_1202.txt'):
    if l[0] == '#': continue
    d, c, a_, ad, cost, imp, clk = l.strip().split(','); x = R[c][d]; x[0] += int(cost); x[1] += int(imp); x[2] += int(clk)
PER = (('11/18〜24', '2026-11-18', '2026-11-24'), ('11/25〜27', '2026-11-25', '2026-11-27'), ('11/28', '2026-11-28', '2026-11-28'), ('11/29', '2026-11-29', '2026-11-29'), ('11/30', '2026-11-30', '2026-11-30'), ('12/01', '2026-12-01', '2026-12-01'), ('12/02', T, T))
NP = len(PER)
def per(c, lo, hi): v = [x for d, x in R[c].items() if lo <= d <= hi]; return [sum(x[i] for x in v) for i in range(3)]
P('■ ③ 同じキャンペーンの中: CPM｜クリック率｜クリック1回の値段（' + ' → '.join(p_[0] for p_ in PER) + '）')
agg4 = [[0, 0, 0] for _ in PER]
for c in sorted(R, key=lambda c: -R[c].get(T, [0])[0]):
    v = [per(c, lo, hi) for _, lo, hi in PER]
    if v[-1][0] < 1000: continue
    if v[0][1] < 5000 or v[1][1] < 2000 or v[2][1] < 500 or min(x[1] for x in v[3:]) < 300: P(f"  {c}: （前の配信が少ない）→ 12/02 CPM {v[-1][0]/v[-1][1]*1000:,.0f}・クリック率 {v[-1][2]/v[-1][1]:.2%}・クリック1回 {v[-1][0]/max(1,v[-1][2]):.0f}円"); continue
    w = v[-1][1]
    for i in range(NP): agg4[i][0] += v[i][0] / v[i][1] * w; agg4[i][2] += v[i][2] / v[i][1] * w; agg4[i][1] += w   # どの時期も「12/02 の表示の割合」で重みをつける（顔ぶれの違いを除く）
    P(f"  {c}: CPM " + ' → '.join(f"{x[0]/x[1]*1000:,.0f}" for x in v) + '｜クリック率 ' + ' → '.join(f"{x[2]/x[1]:.2%}" for x in v) + '｜クリック1回 ' + ' → '.join(f"{x[0]/max(1,x[2]):.0f}" for x in v) + f"円（12/02 は 11/18〜24 の {(v[-1][0]/v[-1][2])/(v[0][0]/v[0][2])-1:+.0%}）")
P('  上の合計（12/02 の表示の割合でそろえた）: CPM ' + ' → '.join(f"{x[0]/x[1]*1000:,.0f}" for x in agg4) + '｜クリック率 ' + ' → '.join(f"{x[2]/x[1]:.2%}" for x in agg4) + '｜クリック1回 ' + ' → '.join(f"{x[0]/x[2]:.0f}" for x in agg4) + f"円（12/02 は 11/18〜24 の CPM {agg4[-1][0]/agg4[0][0]-1:+.0%}・クリック1回 {(agg4[-1][0]/agg4[-1][2])/(agg4[0][0]/agg4[0][2])-1:+.0%}）")
MH = {}
for l in open(D0 + 'hourly_1202_raw.txt'):
    if l.startswith('MH,'): _, h, c_, i_, lpv, atc, pu, lk_ = l.strip().split(','); MH[int(h)] = (int(c_), int(i_), int(lk_))
for lab, hs in (('0〜10時台', range(0, 11)), ('11〜16時台', range(11, 17)), ('17〜23時台', range(17, 24))):
    c_, i_, k_ = (sum(MH[h][j] for h in hs) for j in range(3)); P(f"    12/02 の {lab}: 広告費 {c_:,}・CPM {c_/i_*1000:,.0f}・クリック率 {k_/i_:.2%}・クリック1回 {c_/k_:.0f}円")
# ---- ④ 商品ページの段ごと（伸縮ガラスクリーナー・快適マジックインソール v3・スマートノーズEMS美顔器 v2）: 12/02 ↔ 11/25〜12/01 ----
L1 = {r_[0]: [int(x) for x in r_[1:]] for r_ in json.load(open(D0 + 'lp_1202_raw.json'))['rows']}; L7 = {r_[0]: [int(x) for x in r_[1:]] for r_ in json.load(open(D0 + 'lp_1125_1201_raw.json'))['rows']}
P('■ ④ 商品ページに着いた来訪の段ごと（Shopify・その商品ページから入った来訪）: 12/02 ↔ 11/25〜12/01 の7日')
for nm_, camp, hd in (('伸縮ガラスクリーナー', '伸縮ガラスクリーナー', 'nano-fine-fiber-defogging-and-windproof-window-cleaning-brush'), ('快適マジックインソール v3', '快適マジックインソール v3', 'soft-super-sports-shock-absorption'), ('スマートノーズEMS美顔器 v2', 'スマートノーズEMS美顔器v2', 'high-end-nose-massager-white')):
    k1 = [k for k in L1 if hd in k]; k7 = [k for k in L7 if hd in k]; assert len(k1) == 1 and len(k7) == 1
    s1, c1, ck1, d1 = L1[k1[0]]; s7, c7, ck7, d7 = L7[k7[0]]; e = s1 * d7 / s7
    t_ = R[camp][T]; pv = per(camp, '2026-11-25', '2026-12-01')
    P(f"  {nm_}: 来訪 {s1}・カート {c1}（{c1/s1:.1%}｜7日 {c7/s7:.1%}）・決済画面 {ck1}（{ck1/s1:.1%}｜{ck7/s7:.1%}）・購入 {d1}（{d1/s1:.2%}｜{d7/s7:.2%}）・購入÷決済画面 {d1/ck1 if ck1 else 0:.0%}（{d7/ck7:.0%}）")
    P(f"    来訪 {s1} × 7日の買う率 ＝ 見込み {e:.1f}件 → {d1}件（{d1}件以下 {ple(d1, e):.1%}）｜カート {c1}（7日のカート率なら 見込み {s1*c7/s7:.1f}・{c1}以下 {ple(c1, s1*c7/s7):.1%}）｜決済画面 {ck1}人のうち購入 {d1}（7日の完了率 {d7/ck7:.0%} なら {d1}以下 {bino(d1, ck1, d7/ck7):.1%}）")
    P(f"    Meta 12/02 クリック {t_[2]}（クリック率 {t_[2]/t_[1]:.2%}・クリック1回 {t_[0]/t_[2]:.0f}円｜7日 {pv[2]/pv[1]:.2%}・{pv[0]/pv[2]:.0f}円）・来訪÷クリック {s1/t_[2]:.2f}（7日 {s7/pv[2]:.2f}）")
for p_ in json.load(open(D0 + 'product_glass_insole_nose_0035_raw.json'))['data']['nodes']:
    vs = p_['variants']['nodes']; na = [v['title'] for v in vs if not v['availableForSale']]
    P(f"  商品の状態（12/03 00:3x の直読）: {p_['handle'][:30]}… {p_['status']}・在庫 {p_['totalInventory']:,}・値段 {sorted({v['price'] for v in vs})}・売れない組み合わせ {na if na else 'なし'}（最初の20個まで）")
# ---- ⑤ 予算の基準に要る数字 ----
def mult(n, days):
    _, _, _, Nn, Kn = tot(days); a_ = A(days, n); return ((Nn.get(n, 0) - Kn.get(n, 0)) / a_ if a_ else None), Nn.get(n, 0) - Kn.get(n, 0) - a_, a_
def bud(c, a_, lab='2026-12-03'): return SN[lab][(c, a_)]
P('■ ⑤ 予算の基準に要る数字（倍率は小数4桁まで・12/02 の広告費は暫定）')
P('  4-2: スマートノーズEMS美顔器 v2 は 12/02 01:41 に上げた＝最初の終日は 12/03 → 判定は 12/04 朝（今日は判定しない）。ほかに上げたばかりの商品はなし')
for nm_, start, camp in (('クリアビューレインガードフィルム', '2026-11-23', 'クリアビューレインガードフィルムv2'), ('2WAY防眩サンバイザー', '2026-11-27', '2WAY防眩サンバイザー'), ('ナノガラス爪やすり', '2026-11-29', 'ナノガラス爪やすり'), ('裏起毛タッチ防寒グローブ', '2026-11-30', '裏起毛タッチ防寒グローブV2'), ('ビジュアル耳かき', '2026-12-01', 'ビジュアル耳かきv2')):
    m1, p1, a1 = mult(nm_, [T]); mc, pc, ac = mult(nm_, [d for d in ALLD if d >= start]); b = bud(camp, camp); dn = len([d for d in ALLD if d >= start])
    ok = m1 >= 1.86 and mc >= 1.86 and a1 / b >= 0.95
    P(f"  3-A {nm_}（{start}〜・{dn}日目）: 前日 {m1:.4f}・通算 {mc:.4f}（広告費 {ac:,.0f}・利益 {pc:+,.0f}）・消化 {a1/b:.1%}（{a1:,.0f} ÷ {b:,}）→ {'上げる（+4,000円まで）' if ok else '上げない'}")
for nm_, camp, adset in (('伸縮ガラスクリーナー', '伸縮ガラスクリーナー', None), ('快適マジックインソール', '快適マジックインソール', '快適マジックインソール v3'), ('4-in-1マルチクリーナー', '4-in-1マルチクリーナー', '4-in-1マルチクリーナー'), ('ナノガラス脱毛パッド', 'ナノガラス脱毛パッド', 'ナノガラス脱毛パッド２'), ('W固定スマホ車載ホルダー', 'W固定スマホ車載ホルダー', None), ('360°マルチクリップ車載スマホホルダー', '360°マルチクリップ車載スマホホルダー', '360°マルチクリップ車載スマホホルダー'), ('スマートノーズEMS美顔器', 'スマートノーズEMS美顔器', 'スマートノーズEMS美顔器v2'), ('ワイド水切りワイパー', 'ワイド水切りワイパー', 'ワイド水切りワイパー'), ('クリアビューレインガードフィルム', 'クリアビューレインガードフィルムv2', 'クリアビューレインガードフィルムv2'), ('2WAY防眩サンバイザー', '2WAY防眩サンバイザー', '2WAY防眩サンバイザー')):
    m7, p7, a7 = mult(nm_, ALLD[-7:]); m1, _, a1 = mult(nm_, [T]); m0, _, _ = mult(nm_, [ALLD[-2]])
    b = sum(v for (c, a_), v in SN['2026-12-03'].items() if c == camp) if adset is None else bud(camp, adset)
    P(f"  {nm_}: 7日 {m7:.4f}（利益 {p7:+,.0f}）・12/01 {m0:.4f}・12/02 {m1:.4f}・12/02 の消化 {a1/b:.1%}（{a1:,.0f} ÷ {b:,}）")
NM = {r_[1]: r_ for r_ in mrows('meta_ad_1202_raw.json')}
for camp in ('ナノガラス爪やすり', '裏起毛タッチ防寒グローブV2', 'ビジュアル耳かきv2', 'ワイパーリフレッシュツール'):
    r_ = NM[camp]; P(f"  基準5 {camp} 12/02: 広告費 {z(r_[4]):,}・表示 {z(r_[5]):,}・クリック {z(r_[6])}（クリック率 {z(r_[6])/z(r_[5]):.2%}・クリック1回 {z(r_[4])/z(r_[6]):.0f}円）・LPV {z(r_[7])}・カート（Meta）{z(r_[8])}・購入（Meta）{z(r_[9])}")
NM0 = {r_[1]: r_ for r_ in mrows('meta_ad_1201_raw.json')}; NMm = {r_[1]: r_ for r_ in mrows('../o1201/meta_ad_1130_raw.json')}
gl = [x['裏起毛タッチ防寒グローブV2'] for x in (NMm, NM0, NM) if '裏起毛タッチ防寒グローブV2' in x]; sm = lambda j: sum(z(r_[j]) for r_ in gl)
P(f"  裏起毛タッチ防寒グローブ V2 の丸2日（11/30 17:53〜12/02・{len(gl)}日分）: 広告費 {sm(4):,}・クリック {sm(6)}（クリック率 {sm(6)/sm(5):.2%}・クリック1回 {sm(4)/sm(6):.0f}円）・カート（Meta）{sm(8)}・購入（Meta）{sm(9)}")
ea = [x['ビジュアル耳かきv2'] for x in (NM0, NM)]; se = lambda j: sum(z(r_[j]) for r_ in ea)
P(f"  ビジュアル耳かき v2 の2日（12/01 17:04〜12/02）: 広告費 {se(4):,}・クリック {se(6)}（クリック率 {se(6)/se(5):.2%}・クリック1回 {se(4)/se(6):.0f}円）・カート（Meta）{se(8)}・購入（Meta）{se(9)}")
for hd in ('crystal-combination-glass-nail-file', 'winter-windproof', 'car-day-and-night-sun-goggles', 'fu-visual-earpick', 'car-wiper-hole-protective-cover'):
    v = [x for k, x in L1.items() if hd in k]; s_ = [sum(x[i] for x in v) for i in range(4)]
    P(f"  商品ページ 12/02（{hd[:24]}…）: 来訪 {s_[0]}・カート {s_[1]}・決済画面 {s_[2]}・購入 {s_[3]}")
# ---- ⑥ アカウントのクリック1回の値段 ----
AC = [l.strip().split(',') for l in open(D0 + 'meta_acct_daily_1004_1202.txt') if l[0] != '#']; AC = [(r_[0], int(r_[1]), int(r_[2]), int(r_[4])) for r_ in AC][-14:]; assert AC[-1][0] == T
P('■ ⑥ アカウント（日別・14日）CPM｜クリック1回: ' + '・'.join(f'{d[5:]} {c/i_*1000:,.0f}｜{c/k_:.0f}円' for d, c, i_, k_ in AC))
# ---- ⑦ 入口別 ----
src = {r_[0]: [int(x) for x in r_[1:]] for r_ in json.load(open(D0 + 'sess_source_1202_raw.json'))['rows']}
prev = collections.defaultdict(lambda: [0, 0, 0, 0]); nday = 0
for d in ('1126', '1127', '1128', '1129', '1130', '1201'):
    f = glob.glob(f'scripts/daily/o{d}/sess_source_{d}_raw.json')
    if not f: continue
    nday += 1
    for r_ in json.load(open(f[0]))['rows']:
        for i in range(4): prev[r_[0]][i] += int(r_[1 + i])
P(f'■ ⑦ 入口別（12/02 ↔ 11/26〜12/01 の {nday}日の平均）')
for k_ in ('social', 'direct'):
    t_ = src[k_]; pv_ = prev[k_]
    P(f"  {k_}: 来訪 {t_[0]:,}（平均 {pv_[0]/nday:,.0f}）・カート率 {t_[1]/t_[0]:.2%}（{pv_[1]/pv_[0]:.2%}）・買う率 {t_[3]/t_[0]:.2%}（{pv_[3]/pv_[0]:.2%}）")
M = mrows('meta_ad_1202_raw.json'); ts = sum(v[0] for v in src.values()); lk = sum(z(r_[6]) for r_ in M)
P(f"  direct の割合: 12/02 {src['direct'][0]/ts:.0%}｜{nday}日の平均 {prev['direct'][0]/sum(v[0] for v in prev.values()):.0%}｜Meta のリンククリック（12/02）{lk:,} → social の来訪 ÷ クリック {src['social'][0]/lk:.2f}・全部の来訪 ÷ クリック {ts/lk:.2f}")
open(D0 + 'deep_1203.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
