# -*- coding: utf-8 -*-
"""12/06 定例の深掘り（12/05 土 の実績・広告費は 12/06 00時台の暫定）。ユーザー「昨日の分析と打ち手」
① 12/05 の利益を、前7日（11/28〜12/04）の平均との差（倍率の分・量の分）に分ける。差の大きい商品も並べる
①-2 なぜ: 倍率 ＝ 1注文の粗利 × 注文÷クリック ÷ クリック1回の値段（＝CPM ÷ クリック率）。12/05 を 前7日・1週前の同じ曜日（11/28）・2週前（11/21）・前30日と比べる
② 消化（広告費 ÷ その日の最終日予算の合計）を日ごとに並べる
③ 同じキャンペーンの中での CPM・クリック率・クリック1回の値段: 11/18〜24 → 11/25〜27 → 11/28〜30 → 12/01〜03 → 12/04 → 12/05（毎朝1行載せると決めた数字）・同じ曜日（11/21・11/28）・12/05 の時間帯別
③-2 12/05 に予算を動かした商品（02:19・02:41 に上げた2本・02:42 に下げた1本）↔ 動かしていない8本: 広告費・表示・クリック・注文・倍率（12/05 ↔ 前7日の1日平均）
④ 広告を出している全商品の商品ページの段ごとの数: 12/05 ↔ 11/28〜12/04
⑤ 予算の基準の当てはめに要る数字: 基準2・3-A（通算の消化）・3-B（7日の倍率と7日の消化）・基準5（4-2 の判定は今日は無い）
⑥ アカウントのクリック1回の値段（日別）
⑦ 入口別（social／direct）の来訪と買う率: 12/05 ↔ 11/28〜12/04
⑧ その日だけの掘り下げ: ナノガラス爪やすりの7日判定（1注文9個を分けて見る）・12/02 に足した広告C の4日の締め・W固定スマホ車載ホルダー（基準2）の広告セット別・クリアビューレインガードフィルム v2 のクリック1回の値段
入力: w1205.py（CSV）・budget-snapshots.csv・ad_level_1026_1205.txt・meta_ad_1204_raw.json・meta_ad_1205_raw.json・../o1203/meta_ad_1202_raw.json・../o1204/meta_ad_1203_raw.json・hourly_1205_raw.txt・lp_1205_raw.json・lp_1128_1204_raw.json・product_status_0045_raw.json・
      meta_acct_daily_1004_1205.txt・sess_daily_1004_1205.json・sess_source_1205_raw.json・../o11xx/sess_source_*_raw.json・../o11xx〜o1205/orders_by_product_*.txt・data/daily/daily_order_bands.csv・bands_vip_1205_raw.json"""
import io, contextlib, json, os, csv, math, collections, datetime, glob
D0 = os.path.dirname(os.path.abspath(__file__)) + '/'; os.chdir(D0 + '../../..')
g = {}
with contextlib.redirect_stdout(io.StringIO()): exec(open('scripts/daily/w1205.py').read(), g)
A, ALLD, agg, WIN, ACCT = g['A'], g['ALLD'], g['agg'], g['WIN'], g['ACCT']
out = []
def P(s=''): print(s); out.append(s)
T = '2026-12-05'; PV = ('2026-11-28', '2026-12-04')
def tot(days):
    k = 'x' + days[0] + days[-1]; WIN[k] = days; N, DC, Q, K = agg(days, k); return sum(N.values()), sum(K.values()), ACCT(days), N, K
ple = lambda k, l: sum(math.exp(-l + i * math.log(l) - math.lgamma(i + 1)) for i in range(k + 1)) if l > 0 else 1.0
bino = lambda k_, n_, p_: sum(math.comb(n_, i) * p_ ** i * (1 - p_) ** (n_ - i) for i in range(k_ + 1))
z = lambda x: 0 if x in ('null', '') else int(x)
def mrows(f): return [l.strip().split(',') for l in json.load(open(D0 + f))['data']['data'].split('\n')[1:] if l.strip()]
# ---- ① ----
s, k, a, N, K = tot([T]); p = s - k - a; D7p = ALLD[-8:-1]; assert (D7p[0], D7p[-1]) == PV; s7, k7, a7, N7, K7 = tot(D7p); m7 = (s7 - k7) / a7; m = (s - k) / a
P(f"■ ① 12/05 の利益 {p:,.0f}（倍率 {m:.2f}・広告費 {a:,.0f}・暫定）↔ 前の7日（11/28〜12/04）の平均 {(s7-k7-a7)/7:,.0f}/日（倍率 {m7:.2f}・広告費 {a7/7:,.0f}/日）")
P(f"  差 {p-(s7-k7-a7)/7:+,.0f} ＝ 倍率の分 {(m-m7)*a:+,.0f} ＋ 量の分 {(m7-1)*(a-a7/7):+,.0f}")
mv = []
for n in set(N) | set(N7) | {x for x in g['MAP'] if A([T], x) or A(D7p, x)}:
    gp = N.get(n, 0) - K.get(n, 0); ad = A([T], n); gp7 = N7.get(n, 0) - K7.get(n, 0); ad7 = A(D7p, n); mv.append((gp - ad - (gp7 - ad7) / 7, n, gp, ad, gp7, ad7))
P('  前7日の平均との差が大きい商品（±8,000円以上）:')
for dlt, n, gp, ad, gp7, ad7 in sorted(mv):
    if abs(dlt) >= 8000: P(f"    {n}: 利益 {gp-ad:+,.0f}（倍率 {gp/ad if ad else 0:.2f}・広告費 {ad:,.0f}）↔ 前7日の平均 {(gp7-ad7)/7:+,.0f}/日（{gp7/ad7 if ad7 else 0:.2f}・{ad7/7:,.0f}）＝ {dlt:+,.0f}")
# ---- ①-2 なぜ ----
MA = {}
for l in open(D0 + 'meta_acct_daily_1004_1205.txt'):
    if l[0] != '#': q = l.strip().split(','); MA[q[0]] = [int(x) for x in q[1:]]   # cost, imp, reach, clicks, lpv, atc, purchase
OR = {r_['date']: int(r_['orders']) for r_ in csv.DictReader(open('data/daily/daily_order_bands.csv'))}
SE = {r_[0]: [int(x) for x in r_[1:]] for r_ in json.load(open(D0 + 'sess_daily_1004_1205.json'))['rows']}
def parts(days):
    s_, k_, a_, _, _ = tot(days); o = sum(OR[d] for d in days); c = sum(MA[d][3] for d in days); i_ = sum(MA[d][1] for d in days); v = sum(SE[d][0] for d in days)
    return dict(m=(s_ - k_) / a_, gpo=(s_ - k_) / o, opc=o / c, cpc=a_ / c, cpm=a_ / i_ * 1000, ctr=c / i_, o=o, c=c, a=a_, gp=s_ - k_, vpc=v / c, cvr=o / v, v=v, n=len(days))
