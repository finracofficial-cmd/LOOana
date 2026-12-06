# -*- coding: utf-8 -*-
"""12/07 定例の深掘り（12/06 日 の実績・広告費は 12/07 07時台の暫定）。ユーザー「昨日の分析と打ち手」
① 12/06 の利益を、前7日（11/29〜12/05）の平均との差（倍率の分・量の分）に分ける。差の大きい商品も並べる
①-2 なぜ: 倍率 ＝ 1注文の粗利 × 注文÷クリック ÷ クリック1回の値段（＝CPM ÷ クリック率）。12/06 を 前7日・1週前の同じ曜日（11/28）・2週前（11/21）・前30日と比べる
② 消化（広告費 ÷ その日の最終日予算の合計）を日ごとに並べる
③ 同じキャンペーンの中での CPM・クリック率・クリック1回の値段: 11/18〜24 → 11/25〜27 → 11/28〜30 → 12/01〜03 → 12/05 → 12/06（毎朝1行載せると決めた数字）・同じ曜日（11/21・11/28）・12/06 の時間帯別
③-2 12/06 に予算を動かした商品（02:19・02:41 に上げた2本・02:42 に下げた1本）↔ 動かしていない8本: 広告費・表示・クリック・注文・倍率（12/06 ↔ 前7日の1日平均）
④ 広告を出している全商品の商品ページの段ごとの数: 12/06 ↔ 11/29〜12/05
⑤ 予算の基準の当てはめに要る数字: 基準2・3-A（通算の消化）・3-B（7日の倍率と7日の消化）・基準5（4-2 の判定は今日は無い）
⑥ アカウントのクリック1回の値段（日別）
⑦ 入口別（social／direct）の来訪と買う率: 12/06 ↔ 11/29〜12/05
⑧ その日だけの掘り下げ: ナノガラス爪やすりの7日判定（1注文9個を分けて見る）・12/02 に足した広告C の4日の締め・W固定スマホ車載ホルダー（基準2）の広告セット別・クリアビューレインガードフィルム v2 のクリック1回の値段
入力: w1206.py（CSV）・budget-snapshots.csv・ad_level_1026_1206.txt・meta_ad_1205_raw.json・meta_ad_1206_raw.json・../o1203/meta_ad_1202_raw.json・../o1205/meta_ad_1203_raw.json・hourly_1206_raw.txt・lp_1206_raw.json・lp_1129_1205_raw.json・product_status_0720_raw.json・
      meta_acct_daily_1004_1206.txt・sess_daily_1004_1206.json・sess_source_1206_raw.json・../o11xx/sess_source_*_raw.json・../o11xx〜o1206/orders_by_product_*.txt・data/daily/daily_order_bands.csv・bands_vip_1206_raw.json"""
import io, contextlib, json, os, csv, math, collections, datetime, glob
D0 = os.path.dirname(os.path.abspath(__file__)) + '/'; os.chdir(D0 + '../../..')
g = {}
with contextlib.redirect_stdout(io.StringIO()): exec(open('scripts/daily/w1206.py').read(), g)
A, ALLD, agg, WIN, ACCT = g['A'], g['ALLD'], g['agg'], g['WIN'], g['ACCT']
out = []
def P(s=''): print(s); out.append(s)
T = '2026-12-06'; PV = ('2026-11-29', '2026-12-05')
def tot(days):
    k = 'x' + days[0] + days[-1]; WIN[k] = days; N, DC, Q, K = agg(days, k); return sum(N.values()), sum(K.values()), ACCT(days), N, K
ple = lambda k, l: sum(math.exp(-l + i * math.log(l) - math.lgamma(i + 1)) for i in range(k + 1)) if l > 0 else 1.0
bino = lambda k_, n_, p_: sum(math.comb(n_, i) * p_ ** i * (1 - p_) ** (n_ - i) for i in range(k_ + 1))
z = lambda x: 0 if x in ('null', '') else int(x)
def mrows(f): return [l.strip().split(',') for l in json.load(open(D0 + f))['data']['data'].split('\n')[1:] if l.strip()]
# ---- ① ----
s, k, a, N, K = tot([T]); p = s - k - a; D7p = ALLD[-8:-1]; assert (D7p[0], D7p[-1]) == PV; s7, k7, a7, N7, K7 = tot(D7p); m7 = (s7 - k7) / a7; m = (s - k) / a
P(f"■ ① 12/06 の利益 {p:,.0f}（倍率 {m:.2f}・広告費 {a:,.0f}・暫定）↔ 前の7日（11/29〜12/05）の平均 {(s7-k7-a7)/7:,.0f}/日（倍率 {m7:.2f}・広告費 {a7/7:,.0f}/日）")
P(f"  差 {p-(s7-k7-a7)/7:+,.0f} ＝ 倍率の分 {(m-m7)*a:+,.0f} ＋ 量の分 {(m7-1)*(a-a7/7):+,.0f}")
mv = []
for n in set(N) | set(N7) | {x for x in g['MAP'] if A([T], x) or A(D7p, x)}:
    gp = N.get(n, 0) - K.get(n, 0); ad = A([T], n); gp7 = N7.get(n, 0) - K7.get(n, 0); ad7 = A(D7p, n); mv.append((gp - ad - (gp7 - ad7) / 7, n, gp, ad, gp7, ad7))
