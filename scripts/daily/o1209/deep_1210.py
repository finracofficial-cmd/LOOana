# -*- coding: utf-8 -*-
"""12/10 定例の深掘り（12/09 水 の実績・広告費は 12/10 00時台の暫定）。ユーザー「昨日の分析とうちて」
① 12/09 の利益を、前7日（12/02〜12/08）の平均との差（倍率の分・量の分）に分ける。差の大きい商品も並べる
①-2 なぜ: 倍率 ＝ 1注文の粗利 × 注文÷クリック ÷ クリック1回の値段（＝CPM ÷ クリック率）。12/09 を 前7日・1週前の同じ曜日（12/02）・2週前（11/25）・前30日と比べる
② 消化（広告費 ÷ その日の最終日予算の合計）を日ごとに並べる
③ 同じキャンペーンの中での CPM・クリック率・クリック1回の値段: 11/18〜24 → 11/25〜27 → 11/28〜30 → 12/01〜03 → 12/04〜08 → 12/09・同じ曜日（11/25・12/02）・12/09 の時間帯別
③-2 12/09 00時台に予算を上げた2本・下げた1本 ↔ 変えていない商品: 広告費・表示・クリック・注文・倍率（12/09 ↔ 前7日の1日平均）
④ 広告を出している全商品の商品ページの段ごとの数: 12/09 ↔ 12/02〜12/08
⑤ 予算の基準の当てはめに要る数字: 4-2（00時台に上げた W固定スマホ車載ホルダー・4-in-1マルチクリーナー）・基準2・3-A・3-B・基準5（2日目の確認）
⑥ アカウントのクリック1回の値段（日別）
⑦ 入口別（social／direct）の来訪と買う率: 12/09 ↔ 12/02〜12/08
⑧ その日だけの掘り下げ: ナノガラス脱毛パッドと伸縮ガラスクリーナーの 12/09（商品ページの段）・ナノガラス脱毛パッド２冬テストの途中経過・姿勢サポートチェア／壁掛けディスペンサー v3 の2日目・車用フロントガラス凍結防止カバーの1日目・360°マルチクリップ車載スマホホルダー 広告B／C
入力: w1209.py（CSV）・budget-snapshots.csv・ad_level_1026_1209.txt・meta_ad_1208_raw.json・meta_ad_1209_raw.json・../o1207/meta_ad_1206_raw.json・hourly_1209_raw.txt・lp_1209_raw.json・lp_1202_1208_raw.json・
      meta_acct_daily_1004_1209.txt・sess_daily_1004_1209.json・sess_source_1209_raw.json・../o12xx/sess_source_*_raw.json・../o11xx〜o1209/orders_by_product_*.txt・data/daily/daily_order_bands.csv・utm_content_*_1209_raw.json"""
import io, contextlib, json, os, csv, math, collections, datetime, glob
D0 = os.path.dirname(os.path.abspath(__file__)) + '/'; os.chdir(D0 + '../../..')
g = {}
with contextlib.redirect_stdout(io.StringIO()): exec(open('scripts/daily/w1209.py').read(), g)
A, ALLD, agg, WIN, ACCT = g['A'], g['ALLD'], g['agg'], g['WIN'], g['ACCT']
out = []
def P(s=''): print(s); out.append(s)
T = '2026-12-09'; PV = ('2026-12-02', '2026-12-08')
def tot(days):
    k = 'x' + days[0] + days[-1]; WIN[k] = days; N, DC, Q, K = agg(days, k); return sum(N.values()), sum(K.values()), ACCT(days), N, K
ple = lambda k, l: sum(math.exp(-l + i * math.log(l) - math.lgamma(i + 1)) for i in range(k + 1)) if l > 0 else 1.0
bino = lambda k_, n_, p_: sum(math.comb(n_, i) * p_ ** i * (1 - p_) ** (n_ - i) for i in range(k_ + 1))
z = lambda x: 0 if x in ('null', '') else int(x)
def mrows(f): return [l.strip().split(',') for l in json.load(open(D0 + f))['data']['data'].split('\n')[1:] if l.strip()]
# ---- ① ----
s, k, a, N, K = tot([T]); p = s - k - a; D7p = ALLD[-8:-1]; assert (D7p[0], D7p[-1]) == PV; s7, k7, a7, N7, K7 = tot(D7p); m7 = (s7 - k7) / a7; m = (s - k) / a
P(f"■ ① 12/09 の利益 {p:,.0f}（倍率 {m:.2f}・広告費 {a:,.0f}・暫定）↔ 前の7日（12/02〜12/08）の平均 {(s7-k7-a7)/7:,.0f}/日（倍率 {m7:.2f}・広告費 {a7/7:,.0f}/日）")
P(f"  差 {p-(s7-k7-a7)/7:+,.0f} ＝ 倍率の分 {(m-m7)*a:+,.0f} ＋ 量の分 {(m7-1)*(a-a7/7):+,.0f}")
mv = []
for n in set(N) | set(N7) | {x for x in g['MAP'] if A([T], x) or A(D7p, x)}:
    gp = N.get(n, 0) - K.get(n, 0); ad = A([T], n); gp7 = N7.get(n, 0) - K7.get(n, 0); ad7 = A(D7p, n); mv.append((gp - ad - (gp7 - ad7) / 7, n, gp, ad, gp7, ad7))