t_ = parts([T])
P('■ ①-2 なぜ: 倍率 ＝ 1注文の粗利 × 注文÷クリック ÷ クリック1回の値段（クリック1回の値段 ＝ CPM ÷ クリック率）。アカウント全体・Meta のリンククリック')
P(f"  12/05: 倍率 {t_['m']:.2f} ＝ 1注文の粗利 {t_['gpo']:,.0f}円 × 注文÷クリック {t_['opc']:.2%}（{t_['o']}件÷{t_['c']:,}）÷ クリック1回 {t_['cpc']:.0f}円（CPM {t_['cpm']:,.0f}・クリック率 {t_['ctr']:.2%}）｜来訪÷クリック {t_['vpc']:.2f}・注文÷来訪 {t_['cvr']:.2%}")
for lab, days in (('前7日（11/28〜12/04）', D7p), ('1週前の同じ曜日（11/28 土）', ['2026-11-28']), ('2週前の同じ曜日（11/21 土）', ['2026-11-21']), ('前30日（11/05〜12/04）', ALLD[-31:-1])):
    b_ = parts(days)
    P(f"  ↔ {lab}: 倍率 {b_['m']:.2f}・1注文の粗利 {b_['gpo']:,.0f}・注文÷クリック {b_['opc']:.2%}・クリック1回 {b_['cpc']:.0f}円（CPM {b_['cpm']:,.0f}・クリック率 {b_['ctr']:.2%}）・来訪÷クリック {b_['vpc']:.2f}・注文÷来訪 {b_['cvr']:.2%}")
    P(f"      12/05 ÷ これ: 倍率 ×{t_['m']/b_['m']:.2f} ＝ 1注文の粗利 ×{t_['gpo']/b_['gpo']:.2f} × 注文÷クリック ×{t_['opc']/b_['opc']:.2f} ÷ クリック1回 ×{t_['cpc']/b_['cpc']:.2f}（CPM ×{t_['cpm']/b_['cpm']:.2f}・クリック率 ×{t_['ctr']/b_['ctr']:.2f}）")
    if lab.startswith('前7日'):
        e = t_['c'] * b_['opc']; P(f"      12/05 のクリック {t_['c']:,} × 前7日の 注文÷クリック ＝ 見込み {e:.1f}件 → 実際 {t_['o']}件（{t_['o']}件以下 {ple(t_['o'], e):.0%}）")
        c2 = t_['a'] / b_['cpc']; P(f"      同じ広告費 {t_['a']:,.0f} を前7日のクリック1回の値段（{b_['cpc']:.0f}円）で買えていたら クリック {c2:,.0f}（実際 {t_['c']:,}）→ 同じ買われ方（12/05 の 注文÷クリック・1注文の粗利）で 粗利 {c2*t_['opc']*t_['gpo']:,.0f}・利益 {c2*t_['opc']*t_['gpo']-t_['a']:,.0f}・倍率 {c2*t_['opc']*t_['gpo']/t_['a']:.2f}（実際 利益 {t_['gp']-t_['a']:,.0f}・{t_['m']:.2f}）")
        e2 = t_['a'] * b_['o'] / b_['a']; P(f"      広告費から見込む注文（前7日の 注文÷広告費）: {e2:.1f}件 → {t_['o']}件（{t_['o']}件以下 {ple(t_['o'], e2):.1%}）")
P('  日ごと（直近7日）: ' + '・'.join(f"{d[5:]} 倍率 {parts([d])['m']:.2f}｜クリック1回 {parts([d])['cpc']:.0f}円｜注文÷クリック {parts([d])['opc']:.2%}" for d in ALLD[-7:]))
b30 = parts(ALLD[-31:-1]); P(f"  12/05 のクリック1回（{t_['cpc']:.0f}円）のまま、前30日の買われ方（1注文の粗利 {b30['gpo']:,.0f}円・注文÷クリック {b30['opc']:.2%}）だったら 倍率 {b30['gpo']*b30['opc']/t_['cpc']:.2f}（実際 {t_['m']:.2f}）")
cpcs = sorted((MA[d][0] / MA[d][3], d) for d in ALLD[-30:]); ctrs = sorted((MA[d][3] / MA[d][1], d) for d in ALLD[-30:]); cpms = sorted((MA[d][0] / MA[d][1] * 1000, d) for d in ALLD[-30:])
P(f"  30日（11/06〜12/05）の中での 12/05 の位置: クリック1回 {t_['cpc']:.0f}円は高いほうから {[d for _, d in cpcs[::-1]].index(T)+1}番目・クリック率 {t_['ctr']:.2%} は低いほうから {[d for _, d in ctrs].index(T)+1}番目・CPM {t_['cpm']:,.0f} は高いほうから {[d for _, d in cpms[::-1]].index(T)+1}番目")
# ---- ② 消化 ----
SN = collections.defaultdict(dict)
for r in csv.DictReader(open('data/budget-snapshots.csv')): SN[r['snapshot_date']][(r['campaign'], r['adset'])] = int(r['daily_budget'])
nxt = lambda d: (datetime.date.fromisoformat(d) + datetime.timedelta(1)).isoformat()
P('■ ② 消化（その日の広告費 ÷ 翌日 00時台の記録の日予算の合計。途中で出した・止めた商品がある日はずれる）')
line = []
for d in ALLD[-14:]:
    b = sum(SN[nxt(d)].values()) if nxt(d) in SN else 0; line.append(f"{d[5:]}（{g['wd'](d)}）{ACCT([d])/b:.0%}" if b else f"{d[5:]} —")
P('  ' + '・'.join(line))
b28 = sum(SN['2026-12-06'].values()); P(f"  12/05: {a:,.0f} ÷ {b28:,} ＝ {a/b28:.1%}（広告費は 12/06 00時台の暫定。02:19〜02:42 に スマートノーズEMS美顔器 v2・ナノガラス爪やすりを上げ、ワイド水切りワイパーを下げた・10:47 にドアサイド収納ボックスを停止＝日予算の合計は 12/06 の記録 {b28:,}）")
dbx = A([T], 'ドアサイド収納ボックス'); P(f"  ドアサイド収納ボックス（10:47 停止・{dbx:,.0f}円）を除くと {a-dbx:,.0f} ÷ {b28:,} ＝ {(a-dbx)/b28:.1%}")
# ---- ③ 同じキャンペーンの中 ----
R = collections.defaultdict(lambda: collections.defaultdict(lambda: [0, 0, 0]))
for l in open(D0 + 'ad_level_1026_1205.txt'):
    if l[0] == '#': continue
    d, c, a_, ad, cost, imp, clk = l.strip().split(','); x = R[c][d]; x[0] += int(cost); x[1] += int(imp); x[2] += int(clk)