P('  前7日の平均との差が大きい商品（±8,000円以上）:')
for dlt, n, gp, ad, gp7, ad7 in sorted(mv):
    if abs(dlt) >= 8000: P(f"    {n}: 利益 {gp-ad:+,.0f}（倍率 {gp/ad if ad else 0:.2f}・広告費 {ad:,.0f}）↔ 前7日の平均 {(gp7-ad7)/7:+,.0f}/日（{gp7/ad7 if ad7 else 0:.2f}・{ad7/7:,.0f}）＝ {dlt:+,.0f}")
# ---- ①-2 なぜ ----
MA = {}
for l in open(D0 + 'meta_acct_daily_1004_1206.txt'):
    if l[0] != '#': q = l.strip().split(','); MA[q[0]] = [int(x) for x in q[1:]]   # cost, imp, reach, clicks, lpv, atc, purchase
OR = {r_['date']: int(r_['orders']) for r_ in csv.DictReader(open('data/daily/daily_order_bands.csv'))}
SE = {r_[0]: [int(x) for x in r_[1:]] for r_ in json.load(open(D0 + 'sess_daily_1004_1206.json'))['rows']}
def parts(days):
    s_, k_, a_, _, _ = tot(days); o = sum(OR[d] for d in days); c = sum(MA[d][3] for d in days); i_ = sum(MA[d][1] for d in days); v = sum(SE[d][0] for d in days)
    return dict(m=(s_ - k_) / a_, gpo=(s_ - k_) / o, opc=o / c, cpc=a_ / c, cpm=a_ / i_ * 1000, ctr=c / i_, o=o, c=c, a=a_, gp=s_ - k_, vpc=v / c, cvr=o / v, v=v, n=len(days))
t_ = parts([T])
P('■ ①-2 なぜ: 倍率 ＝ 1注文の粗利 × 注文÷クリック ÷ クリック1回の値段（クリック1回の値段 ＝ CPM ÷ クリック率）。アカウント全体・Meta のリンククリック')
P(f"  12/06: 倍率 {t_['m']:.2f} ＝ 1注文の粗利 {t_['gpo']:,.0f}円 × 注文÷クリック {t_['opc']:.2%}（{t_['o']}件÷{t_['c']:,}）÷ クリック1回 {t_['cpc']:.0f}円（CPM {t_['cpm']:,.0f}・クリック率 {t_['ctr']:.2%}）｜来訪÷クリック {t_['vpc']:.2f}・注文÷来訪 {t_['cvr']:.2%}")
for lab, days in (('前7日（11/29〜12/05）', D7p), ('1週前の同じ曜日（11/29 日）', ['2026-11-29']), ('2週前の同じ曜日（11/22 日）', ['2026-11-22']), ('前30日（11/06〜12/05）', ALLD[-31:-1])):
    b_ = parts(days)
    P(f"  ↔ {lab}: 倍率 {b_['m']:.2f}・1注文の粗利 {b_['gpo']:,.0f}・注文÷クリック {b_['opc']:.2%}・クリック1回 {b_['cpc']:.0f}円（CPM {b_['cpm']:,.0f}・クリック率 {b_['ctr']:.2%}）・来訪÷クリック {b_['vpc']:.2f}・注文÷来訪 {b_['cvr']:.2%}")
    P(f"      12/06 ÷ これ: 倍率 ×{t_['m']/b_['m']:.2f} ＝ 1注文の粗利 ×{t_['gpo']/b_['gpo']:.2f} × 注文÷クリック ×{t_['opc']/b_['opc']:.2f} ÷ クリック1回 ×{t_['cpc']/b_['cpc']:.2f}（CPM ×{t_['cpm']/b_['cpm']:.2f}・クリック率 ×{t_['ctr']/b_['ctr']:.2f}）")
    if lab.startswith('前7日'):
        e = t_['c'] * b_['opc']; P(f"      12/06 のクリック {t_['c']:,} × 前7日の 注文÷クリック ＝ 見込み {e:.1f}件 → 実際 {t_['o']}件（{t_['o']}件以下 {ple(t_['o'], e):.0%}）")
        c2 = t_['a'] / b_['cpc']; P(f"      同じ広告費 {t_['a']:,.0f} を前7日のクリック1回の値段（{b_['cpc']:.0f}円）で買えていたら クリック {c2:,.0f}（実際 {t_['c']:,}）→ 同じ買われ方（12/06 の 注文÷クリック・1注文の粗利）で 粗利 {c2*t_['opc']*t_['gpo']:,.0f}・利益 {c2*t_['opc']*t_['gpo']-t_['a']:,.0f}・倍率 {c2*t_['opc']*t_['gpo']/t_['a']:.2f}（実際 利益 {t_['gp']-t_['a']:,.0f}・{t_['m']:.2f}）")
        e2 = t_['a'] * b_['o'] / b_['a']; P(f"      広告費から見込む注文（前7日の 注文÷広告費）: {e2:.1f}件 → {t_['o']}件（{t_['o']}件以下 {ple(t_['o'], e2):.1%}）")