P('  前7日の平均との差が大きい商品（±8,000円以上）:')
for dlt, n, gp, ad, gp7, ad7 in sorted(mv):
    if abs(dlt) >= 8000: P(f"    {n}: 利益 {gp-ad:+,.0f}（倍率 {gp/ad if ad else 0:.2f}・広告費 {ad:,.0f}）↔ 前7日の平均 {(gp7-ad7)/7:+,.0f}/日（{gp7/ad7 if ad7 else 0:.2f}・{ad7/7:,.0f}）＝ {dlt:+,.0f}")
# ---- ①-2 なぜ ----
MA = {}
for l in open(D0 + 'meta_acct_daily_1004_1209.txt'):
    if l[0] != '#': q = l.strip().split(','); MA[q[0]] = [int(x) for x in q[1:]]   # cost, imp, reach, clicks, lpv, atc, purchase
OR = {r_['date']: int(r_['orders']) for r_ in csv.DictReader(open('data/daily/daily_order_bands.csv'))}
SE = {r_[0]: [int(x) for x in r_[1:]] for r_ in json.load(open(D0 + 'sess_daily_1004_1209.json'))['rows']}
def parts(days):
    s_, k_, a_, _, _ = tot(days); o = sum(OR[d] for d in days); c = sum(MA[d][3] for d in days); i_ = sum(MA[d][1] for d in days); v = sum(SE[d][0] for d in days)
    return dict(m=(s_ - k_) / a_, gpo=(s_ - k_) / o, opc=o / c, cpc=a_ / c, cpm=a_ / i_ * 1000, ctr=c / i_, o=o, c=c, a=a_, gp=s_ - k_, vpc=v / c, cvr=o / v, v=v, n=len(days))
t_ = parts([T])
P('■ ①-2 なぜ: 倍率 ＝ 1注文の粗利 × 注文÷クリック ÷ クリック1回の値段（クリック1回の値段 ＝ CPM ÷ クリック率）。アカウント全体・Meta のリンククリック')
P(f"  12/09: 倍率 {t_['m']:.2f} ＝ 1注文の粗利 {t_['gpo']:,.0f}円 × 注文÷クリック {t_['opc']:.2%}（{t_['o']}件÷{t_['c']:,}）÷ クリック1回 {t_['cpc']:.0f}円（CPM {t_['cpm']:,.0f}・クリック率 {t_['ctr']:.2%}）｜来訪÷クリック {t_['vpc']:.2f}・注文÷来訪 {t_['cvr']:.2%}")
for lab, days in (('前7日（12/02〜12/08）', D7p), ('1週前の同じ曜日（12/02 水）', ['2026-12-02']), ('2週前の同じ曜日（11/25 水）', ['2026-11-25']), ('前30日（11/09〜12/08）', ALLD[-31:-1])):
    b_ = parts(days)
    P(f"  ↔ {lab}: 倍率 {b_['m']:.2f}・1注文の粗利 {b_['gpo']:,.0f}・注文÷クリック {b_['opc']:.2%}・クリック1回 {b_['cpc']:.0f}円（CPM {b_['cpm']:,.0f}・クリック率 {b_['ctr']:.2%}）・来訪÷クリック {b_['vpc']:.2f}・注文÷来訪 {b_['cvr']:.2%}")
    P(f"      12/09 ÷ これ: 倍率 ×{t_['m']/b_['m']:.2f} ＝ 1注文の粗利 ×{t_['gpo']/b_['gpo']:.2f} × 注文÷クリック ×{t_['opc']/b_['opc']:.2f} ÷ クリック1回 ×{t_['cpc']/b_['cpc']:.2f}（CPM ×{t_['cpm']/b_['cpm']:.2f}・クリック率 ×{t_['ctr']/b_['ctr']:.2f}）")
    if lab.startswith('前7日'):
        e = t_['c'] * b_['opc']; P(f"      12/09 のクリック {t_['c']:,} × 前7日の 注文÷クリック ＝ 見込み {e:.1f}件 → 実際 {t_['o']}件（{t_['o']}件以下 {ple(t_['o'], e):.0%}）")
        c2 = t_['a'] / b_['cpc']; P(f"      同じ広告費 {t_['a']:,.0f} を前7日のクリック1回の値段（{b_['cpc']:.0f}円）で買えていたら クリック {c2:,.0f}（実際 {t_['c']:,}）→ 同じ買われ方（12/09 の 注文÷クリック・1注文の粗利）で 粗利 {c2*t_['opc']*t_['gpo']:,.0f}・利益 {c2*t_['opc']*t_['gpo']-t_['a']:,.0f}・倍率 {c2*t_['opc']*t_['gpo']/t_['a']:.2f}（実際 利益 {t_['gp']-t_['a']:,.0f}・{t_['m']:.2f}）")
        e2 = t_['a'] * b_['o'] / b_['a']; P(f"      広告費から見込む注文（前7日の 注文÷広告費）: {e2:.1f}件 → {t_['o']}件（{t_['o']}件以下 {ple(t_['o'], e2):.1%}）")