PER = (('11/18〜24', '2026-11-18', '2026-11-24'), ('11/25〜27', '2026-11-25', '2026-11-27'), ('11/28〜30', '2026-11-28', '2026-11-30'), ('12/01〜03', '2026-12-01', '2026-12-03'), ('12/04', '2026-12-04', '2026-12-04'), ('12/05', T, T))
NP = len(PER)
def per(c, lo, hi): v = [x for d, x in R[c].items() if lo <= d <= hi]; return [sum(x[i] for x in v) for i in range(3)]
P('■ ③ 同じキャンペーンの中: CPM｜クリック率｜クリック1回の値段（' + ' → '.join(p_[0] for p_ in PER) + '）')
agg4 = [[0, 0, 0] for _ in PER]
for c in sorted(R, key=lambda c: -R[c].get(T, [0])[0]):
    v = [per(c, lo, hi) for _, lo, hi in PER]
    if v[-1][0] < 1000: continue
    if v[0][1] < 5000 or v[1][1] < 2000 or v[2][1] < 500 or min(x[1] for x in v[3:]) < 300: P(f"  {c}: （前の配信が少ない）→ 12/05 CPM {v[-1][0]/v[-1][1]*1000:,.0f}・クリック率 {v[-1][2]/v[-1][1]:.2%}・クリック1回 {v[-1][0]/max(1,v[-1][2]):.0f}円"); continue
    w = v[-1][1]
    for i in range(NP): agg4[i][0] += v[i][0] / v[i][1] * w; agg4[i][2] += v[i][2] / v[i][1] * w; agg4[i][1] += w   # どの時期も「12/05 の表示の割合」で重みをつける（顔ぶれの違いを除く）
    P(f"  {c}: CPM " + ' → '.join(f"{x[0]/x[1]*1000:,.0f}" for x in v) + '｜クリック率 ' + ' → '.join(f"{x[2]/x[1]:.2%}" for x in v) + '｜クリック1回 ' + ' → '.join(f"{x[0]/max(1,x[2]):.0f}" for x in v) + f"円（12/05 は 11/18〜24 の {(v[-1][0]/v[-1][2])/(v[0][0]/v[0][2])-1:+.0%}）")
P('  上の合計（12/05 の表示の割合でそろえた）: CPM ' + ' → '.join(f"{x[0]/x[1]*1000:,.0f}" for x in agg4) + '｜クリック率 ' + ' → '.join(f"{x[2]/x[1]:.2%}" for x in agg4) + '｜クリック1回 ' + ' → '.join(f"{x[0]/x[2]:.0f}" for x in agg4) + f"円（12/05 は 11/18〜24 の CPM {agg4[-1][0]/agg4[0][0]-1:+.0%}・クリック率 {(agg4[-1][2]/agg4[-1][1])/(agg4[0][2]/agg4[0][1])-1:+.0%}・クリック1回 {(agg4[-1][0]/agg4[-1][2])/(agg4[0][0]/agg4[0][2])-1:+.0%}）")
# 同じ曜日（土）どうし: 12/05 ↔ 11/28 ↔ 11/21。3日とも配信があったキャンペーンだけ・12/05 の表示の割合でそろえる
WK = ('2026-11-21', '2026-11-28', T); ag = [[0, 0, 0] for _ in WK]; used = []
for c in R:
    v = [R[c].get(d, [0, 0, 0]) for d in WK]
    if min(x[1] for x in v) < 300 or v[-1][0] < 1000: continue
    used.append(c); w = v[-1][1]
    for i in range(3): ag[i][0] += v[i][0] / v[i][1] * w; ag[i][2] += v[i][2] / v[i][1] * w; ag[i][1] += w
P(f"  同じ曜日（土）どうし・{len(used)}キャンペーン（{'・'.join(used)}）: " + ' → '.join(f"{d[5:]} CPM {x[0]/x[1]*1000:,.0f}・クリック率 {x[2]/x[1]:.2%}・クリック1回 {x[0]/x[2]:.0f}円" for d, x in zip(WK, ag)))
P(f"    12/05 ÷ 11/28: CPM ×{ag[2][0]/ag[1][0]:.2f}・クリック率 ×{ag[2][2]/ag[1][2]:.2f}・クリック1回 ×{(ag[2][0]/ag[2][2])/(ag[1][0]/ag[1][2]):.2f} ／ 12/05 ÷ 11/21: CPM ×{ag[2][0]/ag[0][0]:.2f}・クリック率 ×{ag[2][2]/ag[0][2]:.2f}・クリック1回 ×{(ag[2][0]/ag[2][2])/(ag[0][0]/ag[0][2]):.2f}")
# 1日ずつ「その日 ÷ 1週前の同じ曜日」（同じキャンペーン・その日の表示の割合でそろえる）を直近14日で並べる
def wow(d):
    d0 = (datetime.date.fromisoformat(d) - datetime.timedelta(7)).isoformat(); x = [[0, 0, 0], [0, 0, 0]]
    for c in R:
        v = [R[c].get(d0, [0, 0, 0]), R[c].get(d, [0, 0, 0])]
        if min(y[1] for y in v) < 300 or v[1][0] < 1000: continue
        w = v[1][1]
        for i in range(2): x[i][0] += v[i][0] / v[i][1] * w; x[i][2] += v[i][2] / v[i][1] * w; x[i][1] += w
    return x[1][0] / x[0][0], x[1][2] / x[0][2], (x[1][0] / x[1][2]) / (x[0][0] / x[0][2])
ww = [(d, wow(d)) for d in ALLD[-28:]]
P('  1日ずつ「その日 ÷ 1週前の同じ曜日」（CPM｜クリック率｜クリック1回）: ' + '・'.join(f"{d[5:]} ×{x[0]:.2f}｜×{x[1]:.2f}｜×{x[2]:.2f}" for d, x in ww[-10:]))
r_ctr = sorted(x[1] for d, x in ww[:-1]); r_cpm = sorted(x[0] for d, x in ww[:-1]); r_cpc = sorted(x[2] for d, x in ww[:-1]); tw = ww[-1][1]
P(f"    その前の27日（11/08〜12/04）の中で: 12/05 のクリック率 ×{tw[1]:.2f} より低い日 {sum(1 for x in r_ctr if x < tw[1])}/27・CPM ×{tw[0]:.2f} より高い日 {sum(1 for x in r_cpm if x > tw[0])}/27・クリック1回 ×{tw[2]:.2f} より高い日 {sum(1 for x in r_cpc if x > tw[2])}/27")
MH = {}
for l in open(D0 + 'hourly_1205_raw.txt'):
    if l.startswith('MH,'): _, h, c_, i_, lpv, atc, pu, lk_ = l.strip().split(','); MH[int(h)] = (int(c_), int(i_), int(lk_))