P('  日ごと（直近7日）: ' + '・'.join(f"{d[5:]} 倍率 {parts([d])['m']:.2f}｜クリック1回 {parts([d])['cpc']:.0f}円｜注文÷クリック {parts([d])['opc']:.2%}" for d in ALLD[-7:]))
b30 = parts(ALLD[-31:-1]); P(f"  12/06 のクリック1回（{t_['cpc']:.0f}円）のまま、前30日の買われ方（1注文の粗利 {b30['gpo']:,.0f}円・注文÷クリック {b30['opc']:.2%}）だったら 倍率 {b30['gpo']*b30['opc']/t_['cpc']:.2f}（実際 {t_['m']:.2f}）")
cpcs = sorted((MA[d][0] / MA[d][3], d) for d in ALLD[-30:]); ctrs = sorted((MA[d][3] / MA[d][1], d) for d in ALLD[-30:]); cpms = sorted((MA[d][0] / MA[d][1] * 1000, d) for d in ALLD[-30:])
P(f"  30日（11/07〜12/06）の中での 12/06 の位置: クリック1回 {t_['cpc']:.0f}円は高いほうから {[d for _, d in cpcs[::-1]].index(T)+1}番目・クリック率 {t_['ctr']:.2%} は低いほうから {[d for _, d in ctrs].index(T)+1}番目・CPM {t_['cpm']:,.0f} は高いほうから {[d for _, d in cpms[::-1]].index(T)+1}番目")
# ---- ② 消化 ----
SN = collections.defaultdict(dict)
for r in csv.DictReader(open('data/budget-snapshots.csv')): SN[r['snapshot_date']][(r['campaign'], r['adset'])] = int(r['daily_budget'])
nxt = lambda d: (datetime.date.fromisoformat(d) + datetime.timedelta(1)).isoformat()
P('■ ② 消化（その日の広告費 ÷ 翌日 00時台の記録の日予算の合計。途中で出した・止めた商品がある日はずれる）')
line = []
for d in ALLD[-14:]:
    b = sum(SN[nxt(d)].values()) if nxt(d) in SN else 0; line.append(f"{d[5:]}（{g['wd'](d)}）{ACCT([d])/b:.0%}" if b else f"{d[5:]} —")
P('  ' + '・'.join(line))
b28 = sum(SN['2026-12-07'].values()); P(f"  12/06: {a:,.0f} ÷ {b28:,} ＝ {a/b28:.1%}（広告費は 12/07 07時台の暫定。12/07 の記録には 12/06 の午後に出した3本〔スライド式スティック茶こし 14:50・ナノガラス脱毛パッド２冬テスト 15:13・伸縮ワックス洗車ブラシ v2 16:25・各 8,000〕が入り、14:44 に止めたワイパーリフレッシュツールは 0）")
NMx = mrows('meta_ad_1206_raw.json'); ad_new = sum(z(r_[4]) for r_ in NMx if r_[1] in ('スライド式スティック茶こし', '伸縮ワックス洗車ブラシv2', 'ワイパーリフレッシュツール') or r_[2] == 'ナノガラス脱毛パッド２冬テスト')
P(f"  午後に出した3本と止めたワイパーリフレッシュツール（合計 {ad_new:,}円）を除くと {a-ad_new:,.0f} ÷ {b28-24000:,} ＝ {(a-ad_new)/(b28-24000):.1%}（日曜はふだん 102〜118%）")
# ---- ③ 同じキャンペーンの中 ----
R = collections.defaultdict(lambda: collections.defaultdict(lambda: [0, 0, 0]))
for l in open(D0 + 'ad_level_1026_1206.txt'):
    if l[0] == '#': continue
    d, c, a_, ad, cost, imp, clk = l.strip().split(','); x = R[c][d]; x[0] += int(cost); x[1] += int(imp); x[2] += int(clk)
PER = (('11/18〜24', '2026-11-18', '2026-11-24'), ('11/25〜27', '2026-11-25', '2026-11-27'), ('11/28〜30', '2026-11-28', '2026-11-30'), ('12/01〜03', '2026-12-01', '2026-12-03'), ('12/04〜05', '2026-12-04', '2026-12-05'), ('12/06', T, T))
NP = len(PER)
def per(c, lo, hi): v = [x for d, x in R[c].items() if lo <= d <= hi]; return [sum(x[i] for x in v) for i in range(3)]
P('■ ③ 同じキャンペーンの中: CPM｜クリック率｜クリック1回の値段（' + ' → '.join(p_[0] for p_ in PER) + '）')
agg4 = [[0, 0, 0] for _ in PER]
for c in sorted(R, key=lambda c: -R[c].get(T, [0])[0]):
    v = [per(c, lo, hi) for _, lo, hi in PER]
    if v[-1][0] < 1000: continue
    if v[0][1] < 5000 or v[1][1] < 2000 or v[2][1] < 500 or min(x[1] for x in v[3:]) < 300: P(f"  {c}: （前の配信が少ない）→ 12/06 CPM {v[-1][0]/v[-1][1]*1000:,.0f}・クリック率 {v[-1][2]/v[-1][1]:.2%}・クリック1回 {v[-1][0]/max(1,v[-1][2]):.0f}円"); continue
    w = v[-1][1]
    for i in range(NP): agg4[i][0] += v[i][0] / v[i][1] * w; agg4[i][2] += v[i][2] / v[i][1] * w; agg4[i][1] += w   # どの時期も「12/06 の表示の割合」で重みをつける（顔ぶれの違いを除く）
    P(f"  {c}: CPM " + ' → '.join(f"{x[0]/x[1]*1000:,.0f}" for x in v) + '｜クリック率 ' + ' → '.join(f"{x[2]/x[1]:.2%}" for x in v) + '｜クリック1回 ' + ' → '.join(f"{x[0]/max(1,x[2]):.0f}" for x in v) + f"円（12/06 は 11/18〜24 の {(v[-1][0]/v[-1][2])/(v[0][0]/v[0][2])-1:+.0%}）")