P('  日ごと（直近7日）: ' + '・'.join(f"{d[5:]} 倍率 {parts([d])['m']:.2f}｜クリック1回 {parts([d])['cpc']:.0f}円｜注文÷クリック {parts([d])['opc']:.2%}" for d in ALLD[-7:]))
b30 = parts(ALLD[-31:-1]); P(f"  12/09 のクリック1回（{t_['cpc']:.0f}円）のまま、前30日の買われ方（1注文の粗利 {b30['gpo']:,.0f}円・注文÷クリック {b30['opc']:.2%}）だったら 倍率 {b30['gpo']*b30['opc']/t_['cpc']:.2f}（実際 {t_['m']:.2f}）")
cpcs = sorted((MA[d][0] / MA[d][3], d) for d in ALLD[-30:]); ctrs = sorted((MA[d][3] / MA[d][1], d) for d in ALLD[-30:]); cpms = sorted((MA[d][0] / MA[d][1] * 1000, d) for d in ALLD[-30:])
P(f"  30日（11/09〜12/09）の中での 12/09 の位置: クリック1回 {t_['cpc']:.0f}円は高いほうから {[d for _, d in cpcs[::-1]].index(T)+1}番目・クリック率 {t_['ctr']:.2%} は低いほうから {[d for _, d in ctrs].index(T)+1}番目・CPM {t_['cpm']:,.0f} は高いほうから {[d for _, d in cpms[::-1]].index(T)+1}番目")
# ---- ② 消化 ----
SN = collections.defaultdict(dict)
for r in csv.DictReader(open('data/budget-snapshots.csv')): SN[r['snapshot_date']][(r['campaign'], r['adset'])] = int(r['daily_budget'])
nxt = lambda d: (datetime.date.fromisoformat(d) + datetime.timedelta(1)).isoformat()
P('■ ② 消化（その日の広告費 ÷ 翌日 00時台の記録の日予算の合計。途中で出した・止めた商品がある日はずれる）')
line = []
for d in ALLD[-14:]:
    b = sum(SN[nxt(d)].values()) if nxt(d) in SN else 0; line.append(f"{d[5:]}（{g['wd'](d)}）{ACCT([d])/b:.0%}" if b else f"{d[5:]} —")
P('  ' + '・'.join(line))
b28 = sum(SN['2026-12-10'].values()); P(f"  12/09: {a:,.0f} ÷ {b28:,} ＝ {a/b28:.1%}（広告費は 12/10 00時台の暫定。12/10 の記録には 11:45 に出した車用フロントガラス凍結防止カバー〔8,000〕が入る）")
NMx = mrows('meta_ad_1209_raw.json'); ad_new = sum(z(r_[4]) for r_ in NMx if r_[1] in ('車用フロントガラス凍結防止カバー',))
b00 = 186000   # 12/09 00時台の変更のあとの合計（ic1209/moves/record_moves_1209.txt・budget-snapshots 2026-12-09＋a）
P(f"  昼に出した1本（{ad_new:,}円）を除き、00時台のあとの予算 {b00:,} で割ると {a-ad_new:,.0f} ÷ {b00:,} ＝ {(a-ad_new)/b00:.1%}（月曜〜土曜はふだん 97〜102%）")
# ---- ③ 同じキャンペーンの中 ----
R = collections.defaultdict(lambda: collections.defaultdict(lambda: [0, 0, 0]))
for l in open(D0 + 'ad_level_1026_1209.txt'):
    if l[0] == '#': continue
    d, c, a_, ad, cost, imp, clk = l.strip().split(','); x = R[c][d]; x[0] += int(cost); x[1] += int(imp); x[2] += int(clk)
PER = (('11/18〜24', '2026-11-18', '2026-11-24'), ('11/25〜27', '2026-11-25', '2026-11-27'), ('11/28〜30', '2026-11-28', '2026-11-30'), ('12/01〜03', '2026-12-01', '2026-12-03'), ('12/04〜08', '2026-12-04', '2026-12-08'), ('12/09', T, T))
NP = len(PER)
def per(c, lo, hi): v = [x for d, x in R[c].items() if lo <= d <= hi]; return [sum(x[i] for x in v) for i in range(3)]
P('■ ③ 同じキャンペーンの中: CPM｜クリック率｜クリック1回の値段（' + ' → '.join(p_[0] for p_ in PER) + '）')
agg4 = [[0, 0, 0] for _ in PER]
for c in sorted(R, key=lambda c: -R[c].get(T, [0])[0]):
    v = [per(c, lo, hi) for _, lo, hi in PER]
    if v[-1][0] < 1000: continue
    if v[0][1] < 5000 or v[1][1] < 2000 or v[2][1] < 500 or min(x[1] for x in v[3:]) < 300: P(f"  {c}: （前の配信が少ない）→ 12/09 CPM {v[-1][0]/v[-1][1]*1000:,.0f}・クリック率 {v[-1][2]/v[-1][1]:.2%}・クリック1回 {v[-1][0]/max(1,v[-1][2]):.0f}円"); continue
    w = v[-1][1]
    for i in range(NP): agg4[i][0] += v[i][0] / v[i][1] * w; agg4[i][2] += v[i][2] / v[i][1] * w; agg4[i][1] += w   # どの時期も「12/09 の表示の割合」で重みをつける（顔ぶれの違いを除く）
    P(f"  {c}: CPM " + ' → '.join(f"{x[0]/x[1]*1000:,.0f}" for x in v) + '｜クリック率 ' + ' → '.join(f"{x[2]/x[1]:.2%}" for x in v) + '｜クリック1回 ' + ' → '.join(f"{x[0]/max(1,x[2]):.0f}" for x in v) + f"円（12/09 は 11/18〜24 の {(v[-1][0]/v[-1][2])/(v[0][0]/v[0][2])-1:+.0%}）")