for lab, hs in (('0〜10時台', range(0, 11)), ('11〜16時台', range(11, 17)), ('17〜23時台', range(17, 24))):
    c_, i_, k_ = (sum(MH[h][j] for h in hs) for j in range(3)); P(f"    12/05 の {lab}: 広告費 {c_:,}・CPM {c_/i_*1000:,.0f}・クリック率 {k_/i_:.2%}・クリック1回 {c_/k_:.0f}円")
# ---- ③-2 予算を動かした商品 ↔ 動かしていない商品 ----
OB = collections.defaultdict(dict)   # 商品名 → 日 → 注文数
for f in sorted(glob.glob('scripts/daily/o1*/orders_by_product_*.txt')):
    for l in open(f):
        if l[0] == '#': continue
        q = l.strip().split(',')
        if len(q) >= 3 and q[0][:5] == '2026-' and q[2].isdigit(): OB[q[1]][q[0]] = int(q[2])   # 後の日のファイルで上書き（同じ日は同じ値）。o1114 のような別の形のファイルは読み飛ばす
for d_ in ALLD[-8:]: assert any(d_ in v for v in OB.values()), ('注文数のファイルがない日', d_)
GRP = (('12/05 02:19・02:41 に上げた2本（スマートノーズEMS美顔器 v2 14,000→16,000・ナノガラス爪やすり 8,000→11,000）', (('スマートノーズEMS美顔器', 'スマートノーズEMS美顔器v2'), ('ナノガラス爪やすり', 'ナノガラス爪やすり'))),
       ('12/05 02:42 に下げた1本（ワイド水切りワイパー 16,000→13,000）', (('ワイド水切りワイパー', 'ワイド水切りワイパー'),)),
       ('12/05 に予算を変えていない8本', (('伸縮ガラスクリーナー', '伸縮ガラスクリーナー'), ('ナノガラス脱毛パッド', 'ナノガラス脱毛パッド'), ('2WAY防眩サンバイザー', '2WAY防眩サンバイザー'), ('W固定スマホ車載ホルダー', 'W固定スマホ車載ホルダー'), ('クリアビューレインガードフィルム', 'クリアビューレインガードフィルムv2'), ('快適マジックインソール', '快適マジックインソール v3'), ('4-in-1マルチクリーナー', '4-in-1マルチクリーナー'), ('360°マルチクリップ車載スマホホルダー', '360°マルチクリップ車載スマホホルダー'))))
P('■ ③-2 12/05 に予算を動かした商品 ↔ 動かしていない商品（12/05 ↔ 前7日 11/28〜12/04 の1日平均。注文は Shopify・クリックは Meta）')
def gstat(items, days):
    _, _, _, Nn, Kn = tot(days); r_ = dict(a=0, i=0, c=0, o=0, gp=0)
    for n, camp in items:
        r_['a'] += A(days, n); r_['gp'] += Nn.get(n, 0) - Kn.get(n, 0); r_['o'] += sum(OB[n].get(d, 0) for d in days)
        for d in days: x = R[camp].get(d, [0, 0, 0]); r_['i'] += x[1]; r_['c'] += x[2]
    return r_
for lab, items in GRP:
    t1 = gstat(items, [T]); t7 = gstat(items, D7p); e_c = t1['c'] * t7['o'] / t7['c']; e_a = t1['a'] * t7['o'] / t7['a']
    P(f"  {lab}: 広告費 {t1['a']:,.0f}（前7日 {t7['a']/7:,.0f}/日＝{t1['a']/(t7['a']/7):.0%}）・表示 {t1['i']:,}（{t1['i']/(t7['i']/7):.0%}）・クリック {t1['c']}（{t1['c']/(t7['c']/7):.0%}）・CPM {t1['a']/t1['i']*1000:,.0f}（{t7['a']/t7['i']*1000:,.0f}）・クリック率 {t1['c']/t1['i']:.2%}（{t7['c']/t7['i']:.2%}）・クリック1回 {t1['a']/t1['c']:.0f}円（{t7['a']/t7['c']:.0f}円）")
    P(f"    注文 {t1['o']}（前7日 {t7['o']/7:.1f}/日）・注文÷クリック {t1['o']/t1['c']:.2%}（{t7['o']/t7['c']:.2%}）・倍率 {t1['gp']/t1['a']:.2f}（{t7['gp']/t7['a']:.2f}）・利益 {t1['gp']-t1['a']:+,.0f}（{(t7['gp']-t7['a'])/7:+,.0f}/日）｜注文の見込み: クリックから {e_c:.1f}件（{t1['o']}件以下 {ple(t1['o'], e_c):.1%}）・広告費から {e_a:.1f}件（{ple(t1['o'], e_a):.1%}）")
    for n, camp in items:
        x = R[camp].get(T, [0, 0, 0]); v7 = per(camp, *PV); o1 = OB[n].get(T, 0); o7 = sum(OB[n].get(d, 0) for d in D7p); m1_ = (N.get(n, 0) - K.get(n, 0)) / A([T], n)
        P(f"      {n}: 広告費 {x[0]:,}（前7日 {v7[0]/7:,.0f}/日）・表示 {x[1]:,}（{v7[1]/7:,.0f}）・クリック {x[2]}（{v7[2]/7:.0f}）・クリック率 {x[2]/x[1]:.2%}（{v7[2]/v7[1]:.2%}）・クリック1回 {x[0]/x[2]:.0f}円（{v7[0]/v7[2]:.0f}円）・CPM {x[0]/x[1]*1000:,.0f}（{v7[0]/v7[1]*1000:,.0f}）・注文 {o1}（クリックからの見込み {x[2]*o7/v7[2]:.1f}・{o1}以下 {ple(o1, x[2]*o7/v7[2]):.0%}）・倍率 {m1_:.2f}")