P('  上の合計（12/06 の表示の割合でそろえた）: CPM ' + ' → '.join(f"{x[0]/x[1]*1000:,.0f}" for x in agg4) + '｜クリック率 ' + ' → '.join(f"{x[2]/x[1]:.2%}" for x in agg4) + '｜クリック1回 ' + ' → '.join(f"{x[0]/x[2]:.0f}" for x in agg4) + f"円（12/06 は 11/18〜24 の CPM {agg4[-1][0]/agg4[0][0]-1:+.0%}・クリック率 {(agg4[-1][2]/agg4[-1][1])/(agg4[0][2]/agg4[0][1])-1:+.0%}・クリック1回 {(agg4[-1][0]/agg4[-1][2])/(agg4[0][0]/agg4[0][2])-1:+.0%}）")
# 同じ曜日（日）どうし: 12/06 ↔ 11/29 ↔ 11/22。3日とも配信があったキャンペーンだけ・12/06 の表示の割合でそろえる
WK = ('2026-11-22', '2026-11-29', T); ag = [[0, 0, 0] for _ in WK]; used = []
for c in R:
    v = [R[c].get(d, [0, 0, 0]) for d in WK]
    if min(x[1] for x in v) < 300 or v[-1][0] < 1000: continue
    used.append(c); w = v[-1][1]
    for i in range(3): ag[i][0] += v[i][0] / v[i][1] * w; ag[i][2] += v[i][2] / v[i][1] * w; ag[i][1] += w
P(f"  同じ曜日（日）どうし・{len(used)}キャンペーン（{'・'.join(used)}）: " + ' → '.join(f"{d[5:]} CPM {x[0]/x[1]*1000:,.0f}・クリック率 {x[2]/x[1]:.2%}・クリック1回 {x[0]/x[2]:.0f}円" for d, x in zip(WK, ag)))
P(f"    12/06 ÷ 11/29: CPM ×{ag[2][0]/ag[1][0]:.2f}・クリック率 ×{ag[2][2]/ag[1][2]:.2f}・クリック1回 ×{(ag[2][0]/ag[2][2])/(ag[1][0]/ag[1][2]):.2f} ／ 12/06 ÷ 11/22: CPM ×{ag[2][0]/ag[0][0]:.2f}・クリック率 ×{ag[2][2]/ag[0][2]:.2f}・クリック1回 ×{(ag[2][0]/ag[2][2])/(ag[0][0]/ag[0][2]):.2f}")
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
P(f"    その前の27日（11/09〜12/05）の中で: 12/06 のクリック率 ×{tw[1]:.2f} より低い日 {sum(1 for x in r_ctr if x < tw[1])}/27・CPM ×{tw[0]:.2f} より高い日 {sum(1 for x in r_cpm if x > tw[0])}/27・クリック1回 ×{tw[2]:.2f} より高い日 {sum(1 for x in r_cpc if x > tw[2])}/27")
MH = {}
for l in open(D0 + 'hourly_1206_raw.txt'):
    if l.startswith('MH,'): _, h, c_, i_, lpv, atc, pu, lk_ = l.strip().split(','); MH[int(h)] = (int(c_), int(i_), int(lk_))
for lab, hs in (('0〜10時台', range(0, 11)), ('11〜16時台', range(11, 17)), ('17〜23時台', range(17, 24))):
    c_, i_, k_ = (sum(MH[h][j] for h in hs) for j in range(3)); P(f"    12/06 の {lab}: 広告費 {c_:,}・CPM {c_/i_*1000:,.0f}・クリック率 {k_/i_:.2%}・クリック1回 {c_/k_:.0f}円")
# ---- ③-2 予算を動かした商品 ↔ 動かしていない商品 ----
OB = collections.defaultdict(dict)   # 商品名 → 日 → 注文数
for f in sorted(glob.glob('scripts/daily/o1*/orders_by_product_*.txt')):
    for l in open(f):
        if l[0] == '#': continue
        q = l.strip().split(',')
        if len(q) >= 3 and q[0][:5] == '2026-' and q[2].isdigit(): OB[q[1]][q[0]] = int(q[2])   # 後の日のファイルで上書き（同じ日は同じ値）。o1114 のような別の形のファイルは読み飛ばす
for d_ in ALLD[-8:]: assert any(d_ in v for v in OB.values()), ('注文数のファイルがない日', d_)
GRP = (('12/06 00:18 に上げた1本（4-in-1マルチクリーナー 13,000→15,000）', (('4-in-1マルチクリーナー', '4-in-1マルチクリーナー'),)),
       ('12/06 00:20〜00:21 に下げた2本（W固定スマホ車載ホルダー 16,500→14,000・クリアビューレインガードフィルム v2 12,000→8,000）', (('W固定スマホ車載ホルダー', 'W固定スマホ車載ホルダー'), ('クリアビューレインガードフィルム', 'クリアビューレインガードフィルムv2'))),
       ('12/06 に予算を変えていない8本（ナノガラス脱毛パッドは 15:13 に足した冬テストの 2,322円を含む）', (('伸縮ガラスクリーナー', '伸縮ガラスクリーナー'), ('ナノガラス脱毛パッド', 'ナノガラス脱毛パッド'), ('2WAY防眩サンバイザー', '2WAY防眩サンバイザー'), ('ワイド水切りワイパー', 'ワイド水切りワイパー'), ('スマートノーズEMS美顔器', 'スマートノーズEMS美顔器v2'), ('快適マジックインソール', '快適マジックインソール v3'), ('ナノガラス爪やすり', 'ナノガラス爪やすり'), ('360°マルチクリップ車載スマホホルダー', '360°マルチクリップ車載スマホホルダー'))))