P('  上の合計（12/09 の表示の割合でそろえた）: CPM ' + ' → '.join(f"{x[0]/x[1]*1000:,.0f}" for x in agg4) + '｜クリック率 ' + ' → '.join(f"{x[2]/x[1]:.2%}" for x in agg4) + '｜クリック1回 ' + ' → '.join(f"{x[0]/x[2]:.0f}" for x in agg4) + f"円（12/09 は 11/18〜24 の CPM {agg4[-1][0]/agg4[0][0]-1:+.0%}・クリック率 {(agg4[-1][2]/agg4[-1][1])/(agg4[0][2]/agg4[0][1])-1:+.0%}・クリック1回 {(agg4[-1][0]/agg4[-1][2])/(agg4[0][0]/agg4[0][2])-1:+.0%}）")
# 同じ曜日（水）どうし: 12/09 ↔ 12/02 ↔ 11/25。3日とも配信があったキャンペーンだけ・12/09 の表示の割合でそろえる
WK = ('2026-11-25', '2026-12-02', T); ag = [[0, 0, 0] for _ in WK]; used = []
for c in R:
    v = [R[c].get(d, [0, 0, 0]) for d in WK]
    if min(x[1] for x in v) < 300 or v[-1][0] < 1000: continue
    used.append(c); w = v[-1][1]
    for i in range(3): ag[i][0] += v[i][0] / v[i][1] * w; ag[i][2] += v[i][2] / v[i][1] * w; ag[i][1] += w
P(f"  同じ曜日（水）どうし・{len(used)}キャンペーン（{'・'.join(used)}）: " + ' → '.join(f"{d[5:]} CPM {x[0]/x[1]*1000:,.0f}・クリック率 {x[2]/x[1]:.2%}・クリック1回 {x[0]/x[2]:.0f}円" for d, x in zip(WK, ag)))
P(f"    12/09 ÷ 12/02: CPM ×{ag[2][0]/ag[1][0]:.2f}・クリック率 ×{ag[2][2]/ag[1][2]:.2f}・クリック1回 ×{(ag[2][0]/ag[2][2])/(ag[1][0]/ag[1][2]):.2f} ／ 12/09 ÷ 11/25: CPM ×{ag[2][0]/ag[0][0]:.2f}・クリック率 ×{ag[2][2]/ag[0][2]:.2f}・クリック1回 ×{(ag[2][0]/ag[2][2])/(ag[0][0]/ag[0][2]):.2f}")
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
P(f"    その前の27日（11/12〜12/08）の中で: 12/09 のクリック率 ×{tw[1]:.2f} より低い日 {sum(1 for x in r_ctr if x < tw[1])}/27・CPM ×{tw[0]:.2f} より高い日 {sum(1 for x in r_cpm if x > tw[0])}/27・クリック1回 ×{tw[2]:.2f} より高い日 {sum(1 for x in r_cpc if x > tw[2])}/27")
MH = {}
for l in open(D0 + 'hourly_1209_raw.txt'):
    if l.startswith('MH,'): _, h, c_, i_, lpv, atc, pu, lk_ = l.strip().split(','); MH[int(h)] = (int(c_), int(i_), int(lk_))
for lab, hs in (('0〜10時台', range(0, 11)), ('11〜16時台', range(11, 17)), ('17〜23時台', range(17, 24))):
    c_, i_, k_ = (sum(MH[h][j] for h in hs) for j in range(3)); P(f"    12/09 の {lab}: 広告費 {c_:,}・CPM {c_/i_*1000:,.0f}・クリック率 {k_/i_:.2%}・クリック1回 {c_/k_:.0f}円")
# ---- ③-2 予算を動かした商品 ↔ 動かしていない商品 ----
OB = collections.defaultdict(dict)   # 商品名 → 日 → 注文数
for f in sorted(glob.glob('scripts/daily/o1*/orders_by_product_*.txt')):
    for l in open(f):
        if l[0] == '#': continue
        q = l.strip().split(',')
        if len(q) >= 3 and q[0][:5] == '2026-' and q[2].isdigit(): OB[q[1]][q[0]] = int(q[2])   # 後の日のファイルで上書き（同じ日は同じ値）
for d_ in ALLD[-8:]: assert any(d_ in v for v in OB.values()), ('注文数のファイルがない日', d_)
GRP = (('12/09 00:18 に上げた2本（W固定スマホ車載ホルダー 主・-sab 7,000→8,000・4-in-1マルチクリーナー 15,000→18,000）', (('W固定スマホ車載ホルダー', 'W固定スマホ車載ホルダー'), ('4-in-1マルチクリーナー', '4-in-1マルチクリーナー'))),
       ('12/09 00:19 に下げた1本（2WAY防眩サンバイザー 20,000→16,000）', (('2WAY防眩サンバイザー', '2WAY防眩サンバイザー'),)),
       ('12/09 に予算を変えていない8本', (('伸縮ガラスクリーナー', '伸縮ガラスクリーナー'), ('ナノガラス脱毛パッド', 'ナノガラス脱毛パッド'), ('スマートノーズEMS美顔器', 'スマートノーズEMS美顔器v2'), ('ワイド水切りワイパー', 'ワイド水切りワイパー'), ('快適マジックインソール', '快適マジックインソール v3'), ('クリアビューレインガードフィルム', 'クリアビューレインガードフィルムv2'), ('ナノガラス爪やすり', 'ナノガラス爪やすり'), ('360°マルチクリップ車載スマホホルダー', '360°マルチクリップ車載スマホホルダー'))))