# ---- ④ 商品ページの段ごと（広告を出している全商品）: 12/05 ↔ 11/28〜12/04 ----
L1 = {r_[0]: [int(x) for x in r_[1:]] for r_ in json.load(open(D0 + 'lp_1205_raw.json'))['rows']}; L7 = {r_[0]: [int(x) for x in r_[1:]] for r_ in json.load(open(D0 + 'lp_1128_1204_raw.json'))['rows']}
P('■ ④ 商品ページに着いた来訪の段ごと（Shopify・その商品ページから入った来訪）: 12/05 ↔ 11/28〜12/04 の7日')
LPS = (('伸縮ガラスクリーナー', '伸縮ガラスクリーナー', 'nano-fine-fiber-defogging-and-windproof-window-cleaning-brush'), ('ナノガラス脱毛パッド', 'ナノガラス脱毛パッド', 'washable-reusable-fuzz-remover'), ('2WAY防眩サンバイザー', '2WAY防眩サンバイザー', 'car-day-and-night-sun-goggles'),
       ('ワイド水切りワイパー', 'ワイド水切りワイパー', 'soft-silicone-car-squeegee'), ('W固定スマホ車載ホルダー', 'W固定スマホ車載ホルダー', 'vacuum-adsorption-car-mobile-phone'), ('スマートノーズEMS美顔器 v2', 'スマートノーズEMS美顔器v2', 'high-end-nose-massager-white'),
       ('快適マジックインソール v3', '快適マジックインソール v3', 'soft-super-sports-shock-absorption'), ('クリアビューレインガードフィルム v2', 'クリアビューレインガードフィルムv2', 'waterproof-film-for-car-rearview-mirror'), ('4-in-1マルチクリーナー', '4-in-1マルチクリーナー', 'portable-small-wireless-mini-dust-blower'),
       ('360°マルチクリップ車載スマホホルダー', '360°マルチクリップ車載スマホホルダー', 'car-phone-holder-in-car-dashboard'), ('ナノガラス爪やすり', 'ナノガラス爪やすり', 'crystal-combination-glass-nail-file'), ('ワイパーリフレッシュツール', 'ワイパーリフレッシュツール', 'car-wiper-hole-protective-cover'), ('ドアサイド収納ボックス', 'ドアサイド収納ボックス', 'car-multifunction-storage-box'))
tot1 = [0, 0, 0, 0]; tot7 = [0, 0, 0, 0]
for nm_, camp, hd in LPS:
    k1 = [k for k in L1 if hd in k]; k7 = [k for k in L7 if hd in k]; assert len(k1) == 1 and len(k7) <= 1, (hd, k1, k7)
    s1, c1, ck1, d1 = L1[k1[0]]; s7_, c7, ck7, d7 = L7[k7[0]] if k7 else (0, 0, 0, 0)
    x = R[camp][T]; pv = per(camp, *PV)
    for i, v_ in enumerate((s1, c1, ck1, d1)): tot1[i] += v_
    for i, v_ in enumerate((s7_, c7, ck7, d7)): tot7[i] += v_
    if s7_ < 150 or d7 < 5: P(f"  {nm_}: 来訪 {s1}・カート {c1}（{c1/s1:.1%}）・決済画面 {ck1}・購入 {d1}（{d1/s1:.2%}）｜7日は 来訪 {s7_}・購入 {d7}（少なくて比べられない）｜クリック {x[2]}・クリック1回 {x[0]/max(1,x[2]):.0f}円・来訪÷クリック {s1/max(1,x[2]):.2f}"); continue
    e = s1 * d7 / s7_
    P(f"  {nm_}: 来訪 {s1}・カート {c1}（{c1/s1:.1%}｜7日 {c7/s7_:.1%}・{c1}以下 {ple(c1, s1*c7/s7_):.0%}）・決済画面 {ck1}・購入 {d1}（{d1/s1:.2%}｜{d7/s7_:.2%}・見込み {e:.1f}件・{d1}件以下 {ple(d1, e):.0%}）・購入÷決済画面 {d1/ck1 if ck1 else 0:.0%}（{d7/ck7:.0%}・{d1}以下 {bino(d1, ck1, d7/ck7):.0%}）｜クリック {x[2]}（クリック率 {x[2]/x[1]:.2%}｜{pv[2]/pv[1]:.2%}・クリック1回 {x[0]/x[2]:.0f}円｜{pv[0]/pv[2]:.0f}円）・来訪÷クリック {s1/x[2]:.2f}（{s7_/pv[2]:.2f}）")
P(f"  上の13商品の合計: 来訪 {tot1[0]:,}・カート {tot1[1]}（{tot1[1]/tot1[0]:.2%}｜7日 {tot7[1]/tot7[0]:.2%}）・決済画面 {tot1[2]}・購入 {tot1[3]}（{tot1[3]/tot1[0]:.2%}｜{tot7[3]/tot7[0]:.2%}・見込み {tot1[0]*tot7[3]/tot7[0]:.1f}件・{tot1[3]}件以下 {ple(tot1[3], tot1[0]*tot7[3]/tot7[0]):.0%}）・購入÷決済画面 {tot1[3]/tot1[2]:.0%}（{tot7[3]/tot7[2]:.0%}）")
for k_, p_ in json.load(open(D0 + 'product_status_0045_raw.json'))['data'].items():
    vs = p_['variants']['nodes']; na = [v['title'] for v in vs if not v['availableForSale']]
    P(f"  商品の状態（12/06 00:4x の直読）: {p_['handle'][:34]}… {p_['status']}・在庫 {p_['totalInventory']:,}・値段 {sorted({v['price'] for v in vs})}・売れない組み合わせ {na if na else 'なし'}")
# ---- ⑤ 予算の基準に要る数字 ----
def mult(n, days):
    _, _, _, Nn, Kn = tot(days); a_ = A(days, n); return ((Nn.get(n, 0) - Kn.get(n, 0)) / a_ if a_ else None), Nn.get(n, 0) - Kn.get(n, 0) - a_, a_
def bud_day(camp, d): return sum(v for (c, a_), v in SN[nxt(d)].items() if c == camp)   # その日の最終の日予算（翌日 00時台の記録）
def cons(n, camp, days): return A(days, n) / sum(bud_day(camp, d) for d in days)
P('■ ⑤ 予算の基準に要る数字（倍率は小数4桁まで・12/05 の広告費は暫定・消化は 広告費 ÷ その日の最終日予算）')
P('  4-2（上げたあとの最初の終日が 1.25 以下なら戻す）: 今日は判定なし（12/05 02:19 のスマートノーズEMS美顔器 v2・02:41 のナノガラス爪やすりは 0時台より後の変更＝最初の終日は 12/06 → 判定は 12/07 朝）')
P('  基準2（2日続けて 1.25 未満 → −20%）・3-B（7日 1.5 以上・7日の消化 95% 以上 → +20%）に使う数字:')
LASTCHG = {'伸縮ガラスクリーナー': '12/04', 'ナノガラス脱毛パッド': '12/04', 'ワイド水切りワイパー': '12/05', '2WAY防眩サンバイザー': '12/04', '360°マルチクリップ車載スマホホルダー': '12/04', '4-in-1マルチクリーナー': '12/03', 'スマートノーズEMS美顔器': '12/05', 'クリアビューレインガードフィルム': '12/01', 'W固定スマホ車載ホルダー': '11/27', '快適マジックインソール': '11/26'}   # 最後に予算を変えた日（変更履歴・budget-snapshots）。変えた日の3日後から動かせる
for nm_, camp in (('伸縮ガラスクリーナー', '伸縮ガラスクリーナー'), ('ナノガラス脱毛パッド', 'ナノガラス脱毛パッド'), ('2WAY防眩サンバイザー', '2WAY防眩サンバイザー'), ('ワイド水切りワイパー', 'ワイド水切りワイパー'), ('W固定スマホ車載ホルダー', 'W固定スマホ車載ホルダー'), ('スマートノーズEMS美顔器', 'スマートノーズEMS美顔器'), ('クリアビューレインガードフィルム', 'クリアビューレインガードフィルムv2'), ('快適マジックインソール', '快適マジックインソール'), ('4-in-1マルチクリーナー', '4-in-1マルチクリーナー'), ('360°マルチクリップ車載スマホホルダー', '360°マルチクリップ車載スマホホルダー')):
    m7_, p7_, a7_ = mult(nm_, ALLD[-7:]); m1, _, a1 = mult(nm_, [T]); m0, _, _ = mult(nm_, [ALLD[-2]]); mm, _, _ = mult(nm_, [ALLD[-3]]); m3_, _, _ = mult(nm_, ALLD[-3:])
    P(f"    {nm_}: 12/03 {mm:.4f}・12/04 {m0:.4f}・12/05 {m1:.4f}・3日 {m3_:.4f}・7日 {m7_:.4f}（利益 {p7_:+,.0f}）・7日の消化 {cons(nm_, camp, ALLD[-7:]):.1%}・12/05 の消化 {a1/bud_day(camp, T):.1%}（{a1:,.0f} ÷ {bud_day(camp, T):,}）・最後に変えた日 {LASTCHG[nm_]}")