P('■ ③-2 12/06 に予算を動かした商品 ↔ 動かしていない商品（12/06 ↔ 前7日 11/29〜12/05 の1日平均。注文は Shopify・クリックは Meta）')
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
# ---- ④ 商品ページの段ごと（広告を出している全商品）: 12/06 ↔ 11/29〜12/05 ----
L1 = {r_[0]: [int(x) for x in r_[1:]] for r_ in json.load(open(D0 + 'lp_1206_raw.json'))['rows']}; L7 = {r_[0]: [int(x) for x in r_[1:]] for r_ in json.load(open(D0 + 'lp_1129_1205_raw.json'))['rows']}
P('■ ④ 商品ページに着いた来訪の段ごと（Shopify・その商品ページから入った来訪）: 12/06 ↔ 11/29〜12/05 の7日')
LPS = (('伸縮ガラスクリーナー', '伸縮ガラスクリーナー', 'nano-fine-fiber-defogging-and-windproof-window-cleaning-brush'), ('ナノガラス脱毛パッド', 'ナノガラス脱毛パッド', 'washable-reusable-fuzz-remover'), ('2WAY防眩サンバイザー', '2WAY防眩サンバイザー', 'car-day-and-night-sun-goggles'),
       ('ワイド水切りワイパー', 'ワイド水切りワイパー', 'soft-silicone-car-squeegee'), ('W固定スマホ車載ホルダー', 'W固定スマホ車載ホルダー', 'vacuum-adsorption-car-mobile-phone'), ('スマートノーズEMS美顔器 v2', 'スマートノーズEMS美顔器v2', 'high-end-nose-massager-white'),
       ('快適マジックインソール v3', '快適マジックインソール v3', 'soft-super-sports-shock-absorption'), ('クリアビューレインガードフィルム v2', 'クリアビューレインガードフィルムv2', 'waterproof-film-for-car-rearview-mirror'), ('4-in-1マルチクリーナー', '4-in-1マルチクリーナー', 'portable-small-wireless-mini-dust-blower'),
       ('360°マルチクリップ車載スマホホルダー', '360°マルチクリップ車載スマホホルダー', 'car-phone-holder-in-car-dashboard'), ('ナノガラス爪やすり', 'ナノガラス爪やすり', 'crystal-combination-glass-nail-file'), ('ワイパーリフレッシュツール', 'ワイパーリフレッシュツール', 'car-wiper-hole-protective-cover'), ('スライド式スティック茶こし', 'スライド式スティック茶こし', 'stainless-steel-hanging-tea-strainer'), ('伸縮ワックス洗車ブラシ v2', '伸縮ワックス洗車ブラシv2', 'car-wash-cotton-thread-telescopic-wax-mop'))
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
P(f"  上の{len(LPS)}商品の合計: 来訪 {tot1[0]:,}・カート {tot1[1]}（{tot1[1]/tot1[0]:.2%}｜7日 {tot7[1]/tot7[0]:.2%}）・決済画面 {tot1[2]}・購入 {tot1[3]}（{tot1[3]/tot1[0]:.2%}｜{tot7[3]/tot7[0]:.2%}・見込み {tot1[0]*tot7[3]/tot7[0]:.1f}件・{tot1[3]}件以下 {ple(tot1[3], tot1[0]*tot7[3]/tot7[0]):.0%}）・購入÷決済画面 {tot1[3]/tot1[2]:.0%}（{tot7[3]/tot7[2]:.0%}）")
for k_, p_ in json.load(open(D0 + 'product_status_0720_raw.json'))['data'].items():
    vs = p_['variants']['nodes']; na = [v['title'] for v in vs if not v['availableForSale']]
    P(f"  商品の状態（12/07 07:2x の直読）: {p_['handle'][:34]}… {p_['status']}・在庫 {p_['totalInventory']:,}・値段 {sorted({v['price'] for v in vs})}・売れない組み合わせ {na if na else 'なし'}")
# ---- ⑤ 予算の基準に要る数字 ----
def mult(n, days):
    _, _, _, Nn, Kn = tot(days); a_ = A(days, n); return ((Nn.get(n, 0) - Kn.get(n, 0)) / a_ if a_ else None), Nn.get(n, 0) - Kn.get(n, 0) - a_, a_
def bud_day(camp, d): return sum(v for (c, a_), v in SN[nxt(d)].items() if c == camp)   # その日の最終の日予算（翌日の記録）
def cons(n, camp, days): return A(days, n) / sum(bud_day(camp, d) for d in days)
P('■ ⑤ 予算の基準に要る数字（倍率は小数4桁まで・12/06 の広告費は暫定・消化は 広告費 ÷ その日の最終日予算）')
P('  4-2（上げたあとの最初の終日が 1.25 以下なら戻す）:')
for nm_, when, frm, to in (('スマートノーズEMS美顔器', '12/05 02:19', 14000, 16000), ('ナノガラス爪やすり', '12/05 02:41', 8000, 11000), ('4-in-1マルチクリーナー', '12/06 00:18', 13000, 15000)):
    m1, p1, a1 = mult(nm_, [T]); P(f"    {nm_}（{when} に {frm:,}→{to:,}・最初の終日 12/06）: 12/06 {m1:.4f}・広告費 {a1:,.0f}・利益 {p1:+,.0f} → {'戻す（' + f'{to:,}→{frm:,}）' if m1 <= 1.25 else '通過'}")