P('■ ③-2 12/09 に予算を動かした商品 ↔ 動かしていない商品（12/09 ↔ 前7日 12/02〜12/08 の1日平均。注文は Shopify・クリックは Meta）')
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
# ---- ④ 商品ページの段ごと（広告を出している全商品）: 12/09 ↔ 12/02〜12/08 ----
L1 = {r_[0]: [int(x) for x in r_[1:]] for r_ in json.load(open(D0 + 'lp_1209_raw.json'))['rows']}; L7 = {r_[0]: [int(x) for x in r_[1:]] for r_ in json.load(open(D0 + 'lp_1202_1208_raw.json'))['rows']}
P('■ ④ 商品ページに着いた来訪の段ごと（Shopify・その商品ページから入った来訪）: 12/09 ↔ 12/02〜12/08 の7日')
LPS = (('伸縮ガラスクリーナー', '伸縮ガラスクリーナー', 'nano-fine-fiber-defogging-and-windproof-window-cleaning-brush'), ('ナノガラス脱毛パッド', 'ナノガラス脱毛パッド', 'washable-reusable-fuzz-remover'), ('2WAY防眩サンバイザー', '2WAY防眩サンバイザー', 'car-day-and-night-sun-goggles'),
       ('ワイド水切りワイパー', 'ワイド水切りワイパー', 'soft-silicone-car-squeegee'), ('W固定スマホ車載ホルダー', 'W固定スマホ車載ホルダー', 'vacuum-adsorption-car-mobile-phone'), ('スマートノーズEMS美顔器 v2', 'スマートノーズEMS美顔器v2', 'high-end-nose-massager-white'),
       ('快適マジックインソール v3', '快適マジックインソール v3', 'soft-super-sports-shock-absorption'), ('クリアビューレインガードフィルム v2', 'クリアビューレインガードフィルムv2', 'waterproof-film-for-car-rearview-mirror'), ('4-in-1マルチクリーナー', '4-in-1マルチクリーナー', 'portable-small-wireless-mini-dust-blower'),
       ('360°マルチクリップ車載スマホホルダー', '360°マルチクリップ車載スマホホルダー', 'car-phone-holder-in-car-dashboard'), ('ナノガラス爪やすり', 'ナノガラス爪やすり', 'crystal-combination-glass-nail-file'), ('姿勢サポートチェア', '姿勢サポートチェア', 'student-children-cushion-chair-waist-support'), ('壁掛けディスペンサー v3', 'ディスペンサーv3', 'hotel-toilet-wall-mounted-soap-dispenser'), ('車用フロントガラス凍結防止カバー', '車用フロントガラス凍結防止カバー', 'magnetic-anti-frost-and-anti-freeze'))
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
# ---- ⑤ 予算の基準に要る数字 ----
def mult(n, days):
    _, _, _, Nn, Kn = tot(days); a_ = A(days, n); return ((Nn.get(n, 0) - Kn.get(n, 0)) / a_ if a_ else None), Nn.get(n, 0) - Kn.get(n, 0) - a_, a_
def bud_day(camp, d): return sum(v for (c, a_), v in SN[nxt(d)].items() if c == camp)   # その日の最終の日予算（翌日の記録）
def cons(n, camp, days): return A(days, n) / sum(bud_day(camp, d) for d in days)
P('■ ⑤ 予算の基準に要る数字（倍率は小数4桁まで・12/09 の広告費は暫定・消化は 広告費 ÷ その日の最終日予算）')
mw, pw, aw = mult('W固定スマホ車載ホルダー', [T]); m4, p4, a4 = mult('4-in-1マルチクリーナー', [T])
P(f"  4-2（12/09 00:18 に上げた2本・最初の終日は 12/09）: W固定スマホ車載ホルダー（主・-sab 7,000→8,000）12/09 {mw:.4f} → {'1.25 以下＝戻す（7,000 ずつ）' if mw <= 1.25 else '通過'}／4-in-1マルチクリーナー（15,000→18,000）12/09 {m4:.4f} → {'1.25 以下＝戻す（15,000）' if m4 <= 1.25 else '通過'}")
P('  基準2（2日続けて 1.25 未満 → −20%）・3-B（7日 1.5 以上・7日の消化 95% 以上 → +20%）に使う数字（次に動かせる日＝最後に変えた日の3日後）:')
LASTCHG = {'伸縮ガラスクリーナー': ('12/08 19:59', '12/11'), 'ナノガラス脱毛パッド': ('12/08 00時台（冬テストは 12/06 に足した別の広告セット）', '12/11'), '2WAY防眩サンバイザー': ('12/09 00:19', '12/12'), 'ワイド水切りワイパー': ('12/08 00時台', '12/11'),
           'W固定スマホ車載ホルダー': ('12/09 00:18', '12/12'), 'スマートノーズEMS美顔器': ('12/07 10時台', '12/10'), '4-in-1マルチクリーナー': ('12/09 00:18', '12/12（4-2 の戻しは待たない）'), '快適マジックインソール': ('12/08 00時台', '12/11'),
           'クリアビューレインガードフィルム': ('12/06 00時台', '12/09'), 'ナノガラス爪やすり': ('12/08 00時台', '12/11'), '360°マルチクリップ車載スマホホルダー': ('12/04 00時台', '12/07')}