P('  3-A（出して10日以内・前日 1.86 以上・通算 1.86 以上・通算の消化 95% 以上 → +4,000円まで）:')
for nm_, start, camp in (('2WAY防眩サンバイザー', '2026-11-27', '2WAY防眩サンバイザー'), ('ナノガラス爪やすり', '2026-11-29', 'ナノガラス爪やすり'), ('ワイパーリフレッシュツール', '2026-12-02', 'ワイパーリフレッシュツール')):
    ds = [d for d in ALLD if d >= start]; m1, p1, a1 = mult(nm_, [T]); mc, pc, ac = mult(nm_, ds); cs = A(ds, nm_) / sum(bud_day(camp, d) for d in ds); cs2 = A(ds[1:], nm_) / sum(bud_day(camp, d) for d in ds[1:]) if len(ds) > 1 else 0
    ok = m1 >= 1.86 and mc >= 1.86 and cs >= 0.95
    P(f"    {nm_}（{start}〜・{len(ds)}日目）: 前日 {m1:.4f}・通算 {mc:.4f}（広告費 {ac:,.0f}・利益 {pc:+,.0f}）・通算の消化 {cs:.1%}（途中から出した初日を除くと {cs2:.1%}）→ {'上げる（+4,000円まで）' if ok else '上げない'}")
ds = [d for d in ALLD if d >= '2026-11-23']; mc, pc, ac = mult('クリアビューレインガードフィルム', ds); P(f"  クリアビューレインガードフィルム v2（2026-11-23〜・{len(ds)}日目＝3-B で見る）: 通算 {mc:.4f}（広告費 {ac:,.0f}・利益 {pc:+,.0f}）")
NM = {r_[1]: r_ for r_ in mrows('meta_ad_1205_raw.json')}
for camp in ('ナノガラス爪やすり', 'ワイパーリフレッシュツール', 'ドアサイド収納ボックス'):
    r_ = NM[camp]; P(f"  基準5 {camp} 12/05: 広告費 {z(r_[4]):,}・表示 {z(r_[5]):,}・クリック {z(r_[6])}（クリック率 {z(r_[6])/z(r_[5]):.2%}・クリック1回 {z(r_[4])/z(r_[6]):.0f}円）・LPV {z(r_[7])}・カート（Meta）{z(r_[8])}・購入（Meta）{z(r_[9])}")
NM0 = {r_[1]: r_ for r_ in mrows('meta_ad_1204_raw.json')}; NM00 = {r_[1]: r_ for r_ in mrows('../o1204/meta_ad_1203_raw.json')}; NM000 = {r_[1]: r_ for r_ in mrows('../o1203/meta_ad_1202_raw.json')}
rf = [x['ワイパーリフレッシュツール'] for x in (NM000, NM00, NM0, NM)]; sr = lambda j: sum(z(r_[j]) for r_ in rf)
mc, pc, ac = mult('ワイパーリフレッシュツール', [d for d in ALLD if d >= '2026-12-02']); o_rf = sum(OB['ワイパーリフレッシュツール'].get(d, 0) for d in ALLD[-4:])
P(f"  ワイパーリフレッシュツールの通算（12/02 19:35〜12/05・丸3日と少し）: 広告費 {sr(4):,}・クリック {sr(6)}（クリック率 {sr(6)/sr(5):.2%}・クリック1回 {sr(4)/sr(6):.0f}円）・カート（Meta）{sr(8)}・購入（Meta）{sr(9)}｜Shopify {o_rf}注文・倍率 {mc:.4f}・利益 {pc:+,.0f}（出している案の線 1.5／基準5 の7日 1.25）")
GB = ['2026-11-27', '2026-11-28', '2026-11-29', '2026-11-30', '2026-12-01', '2026-12-02', '2026-12-03']; GA = ['2026-12-04', T]
mg, pg, ag_ = mult('伸縮ガラスクリーナー', GB); mg1, pg1, ag1 = mult('伸縮ガラスクリーナー', GA)
P(f"  伸縮ガラスクリーナー（12/04 00:47 に 29,000→24,000）: 下げる前の7日（11/27〜12/03）倍率 {mg:.2f}・利益 {pg/7:+,.0f}/日・広告費 {ag_/7:,.0f}/日 → 12/04〜05（下げたあとの2日）倍率 {mg1:.2f}・利益 {pg1/2:+,.0f}/日・広告費 {ag1/2:,.0f}/日（12/06〜07 を足して並べる）")
# ---- ⑥ アカウントのクリック1回の値段 ----
AC = [l.strip().split(',') for l in open(D0 + 'meta_acct_daily_1004_1205.txt') if l[0] != '#']; AC = [(r_[0], int(r_[1]), int(r_[2]), int(r_[4])) for r_ in AC][-14:]; assert AC[-1][0] == T
P('■ ⑥ アカウント（日別・14日）CPM｜クリック率｜クリック1回: ' + '・'.join(f'{d[5:]} {c/i_*1000:,.0f}｜{k_/i_:.2%}｜{c/k_:.0f}円' for d, c, i_, k_ in AC))
# ---- ⑦ 入口別 ----
src = {r_[0]: [int(x) for x in r_[1:]] for r_ in json.load(open(D0 + 'sess_source_1205_raw.json'))['rows']}
prev = collections.defaultdict(lambda: [0, 0, 0, 0]); nday = 0
for d in ('1128', '1129', '1130', '1201', '1202', '1203', '1204'):
    f = glob.glob(f'scripts/daily/o{d}/sess_source_{d}_raw.json')
    if not f: continue
    nday += 1
    for r_ in json.load(open(f[0]))['rows']:
        for i in range(4): prev[r_[0]][i] += int(r_[1 + i])