P('  基準2（2日続けて 1.25 未満 → −20%）・3-B（7日 1.5 以上・7日の消化 95% 以上 → +20%）に使う数字:')
LASTCHG = {'伸縮ガラスクリーナー': '12/04', 'ナノガラス脱毛パッド': '12/04', 'ワイド水切りワイパー': '12/05', '2WAY防眩サンバイザー': '12/04', '360°マルチクリップ車載スマホホルダー': '12/04', '4-in-1マルチクリーナー': '12/06', 'スマートノーズEMS美顔器': '12/05', 'クリアビューレインガードフィルム': '12/06', 'W固定スマホ車載ホルダー': '12/06', '快適マジックインソール': '11/26', 'ナノガラス爪やすり': '12/05'}   # 最後に予算を変えた日（変更履歴・budget-snapshots）。変えた日の3日後から動かせる
for nm_, camp in (('伸縮ガラスクリーナー', '伸縮ガラスクリーナー'), ('ナノガラス脱毛パッド', 'ナノガラス脱毛パッド'), ('2WAY防眩サンバイザー', '2WAY防眩サンバイザー'), ('ワイド水切りワイパー', 'ワイド水切りワイパー'), ('W固定スマホ車載ホルダー', 'W固定スマホ車載ホルダー'), ('スマートノーズEMS美顔器', 'スマートノーズEMS美顔器'), ('クリアビューレインガードフィルム', 'クリアビューレインガードフィルムv2'), ('快適マジックインソール', '快適マジックインソール'), ('4-in-1マルチクリーナー', '4-in-1マルチクリーナー'), ('360°マルチクリップ車載スマホホルダー', '360°マルチクリップ車載スマホホルダー'), ('ナノガラス爪やすり', 'ナノガラス爪やすり')):
    m7_, p7_, a7_ = mult(nm_, ALLD[-7:]); m1, _, a1 = mult(nm_, [T]); m0, _, _ = mult(nm_, [ALLD[-2]]); mm, _, _ = mult(nm_, [ALLD[-3]]); m3_, _, _ = mult(nm_, ALLD[-3:])
    P(f"    {nm_}: 12/04 {mm:.4f}・12/05 {m0:.4f}・12/06 {m1:.4f}・3日 {m3_:.4f}・7日 {m7_:.4f}（利益 {p7_:+,.0f}）・7日の消化 {cons(nm_, camp, ALLD[-7:]):.1%}・12/06 の消化 {a1/bud_day(camp, T):.1%}（{a1:,.0f} ÷ {bud_day(camp, T):,}）・最後に変えた日 {LASTCHG[nm_]}")
nano_main = [x for x in ('ナノガラス脱毛パッド２',)]   # 3-B で上げるのは今の広告セット（ナノガラス脱毛パッド２・21,000）。冬テストは別に見る
P('  3-A（出して10日以内・前日 1.86 以上・通算 1.86 以上・通算の消化 95% 以上 → +4,000円まで）:')
for nm_, start, camp in (('2WAY防眩サンバイザー', '2026-11-27', '2WAY防眩サンバイザー'), ('ナノガラス爪やすり', '2026-11-29', 'ナノガラス爪やすり'), ('スライド式スティック茶こし', '2026-12-06', 'スライド式スティック茶こし'), ('伸縮ワックス洗車ブラシ', '2026-12-06', '伸縮ワックス洗車ブラシ')):
    ds = [d for d in ALLD if d >= start]; m1, p1, a1 = mult(nm_, [T]); mc, pc, ac = mult(nm_, ds); cs = A(ds, nm_) / sum(bud_day(camp, d) for d in ds)
    ok = m1 >= 1.86 and mc >= 1.86 and cs >= 0.95
    P(f"    {nm_}（{start}〜・{len(ds)}日目）: 前日 {m1:.4f}・通算 {mc:.4f}（広告費 {ac:,.0f}・利益 {pc:+,.0f}）・通算の消化 {cs:.1%} → {'上げる（+4,000円まで）' if ok else '上げない'}")
ds = [d for d in ALLD if d >= '2026-11-23']; mc, pc, ac = mult('クリアビューレインガードフィルム', ds); P(f"  クリアビューレインガードフィルム v2（2026-11-23〜・{len(ds)}日目＝3-B で見る）: 通算 {mc:.4f}（広告費 {ac:,.0f}・利益 {pc:+,.0f}）")
NM = mrows('meta_ad_1206_raw.json')
for lab, sel in (('スライド式スティック茶こし（14:50〜）', lambda r_: r_[1] == 'スライド式スティック茶こし'), ('伸縮ワックス洗車ブラシ v2（16:25〜）', lambda r_: r_[1] == '伸縮ワックス洗車ブラシv2'), ('ナノガラス脱毛パッド２冬テスト（15:13〜）', lambda r_: r_[2] == 'ナノガラス脱毛パッド２冬テスト'), ('ナノガラス脱毛パッド２（今の広告A・12/06 終日）', lambda r_: r_[2] == 'ナノガラス脱毛パッド２')):
    rr = [r_ for r_ in NM if sel(r_)]; c_, i_, k_, lp_, at_, pu_ = (sum(z(r_[j]) for r_ in rr) for j in (4, 5, 6, 7, 8, 9))
    P(f"  12/06 {lab}: 広告費 {c_:,}・表示 {i_:,}・クリック {k_}（クリック率 {k_/i_:.2%}・1人呼ぶ値段 {c_/k_:.0f}円）・LPV {lp_}・カート（Meta）{at_}・購入（Meta）{pu_}")