for nm_, camp in (('伸縮ガラスクリーナー', '伸縮ガラスクリーナー'), ('ナノガラス脱毛パッド', 'ナノガラス脱毛パッド'), ('2WAY防眩サンバイザー', '2WAY防眩サンバイザー'), ('ワイド水切りワイパー', 'ワイド水切りワイパー'), ('W固定スマホ車載ホルダー', 'W固定スマホ車載ホルダー'), ('スマートノーズEMS美顔器', 'スマートノーズEMS美顔器'), ('4-in-1マルチクリーナー', '4-in-1マルチクリーナー'), ('快適マジックインソール', '快適マジックインソール'), ('クリアビューレインガードフィルム', 'クリアビューレインガードフィルムv2'), ('ナノガラス爪やすり', 'ナノガラス爪やすり'), ('360°マルチクリップ車載スマホホルダー', '360°マルチクリップ車載スマホホルダー')):
    m7_, p7_, a7_ = mult(nm_, ALLD[-7:]); m1, _, a1 = mult(nm_, [T]); m0, _, _ = mult(nm_, [ALLD[-2]]); mm, _, _ = mult(nm_, [ALLD[-3]]); m3_, _, _ = mult(nm_, ALLD[-3:])
    lc, nx = LASTCHG[nm_]
    P(f"    {nm_}: {ALLD[-3][5:]} {mm:.4f}・{ALLD[-2][5:]} {m0:.4f}・12/09 {m1:.4f}{'（★2日続けて 1.25 未満）' if m0 < 1.25 and m1 < 1.25 else ''}・3日 {m3_:.4f}・7日 {m7_:.4f}（利益 {p7_:+,.0f}）・7日の消化 {cons(nm_, camp, ALLD[-7:]):.1%}・12/09 の消化 {a1/bud_day(camp, T):.1%}（{a1:,.0f} ÷ {bud_day(camp, T):,}）・最後に変えた日 {lc}・次に動かせる日 {nx}")
P('  3-A（出して10日以内・前日 1.86 以上・通算 1.86 以上・通算の消化 95% 以上 → +4,000円まで）:')
for nm_, start, camp in (('姿勢サポートチェア', '2026-12-08', '姿勢サポートチェア'), ('壁掛けディスペンサー', '2026-12-08', '壁掛けディスペンサー'), ('車用フロントガラス凍結防止カバー', '2026-12-09', '車用フロントガラス凍結防止カバー')):
    ds = [d for d in ALLD if d >= start]; m1, p1, a1 = mult(nm_, [T]); mc, pc, ac = mult(nm_, ds); cs = A(ds, nm_) / sum(bud_day(camp, d) for d in ds)
    ok = m1 >= 1.86 and mc >= 1.86 and cs >= 0.95
    P(f"    {nm_}（{start}〜・{len(ds)}日目）: 前日 {m1:.4f}・通算 {mc:.4f}（広告費 {ac:,.0f}・利益 {pc:+,.0f}）・通算の消化 {cs:.1%} → {'上げる（+4,000円まで）' if ok else '上げない'}")
P('    ※ 姿勢サポートチェアは 12/08 15:09 再開・壁掛けディスペンサー v3 は 12/08 18:58 出稿・車用フロントガラス凍結防止カバーは 12/09 11:45 出稿＝最初の日は1日の途中から（通算の消化は低く出る）')
for nm_, start in (('2WAY防眩サンバイザー', '2026-11-27'), ('ナノガラス爪やすり', '2026-11-29')):
    ds = [d for d in ALLD if d >= start]; mc, pc, ac = mult(nm_, ds); P(f"  {nm_}（{start}〜・{len(ds)}日目＝3-B で見る）: 通算 {mc:.4f}（広告費 {ac:,.0f}・利益 {pc:+,.0f}）")
UC = {r_[0]: r_ for r_ in json.load(open(D0 + 'utm_content_1209_raw.json'))['rows']}
UCN = {r_[0]: r_ for r_ in json.load(open(D0 + 'utm_content_nano_1209_raw.json'))['rows']}
# ---- ⑥ アカウントのクリック1回の値段 ----
AC = [l.strip().split(',') for l in open(D0 + 'meta_acct_daily_1004_1209.txt') if l[0] != '#']; AC = [(r_[0], int(r_[1]), int(r_[2]), int(r_[4])) for r_ in AC][-14:]; assert AC[-1][0] == T
P('■ ⑥ アカウント（日別・14日）CPM｜クリック率｜クリック1回: ' + '・'.join(f'{d[5:]} {c/i_*1000:,.0f}｜{k_/i_:.2%}｜{c/k_:.0f}円' for d, c, i_, k_ in AC))
# ---- ⑦ 入口別 ----
src = {r_[0]: [int(x) for x in r_[1:]] for r_ in json.load(open(D0 + 'sess_source_1209_raw.json'))['rows']}
prev = collections.defaultdict(lambda: [0, 0, 0, 0]); nday = 0
for d in ('1202', '1203', '1204', '1205', '1206', '1207', '1208'):
    f = glob.glob(f'scripts/daily/o{d}/sess_source_{d}_raw.json')
    if not f: continue
    nday += 1
    for r_ in json.load(open(f[0]))['rows']:
        for i in range(4): prev[r_[0]][i] += int(r_[1 + i])