P(f'■ ⑦ 入口別（12/05 ↔ 11/28〜12/04 の {nday}日の平均）')
for k_ in ('social', 'direct'):
    t2 = src[k_]; pv_ = prev[k_]
    P(f"  {k_}: 来訪 {t2[0]:,}（平均 {pv_[0]/nday:,.0f}）・カート率 {t2[1]/t2[0]:.2%}（{pv_[1]/pv_[0]:.2%}）・買う率 {t2[3]/t2[0]:.2%}（{pv_[3]/pv_[0]:.2%}・この割合なら {t2[3]}件以下 {ple(t2[3], t2[0]*pv_[3]/pv_[0]):.0%}）")
M = mrows('meta_ad_1205_raw.json'); ts = sum(v[0] for v in src.values()); lk = sum(z(r_[6]) for r_ in M)
P(f"  direct の割合: 12/05 {src['direct'][0]/ts:.0%}｜{nday}日の平均 {prev['direct'][0]/sum(v[0] for v in prev.values()):.0%}｜Meta のリンククリック（12/05）{lk:,} → social の来訪 ÷ クリック {src['social'][0]/lk:.2f}・全部の来訪 ÷ クリック {ts/lk:.2f}")
# ---- ⑧ その日だけの掘り下げ ----
P('■ ⑧-1 ナノガラス爪やすりの7日（11/29 19:07〜12/05）＝基準5 の7日判定')
NAIL = [d for d in ALLD if d >= '2026-11-29']; assert len(NAIL) == 7
_, _, _, Nn, Kn = tot(NAIL); s_n = Nn['ナノガラス爪やすり']; k_n = Kn['ナノガラス爪やすり']; a_n = A(NAIL, 'ナノガラス爪やすり'); o_n = sum(OB['ナノガラス爪やすり'].get(d, 0) for d in NAIL); rn = per('ナノガラス爪やすり', NAIL[0], NAIL[-1])
P(f"  通算: {o_n}注文・売上 {s_n:,}・原価 {k_n:,}・広告費 {a_n:,.0f}・倍率 {(s_n-k_n)/a_n:.4f}・利益 {s_n-k_n-a_n:+,.0f}｜クリック {rn[2]}（クリック率 {rn[2]/rn[1]:.2%}）・クリック1回 {rn[0]/rn[2]:.0f}円 ↔ クリック1回の粗利 {(s_n-k_n)/rn[2]:.0f}円・注文÷クリック {o_n/rn[2]:.2%}")
big = [o for o in json.load(open(D0 + 'bands_vip_1205_raw.json'))['data']['vip']['nodes'] if any(l['product']['id'].endswith('/15581127475442') and l['quantity'] >= 5 for l in o['lineItems']['nodes'])]; assert len(big) == 1
bq = sum(l['quantity'] for l in big[0]['lineItems']['nodes'] if l['product']['id'].endswith('/15581127475442')); bt = int(float(big[0]['currentTotalPriceSet']['shopMoney']['amount'])); cn = g['COST']['ナノガラス爪やすり']; pn = g['PRICE']['ナノガラス爪やすり']
s1_ = s_n - bt + pn; k1_ = k_n - bq * cn + cn; s0_ = s_n - bt; k0_ = k_n - bq * cn
P(f"  12/05 の {big[0]['name']} は1注文で {bq}個・{bt:,}円（15%OFF）。この1件を「1個の注文」だったとして数えると 7日の倍率 {(s1_-k1_)/a_n:.4f}・利益 {s1_-k1_-a_n:+,.0f}／この1件を除くと {(s0_-k0_)/a_n:.4f}・利益 {s0_-k0_-a_n:+,.0f}（基準5 の線 1.25・3-A の線 1.86）")
P('  日ごと（注文・個数は Shopify）: ' + '・'.join(f"{d[5:]} {OB['ナノガラス爪やすり'].get(d,0)}注文・広告費 {A([d],'ナノガラス爪やすり'):,.0f}・倍率 {mult('ナノガラス爪やすり',[d])[0]:.2f}" for d in NAIL))
# 12/02 に足した広告C の4日（12/02〜12/05）
P('■ ⑧-2 12/02 に足した広告C の4日（12/02〜12/05・Meta。12/05 は暫定）＝締め')
RAW4 = [('2026-12-02', '../o1203/meta_ad_1202_raw.json'), ('2026-12-03', '../o1204/meta_ad_1203_raw.json'), ('2026-12-04', 'meta_ad_1204_raw.json'), (T, 'meta_ad_1205_raw.json')]
AD4 = collections.defaultdict(lambda: collections.defaultdict(lambda: [0, 0, 0, 0]))   # (adset, ad) → 日 → cost, imp, clk, purchase
for d_, f_ in RAW4:
    for r_ in mrows(f_):
        if r_[0] != d_: continue
        x = AD4[(r_[2], r_[3])][d_]; x[0] += z(r_[4]); x[1] += z(r_[5]); x[2] += z(r_[6]); x[3] += z(r_[9])
def s4(keys): return [sum(AD4[k_][d_][i] for k_ in keys for d_, _ in RAW4) for i in range(4)]
for lab, aset, old, new in (('伸縮ガラスクリーナー 主', '伸縮ガラスクリーナー', 'A', 'C'), ('クリアビューレインガードフィルム v2', 'クリアビューレインガードフィルムv2', 'B', 'C')):
    o_, n_ = s4([(aset, old)]), s4([(aset, new)])
    share = ' → '.join(f"{AD4[(aset, new)][d_][0] / max(1, AD4[(aset, new)][d_][0] + AD4[(aset, old)][d_][0]):.0%}" for d_, _ in RAW4)
    P(f"  {lab}: 広告{new} の取り分（日ごと）{share}｜4日の合計 広告{old} 広告費 {o_[0]:,}・クリック率 {o_[2]/o_[1]:.2%}・クリック1回 {o_[0]/o_[2]:.0f}円・Meta 購入 {o_[3]}（1万円あたり {o_[3]/o_[0]*1e4:.2f}）／広告{new} 広告費 {n_[0]:,}（{n_[0]/(n_[0]+o_[0]):.0%}）・クリック率 {n_[2]/n_[1]:.2%}・クリック1回 {n_[0]/max(1,n_[2]):.0f}円・Meta 購入 {n_[3]}（1万円あたり {n_[3]/n_[0]*1e4:.2f}）")