UC = {r_[0]: r_ for r_ in json.load(open(D0 + 'utm_content_1206_raw.json'))['rows']}
for lab, adid in (('ナノガラス脱毛パッド２冬テスト 広告A', '52591064841012'), ('ナノガラス脱毛パッド２ 広告A', '6982375685008'), ('スライド式スティック茶こし 広告A', '52591062769012'), ('伸縮ワックス洗車ブラシ v2 広告A', '52591068825012')):
    r_ = UC.get(adid); P(f"  Shopify（utm_content＝広告ID {adid}）{lab}: " + (f"{r_[1]}注文・{r_[4]}個・売上 {int(r_[2])+int(r_[3]):,}" if r_ else '注文 0'))
GB = ['2026-11-27', '2026-11-28', '2026-11-29', '2026-11-30', '2026-12-01', '2026-12-02', '2026-12-03']; GA = ['2026-12-04', '2026-12-05', T]
mg, pg, ag_ = mult('伸縮ガラスクリーナー', GB); mg1, pg1, ag1 = mult('伸縮ガラスクリーナー', GA)
P(f"  伸縮ガラスクリーナー（12/04 00:47 に 29,000→24,000）: 下げる前の7日（11/27〜12/03）倍率 {mg:.2f}・利益 {pg/7:+,.0f}/日・広告費 {ag_/7:,.0f}/日 → 下げたあとの3日（12/04〜12/06）倍率 {mg1:.2f}・利益 {pg1/3:+,.0f}/日・広告費 {ag1/3:,.0f}/日")
# ---- ⑥ アカウントのクリック1回の値段 ----
AC = [l.strip().split(',') for l in open(D0 + 'meta_acct_daily_1004_1206.txt') if l[0] != '#']; AC = [(r_[0], int(r_[1]), int(r_[2]), int(r_[4])) for r_ in AC][-14:]; assert AC[-1][0] == T
P('■ ⑥ アカウント（日別・14日）CPM｜クリック率｜クリック1回: ' + '・'.join(f'{d[5:]} {c/i_*1000:,.0f}｜{k_/i_:.2%}｜{c/k_:.0f}円' for d, c, i_, k_ in AC))
# ---- ⑦ 入口別 ----
src = {r_[0]: [int(x) for x in r_[1:]] for r_ in json.load(open(D0 + 'sess_source_1206_raw.json'))['rows']}
prev = collections.defaultdict(lambda: [0, 0, 0, 0]); nday = 0
for d in ('1129', '1130', '1201', '1202', '1203', '1204', '1205'):
    f = glob.glob(f'scripts/daily/o{d}/sess_source_{d}_raw.json')
    if not f: continue
    nday += 1
    for r_ in json.load(open(f[0]))['rows']:
        for i in range(4): prev[r_[0]][i] += int(r_[1 + i])
P(f'■ ⑦ 入口別（12/06 ↔ 11/29〜12/05 の {nday}日の平均）')
for k_ in ('social', 'direct'):
    t2 = src[k_]; pv_ = prev[k_]
    P(f"  {k_}: 来訪 {t2[0]:,}（平均 {pv_[0]/nday:,.0f}）・カート率 {t2[1]/t2[0]:.2%}（{pv_[1]/pv_[0]:.2%}）・買う率 {t2[3]/t2[0]:.2%}（{pv_[3]/pv_[0]:.2%}・この割合なら {t2[3]}件以下 {ple(t2[3], t2[0]*pv_[3]/pv_[0]):.0%}）")
M = mrows('meta_ad_1206_raw.json'); ts = sum(v[0] for v in src.values()); lk = sum(z(r_[6]) for r_ in M)
P(f"  direct の割合: 12/06 {src['direct'][0]/ts:.0%}｜{nday}日の平均 {prev['direct'][0]/sum(v[0] for v in prev.values()):.0%}｜Meta のリンククリック（12/06）{lk:,} → social の来訪 ÷ クリック {src['social'][0]/lk:.2f}・全部の来訪 ÷ クリック {ts/lk:.2f}")
# ---- ⑧ その日だけの掘り下げ ----
PUR = {}
for f_ in sorted(glob.glob('scripts/daily/o1*/ad_purchase_*.txt')):
    for l in open(f_):
        if l[0] == '#': continue
        q = l.strip().split(',')
        if len(q) == 8 and q[0][:5] == '2026-': PUR[(q[0], q[1], q[2], q[3])] = (int(q[4]), int(q[5]), int(q[6]), int(q[7]))