P(f'■ ⑦ 入口別（12/09 ↔ 12/02〜12/08 のうちファイルのある {nday}日の平均）')
for k_ in ('social', 'direct'):
    t2 = src[k_]; pv_ = prev[k_]
    P(f"  {k_}: 来訪 {t2[0]:,}（平均 {pv_[0]/nday:,.0f}）・カート率 {t2[1]/t2[0]:.2%}（{pv_[1]/pv_[0]:.2%}）・買う率 {t2[3]/t2[0]:.2%}（{pv_[3]/pv_[0]:.2%}・この割合なら {t2[3]}件以下 {ple(t2[3], t2[0]*pv_[3]/pv_[0]):.0%}）")
M = mrows('meta_ad_1209_raw.json'); ts = sum(v[0] for v in src.values()); lk = sum(z(r_[6]) for r_ in M)
P(f"  direct の割合: 12/09 {src['direct'][0]/ts:.0%}｜{nday}日の平均 {prev['direct'][0]/sum(v[0] for v in prev.values()):.0%}｜Meta のリンククリック（12/09）{lk:,} → social の来訪 ÷ クリック {src['social'][0]/lk:.2f}・全部の来訪 ÷ クリック {ts/lk:.2f}")
# ---- ⑧ その日だけの掘り下げ ----
NM = mrows('meta_ad_1209_raw.json'); NM8 = mrows('meta_ad_1208_raw.json'); NM7 = mrows('../o1208/meta_ad_1207_raw.json'); NM6 = mrows('../o1207/meta_ad_1206_raw.json')
def msum(rows_, sel): rr = [r_ for r_ in rows_ if sel(r_)]; return [sum(z(r_[j]) for r_ in rr) for j in (4, 5, 6, 7, 8, 9)]
L8 = {r_[0]: [int(x) for x in r_[1:]] for r_ in json.load(open('scripts/daily/o1208/lp_1208_raw.json'))['rows']}
L0107 = {r_[0]: [int(x) for x in r_[1:]] for r_ in json.load(open('scripts/daily/o1208/lp_1201_1207_raw.json'))['rows']}
P('■ ⑧-1 ナノガラス脱毛パッド・伸縮ガラスクリーナーの 12/09（商品ページから入った来訪の段ごと。Shopify）')
for nm_, hd, camp in (('ナノガラス脱毛パッド', 'washable-reusable-fuzz-remover', 'ナノガラス脱毛パッド'), ('伸縮ガラスクリーナー', 'nano-fine-fiber-defogging-and-windproof-window-cleaning-brush', '伸縮ガラスクリーナー')):
    k_ = [k for k in L1 if hd in k][0]; a1 = L1[k_]; a8 = L8[[k for k in L8 if hd in k][0]]; b7 = L0107[[k for k in L0107 if hd in k][0]]
    P(f"  {nm_}: 12/09 来訪 {a1[0]}・カート {a1[1]}（{a1[1]/a1[0]:.1%}）・決済画面 {a1[2]}・購入 {a1[3]}（購入÷決済画面 {a1[3]/a1[2]:.0%}）｜12/08 来訪 {a8[0]}・カート {a8[1]}（{a8[1]/a8[0]:.1%}）・決済画面 {a8[2]}・購入 {a8[3]}（{a8[3]/a8[2]:.0%}）｜12/01〜12/07 来訪 {b7[0]}・カート {b7[1]}（{b7[1]/b7[0]:.1%}）・決済画面 {b7[2]}・購入 {b7[3]}（{b7[3]/b7[2]:.0%}）")
    pc, pk = b7[1] / b7[0], b7[3] / b7[2]
    P(f"    12/09 の カート {a1[1]}以下（12/01〜07 の割合なら見込み {a1[0]*pc:.1f}）{bino(a1[1], a1[0], pc):.1%}・購入÷決済画面 {a1[3]}/{a1[2]} 以下 {bino(a1[3], a1[2], pk):.1%}｜12/08＋12/09 の カート {a1[1]+a8[1]}/{a1[0]+a8[0]} 以下 {bino(a1[1]+a8[1], a1[0]+a8[0], pc):.2%}・購入÷決済画面 {a1[3]+a8[3]}/{a1[2]+a8[2]} 以下 {bino(a1[3]+a8[3], a1[2]+a8[2], pk):.1%}")
    for dl, M_ in (('12/08', NM8), ('12/09', NM)):
        c_, i_, k2, lp_, at_, pu_ = msum(M_, lambda r_: r_[1] == camp); P(f"    Meta {dl}: 広告費 {c_:,}・クリック {k2}（クリック率 {k2/i_:.2%}・1人呼ぶ値段 {c_/k2:.0f}円）・LPV {lp_}・カート {at_}・購入 {pu_}")