gm = s4([('伸縮ガラスクリーナー', 'A'), ('伸縮ガラスクリーナー', 'C')]); gs = s4([('伸縮ガラスクリーナー sabu', 'A')])
P(f"  伸縮ガラスクリーナー 主（A＋C）↔ sabu（4日）: 主 広告費 {gm[0]:,}・クリック率 {gm[2]/gm[1]:.2%}・クリック1回 {gm[0]/gm[2]:.0f}円・Meta 購入 {gm[3]}（1万円あたり {gm[3]/gm[0]*1e4:.2f}）／sabu {gs[0]:,}・{gs[2]/gs[1]:.2%}・{gs[0]/gs[2]:.0f}円・{gs[3]}（{gs[3]/gs[0]*1e4:.2f}）")
# W固定スマホ車載ホルダー: 広告セット別
P('■ ⑧-3 W固定スマホ車載ホルダー（12/04 0.77・12/05 1.19＝基準2）: 広告セット別（Meta の購入計上。後の日のファイルで上書き＝確定値）')
PUR = {}
for f_ in sorted(glob.glob('scripts/daily/o1*/ad_purchase_*.txt')):
    for l in open(f_):
        if l[0] == '#': continue
        q = l.strip().split(',')
        if len(q) == 8 and q[0][:5] == '2026-': PUR[(q[0], q[1], q[2], q[3])] = (int(q[4]), int(q[5]), int(q[6]), int(q[7]))
def wsum(aset, days): v = [x for (d_, c_, a_, ad_), x in PUR.items() if c_ == 'W固定スマホ車載ホルダー' and a_ == aset and d_ in days]; return [sum(x[i] for x in v) for i in range(4)]
for lab, days in (('14日（11/22〜12/05）', ALLD[-14:]), ('7日（11/29〜12/05）', ALLD[-7:]), ('3日（12/03〜12/05）', ALLD[-3:])):
    a_, b_ = wsum('W固定スマホ車載ホルダー', days), wsum('W固定スマホ車載ホルダー -sab', days)
    P(f"  {lab}: 主（広告A）広告費 {a_[0]:,}・クリック1回 {a_[0]/a_[2]:.0f}円・Meta 購入 {a_[3]}（1万円あたり {a_[3]/a_[0]*1e4:.2f}）／-sab（広告B）{b_[0]:,}・{b_[0]/b_[2]:.0f}円・{b_[3]}（{b_[3]/b_[0]*1e4:.2f}）")
P('  日ごと（Shopify の注文・倍率）: ' + '・'.join(f"{d[5:]} {OB['W固定スマホ車載ホルダー'].get(d,0)}注文・{mult('W固定スマホ車載ホルダー',[d])[0]:.2f}" for d in ALLD[-10:]))
# クリアビューレインガードフィルム v2: クリック1回の値段
RG = 'クリアビューレインガードフィルム'; RGC = 'クリアビューレインガードフィルムv2'
P(f"■ ⑧-4 クリアビューレインガードフィルム v2: 日ごとのクリック1回の値段と注文（基準2 は 12/04 が {mult(RG, ['2026-12-04'])[0]:.4f} で「2日続けて 1.25 未満」に当たらない）")
P('  ' + '・'.join(f"{d[5:]} 広告費 {R[RGC][d][0]:,}・クリック {R[RGC][d][2]}（クリック率 {R[RGC][d][2]/R[RGC][d][1]:.2%}・1回 {R[RGC][d][0]/R[RGC][d][2]:.0f}円・CPM {R[RGC][d][0]/R[RGC][d][1]*1000:,.0f}）・{OB[RG].get(d,0)}注文・倍率 {mult(RG,[d])[0]:.2f}" for d in ALLD[-7:]))
for lab, days in (('7日（11/29〜12/05）', ALLD[-7:]), ('3日（12/03〜12/05）', ALLD[-3:]), ('最初の6日（11/23〜28）', [d for d in ALLD if '2026-11-23' <= d <= '2026-11-28'])):
    m_, p_, a_ = mult(RG, days); v_ = per(RGC, days[0], days[-1]); gp_ = m_ * a_; o_ = sum(OB[RG].get(d, 0) for d in days)
    P(f"  {lab}: 倍率 {m_:.2f}・利益 {p_:+,.0f}（{p_/len(days):+,.0f}/日）・{o_}注文｜クリック1回 {v_[0]/v_[2]:.0f}円（CPM {v_[0]/v_[1]*1000:,.0f}・クリック率 {v_[2]/v_[1]:.2%}）↔ クリック1回の粗利 {gp_/v_[2]:.0f}円（1.25 の線 {gp_/v_[2]/1.25:.0f}円）・注文÷クリック {o_/v_[2]:.2%}")
# ワイパーリフレッシュツール: 7日（12/02〜12/08）で 1.25 に届く見込み
P('■ ⑧-5 ワイパーリフレッシュツール: 7日（12/02〜12/08）で倍率 1.25 に届くには')
RFD = [d for d in ALLD if d >= '2026-12-02']; _, _, _, Nn, Kn = tot(RFD); gp_ = Nn['ワイパーリフレッシュツール'] - Kn['ワイパーリフレッシュツール']; a_ = A(RFD, 'ワイパーリフレッシュツール'); o_ = sum(OB['ワイパーリフレッシュツール'].get(d, 0) for d in RFD); q_ = g['agg'](RFD, 'x' + RFD[0] + RFD[-1])[2]['ワイパーリフレッシュツール']
rem = 8000 * 3; unit = g['PRICE']['ワイパーリフレッシュツール'] - g['COST']['ワイパーリフレッシュツール']; need_gp = 1.25 * (a_ + rem) - gp_; gpo = gp_ / o_; need_o = math.ceil(need_gp / gpo); e_o = o_ / a_ * rem
vr = per('ワイパーリフレッシュツール', RFD[0], RFD[-1])
P(f"  ここまで（{len(RFD)}日）: 広告費 {a_:,.0f}・{o_}注文 {q_}セット・粗利 {gp_:,}・倍率 {gp_/a_:.2f}｜クリック1回 {vr[0]/vr[2]:.0f}円 ↔ クリック1回の粗利 {gp_/vr[2]:.0f}円（1.25 の線 {gp_/vr[2]/1.25:.0f}円）")
P(f"  残り3日（12/06〜08・日予算 8,000×3＝{rem:,}）で要る粗利 {need_gp:,.0f} ＝ {need_o}注文以上（1注文の粗利 {gpo:,.0f}円で）。これまでの売れ方（注文÷広告費）なら見込み {e_o:.1f}注文 → {need_o}注文以上になる確率 {1-ple(need_o-1, e_o):.0%}")
open(D0 + 'deep_1206.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