def asum(camp, aset, ad, days): v = [x for (d_, c_, a_, ad_), x in PUR.items() if c_ == camp and (aset is None or a_ == aset) and (ad is None or ad_ == ad) and d_ in days]; return [sum(x[i] for x in v) for i in range(4)]
P('■ ⑧-1 伸縮ガラスクリーナー 12/06（3.01・24注文＝偶然では起きにくい高さ）: 広告ごと（Meta）と、広告のリンクの印（utm_content）で数えた注文')
for lab, aset, ad, adid in (('主 広告A', '伸縮ガラスクリーナー', 'A', '52565416390412'), ('主 広告C', '伸縮ガラスクリーナー', 'C', '52590122221812'), ('sabu 広告A', '伸縮ガラスクリーナー sabu', 'A', '52574893796212')):
    x = asum('伸縮ガラスクリーナー', aset, ad, [T]); w = asum('伸縮ガラスクリーナー', aset, ad, ALLD[-8:-1]); r_ = UC.get(adid)
    P(f"  {lab}: 12/06 広告費 {x[0]:,}・クリック率 {x[2]/x[1]:.2%}・1人呼ぶ値段 {x[0]/x[2]:.0f}円・Meta 購入 {x[3]}｜前7日の平均 {w[0]/7:,.0f}/日・{w[2]/w[1]:.2%}・{w[0]/w[2]:.0f}円・{w[3]/7:.1f}件/日｜Shopify utm {r_[1] if r_ else 0}注文")
gl1 = [L1[k] for k in L1 if 'nano-fine-fiber-defogging' in k][0]; gl7 = [L7[k] for k in L7 if 'nano-fine-fiber-defogging' in k][0]
P(f"  商品ページ: 12/06 来訪 {gl1[0]}・カート {gl1[1]}（{gl1[1]/gl1[0]:.1%}）・購入 {gl1[3]}（{gl1[3]/gl1[0]:.2%}）｜7日 来訪 {gl7[0]:,}・カート {gl7[1]/gl7[0]:.1%}・購入 {gl7[3]/gl7[0]:.2%}（この割合なら見込み {gl1[0]*gl7[3]/gl7[0]:.1f}件・{gl1[3]}件以上 {1-ple(gl1[3]-1, gl1[0]*gl7[3]/gl7[0]):.1%}）")
P('■ ⑧-2 12/06 の午後に出した・足した広告の初日（Meta・12/06 は暫定）')
for lab, camp, aset, ad in (('360°マルチクリップ車載スマホホルダー 広告B', '360°マルチクリップ車載スマホホルダー', None, 'B'), ('360°マルチクリップ車載スマホホルダー 広告C（16:07〜）', '360°マルチクリップ車載スマホホルダー', None, 'C')):
    x = asum(camp, aset, ad, [T]); P(f"  {lab}: 広告費 {x[0]:,}・表示 {x[1]:,}・クリック {x[2]}（クリック率 {x[2]/x[1]:.2%}・1人呼ぶ値段 {x[0]/x[2]:.0f}円）・Meta 購入 {x[3]}")
P('■ ⑧-3 クリアビューレインガードフィルム v2（12/05 0.24・12/06 0.98＝2日続けて 1.25 未満。12/06 00:21 に 12,000→8,000 にしたので次に動かせるのは 12/09）')
RG = 'クリアビューレインガードフィルム'; RGC = 'クリアビューレインガードフィルムv2'
P('  ' + '・'.join(f"{d[5:]} 広告費 {R[RGC][d][0]:,}・クリック {R[RGC][d][2]}（クリック率 {R[RGC][d][2]/R[RGC][d][1]:.2%}・1回 {R[RGC][d][0]/R[RGC][d][2]:.0f}円）・{OB[RG].get(d,0)}注文・倍率 {mult(RG,[d])[0]:.2f}" for d in ALLD[-7:]))
for lab, days in (('7日（11/30〜12/06）', ALLD[-7:]), ('3日（12/04〜12/06）', ALLD[-3:]), ('最初の6日（11/23〜28）', [d for d in ALLD if '2026-11-23' <= d <= '2026-11-28'])):
    m_, p_, a_ = mult(RG, days); v_ = per(RGC, days[0], days[-1]); gp_ = m_ * a_; o_ = sum(OB[RG].get(d, 0) for d in days)
    P(f"  {lab}: 倍率 {m_:.2f}・利益 {p_:+,.0f}（{p_/len(days):+,.0f}/日）・{o_}注文｜1人呼ぶ値段 {v_[0]/v_[2]:.0f}円 ↔ 来た1人から残る粗利 {gp_/v_[2]:.0f}円（1.25 の線 {gp_/v_[2]/1.25:.0f}円）")
P('■ ⑧-4 快適マジックインソール v3（12/06 0.44・2注文）・スマートノーズEMS美顔器 v2（0.70・3注文）: 商品ページの段ごとは ④、広告の側は ③')
for nm_, camp in (('快適マジックインソール', '快適マジックインソール v3'), ('スマートノーズEMS美顔器', 'スマートノーズEMS美顔器v2')):
    x = R[camp][T]; v7 = per(camp, *PV); P(f"  {nm_}: 12/06 クリック {x[2]}・クリック率 {x[2]/x[1]:.2%}・1人呼ぶ値段 {x[0]/x[2]:.0f}円｜前7日 {v7[2]/v7[1]:.2%}・{v7[0]/v7[2]:.0f}円｜日ごとの倍率 " + '・'.join(f"{d[5:]} {mult(nm_,[d])[0]:.2f}" for d in ALLD[-7:]))
open(D0 + 'deep_1207.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