P('■ ⑧-2 ナノガラス脱毛パッド２冬テストの途中経過（7日の判定は 12/13 朝）: Meta と Shopify（utm_content＝広告ID）')
WT = lambda r_: r_[2] == 'ナノガラス脱毛パッド２冬テスト'; NA = lambda r_: r_[2] == 'ナノガラス脱毛パッド２'
wt = [sum(x) for x in zip(*(msum(M_, WT) for M_ in (NM6, NM7, NM8, NM)))]; na = [sum(x) for x in zip(*(msum(M_, NA) for M_ in (NM6, NM7, NM8, NM)))]
for lab, v, adid in (('冬テスト 広告A（12/06 15:28〜）', wt, '52591064841012'), ('今の広告A（ナノガラス脱毛パッド２）', na, '6982375685008')):
    r_ = UCN.get(adid); o_, gs, dc, q_ = int(r_[1]), int(r_[2]), int(r_[3]), int(r_[4]); s_ = gs + dc; k_ = q_ * 750   # 原価は白緑 757・黒桃 740 の間（色の内訳は utm では取れないので 750 で置く＝おおよそ）
    P(f"  {lab}: 12/06〜12/09 広告費 {v[0]:,}・表示 {v[1]:,}・クリック {v[2]}（クリック率 {v[2]/v[1]:.2%}）・1人呼ぶ値段 {v[0]/v[2]:.0f}円・カート（Meta）{v[4]}・購入（Meta）{v[5]}｜Shopify utm {o_}注文・{q_}個・売上 {s_:,}｜注文÷クリック {o_/v[2]:.2%}・来た1人から残る粗利 約{(s_-k_)/v[2]:.0f}円・倍率 約{(s_-k_)/v[0]:.2f}・利益 約{s_-k_-v[0]:+,.0f}")
for dl, M_ in (('12/06', NM6), ('12/07', NM7), ('12/08', NM8), ('12/09', NM)):
    a_, b_ = msum(M_, WT), msum(M_, NA); P(f"    {dl}: 冬テスト 広告費 {a_[0]:,}・クリック {a_[2]}・1人 {a_[0]/max(1,a_[2]):.0f}円・購入（Meta）{a_[5]} ／ 今の広告A 広告費 {b_[0]:,}・クリック {b_[2]}・1人 {b_[0]/max(1,b_[2]):.0f}円・購入（Meta）{b_[5]}")
u1 = UC.get('52591064841012'); u0 = UC.get('6982375685008')
P(f"  12/09 だけの Shopify utm: 冬テスト {u1[1] if u1 else 0}注文・今の広告A {u0[1] if u0 else 0}注文")
P('■ ⑧-3 12/08 に再開・出した2本（2日目＝基準5 の確認）・車用フロントガラス凍結防止カバー（1日目）・360°マルチクリップ車載スマホホルダー 広告B／C')
for lab, sel in (('姿勢サポートチェア 広告A（12/08 15:24〜）', lambda r_: r_[1] == '姿勢サポートチェア'), ('ディスペンサーv3 広告A（12/08 19:22〜）', lambda r_: r_[1] == 'ディスペンサーv3'), ('車用フロントガラス凍結防止カバー 広告A（12/09 11:53〜）', lambda r_: r_[1] == '車用フロントガラス凍結防止カバー'), ('360°マルチクリップ車載スマホホルダー 広告B', lambda r_: r_[1] == '360°マルチクリップ車載スマホホルダー' and r_[3] == 'B'), ('360°マルチクリップ車載スマホホルダー 広告C（12/06 16:07〜）', lambda r_: r_[1] == '360°マルチクリップ車載スマホホルダー' and r_[3] == 'C')):
    for dl, M_ in (('12/08', NM8), ('12/09', NM)):
        c_, i_, k_, lp_, at_, pu_ = msum(M_, sel)
        if c_: P(f"  {dl} {lab}: 広告費 {c_:,}・表示 {i_:,}・クリック {k_}（クリック率 {k_/max(1,i_):.2%}・1人呼ぶ値段 {c_/max(1,k_):.0f}円）・LPV {lp_}・カート（Meta）{at_}・購入（Meta）{pu_}")
for lab, adid in (('ディスペンサーv3 広告A', '52591493363212'), ('姿勢サポートチェア 広告A', '52551798092612'), ('車用フロントガラス凍結防止カバー 広告A', '52591663416412'), ('360°マルチクリップ車載スマホホルダー 広告B', '52585953590612'), ('360°マルチクリップ車載スマホホルダー 広告C', '52591066737012')):
    r_ = UC.get(adid); P(f"  Shopify（utm_content＝広告ID {adid}・12/09）{lab}: " + (f"{r_[1]}注文・{r_[4]}個・売上 {int(r_[2])+int(r_[3]):,}" if r_ else '注文 0'))
fr = [k for k in L1 if 'magnetic-anti-frost' in k][0]; P(f"  車用フロントガラス凍結防止カバーの商品ページ（12/09）: 来訪 {L1[fr][0]}・カート {L1[fr][1]}・決済画面 {L1[fr][2]}・購入 {L1[fr][3]}｜事故停止の線 10,443円（購入0のまま）")
open(D0 + 'deep_1210.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
