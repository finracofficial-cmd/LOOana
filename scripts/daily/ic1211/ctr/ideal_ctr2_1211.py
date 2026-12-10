# -*- coding: utf-8 -*-
"""12/11 08時台 ユーザー「商品毎に必要なctrを算出してどういう計算で出したのか教えてくれ。そこから優先度高いものを新規広告セットで出す感じでいいかな？予算は？」
式: 倍率 ＝ 来た1人から残る粗利 ÷ 1人呼ぶ値段／1人呼ぶ値段 ＝ 1,000回見せる値段 ÷ 1,000回で押す人
  → 要るクリック率(%) ＝ 1,000回見せる値段 × 目標の倍率 ÷（残る粗利 × 10）
  クリック率が f 倍になり、見せる値段・買い方・予算が同じなら: 来る人 f 倍 → 粗利 f 倍・広告費は同じ → 増える利益/日 ＝ 日予算 ×（目標の倍率 − 今の倍率）
数字は全部ファイルから: w1210.py（売上・原価）・o1210/ad_level_1026_1210.txt（Meta 14日）・data/daily/daily_ad_video.csv（4/1〜のクリック率）・data/budget-snapshots.csv（今の日予算）"""
import io, contextlib, collections, os, csv, datetime
os.chdir('/home/user/LOOana'); g = {}
with contextlib.redirect_stdout(io.StringIO()): exec(open('scripts/daily/w1210.py').read(), g)
ALLD, agg, WIN = g['ALLD'], g['agg'], g['WIN']
R = collections.defaultdict(lambda: collections.defaultdict(lambda: [0, 0, 0]))
for l in open('scripts/daily/o1210/ad_level_1026_1210.txt'):
    if l[0] == '#': continue
    d, c, a_, ad, cost, imp, clk = l.strip().split(','); x = R[c][d]; x[0] += int(cost); x[1] += int(imp); x[2] += int(clk)
# 4/1〜 キャンペーン×日（表示・クリック）
H = collections.defaultdict(lambda: collections.defaultdict(lambda: [0, 0]))
for r in csv.DictReader(open('data/daily/daily_ad_video.csv', encoding='utf-8')):
    x = H[r['campaign']][r['date']]; x[0] += int(r['imp']); x[1] += int(r['link_clicks'])
# 今の日予算（広告セットごとのいちばん新しい記録）
BUD = collections.OrderedDict()
for r in csv.DictReader(open('data/budget-snapshots.csv', encoding='utf-8')):
    BUD[(r['campaign'], r['adset'])] = int(r['daily_budget'])
# 商品名（売上の表）, 今のキャンペーン（Meta）, 過去も含むキャンペーン, 予算の記録の広告セット名
ITEMS = (('伸縮ガラスクリーナー', '伸縮ガラスクリーナー', ('伸縮ガラスクリーナー',), ('伸縮ガラスクリーナー', '伸縮ガラスクリーナー sabu')),
         ('ナノガラス脱毛パッド', 'ナノガラス脱毛パッド', ('ナノガラス脱毛パッド',), ('ナノガラス脱毛パッド２',)),
         ('2WAY防眩サンバイザー', '2WAY防眩サンバイザー', ('2WAY防眩サンバイザー',), ('2WAY防眩サンバイザー',)),
         ('W固定スマホ車載ホルダー', 'W固定スマホ車載ホルダー', ('W固定スマホ車載ホルダー',), ('W固定スマホ車載ホルダー', 'W固定スマホ車載ホルダー -sab')),
         ('スマートノーズEMS美顔器', 'スマートノーズEMS美顔器v2', ('スマートノーズ', 'スマートノーズEMS美顔器v2'), ('スマートノーズEMS美顔器v2',)),
         ('4-in-1マルチクリーナー', '4-in-1マルチクリーナー', ('4-in-1マルチクリーナー',), ('4-in-1マルチクリーナー',)),
         ('ワイド水切りワイパー', 'ワイド水切りワイパー', ('ワイド水切りワイパー',), ('ワイド水切りワイパー',)),
         ('快適マジックインソール', '快適マジックインソール v3', ('快適マジックインソール', '快適マジックインソールv2', '快適マジックインソール v3'), ('快適マジックインソール v3',)),
         ('ナノガラス爪やすり', 'ナノガラス爪やすり', ('ナノガラス爪やすり',), ('ナノガラス爪やすり',)),
         ('クリアビューレインガードフィルム', 'クリアビューレインガードフィルムv2', ('クリアビューレインガードフィルム', 'クリアビューレインガードフィルムv2'), ('クリアビューレインガードフィルムv2',)),
         ('360°マルチクリップ車載スマホホルダー', '360°マルチクリップ車載スマホホルダー', ('360°マルチクリップ車載スマホホルダー',), ('360°マルチクリップ車載スマホホルダー',)))
D14, D7 = ALLD[-14:], ALLD[-7:]
def st(n, camp, days):
    k = 'j' + days[0] + days[-1]; WIN[k] = days; N, DC, Q, K = agg(days, k)
    gp = N.get(n, 0) - K.get(n, 0)
    cost = sum(R[camp].get(d, [0, 0, 0])[0] for d in days); imp = sum(R[camp].get(d, [0, 0, 0])[1] for d in days); clk = sum(R[camp].get(d, [0, 0, 0])[2] for d in days)
    return dict(gp=gp, cost=cost, imp=imp, clk=clk)
def best(camps, span, minclk):
    days = sorted({d for c in camps for d in H[c]}); 
    if not days: return None
    d0 = datetime.date.fromisoformat(days[0]); d1 = datetime.date.fromisoformat(days[-1]); b = None
    cur = d0
    while cur + datetime.timedelta(days=span - 1) <= d1:
        w = [(cur + datetime.timedelta(days=i)).isoformat() for i in range(span)]
        imp = sum(H[c].get(d, [0, 0])[0] for c in camps for d in w); clk = sum(H[c].get(d, [0, 0])[1] for c in camps for d in w)
        if clk >= minclk and imp and (b is None or clk / imp > b[0]): b = (clk / imp, w[0], w[-1], clk)
        cur += datetime.timedelta(days=1)
    return b
def need(cpm, gpc, t): return cpm * t / (gpc * 10)
out = []
def P(s=''): print(s); out.append(s)
P('■ 式')
P('  倍率 ＝ 来た1人から残る粗利 ÷ 1人呼ぶ値段')
P('  1人呼ぶ値段 ＝ 1,000回見せる値段 ÷ 1,000回で押す人（＝クリック率 × 10）')
P('  → 要るクリック率(%) ＝ 1,000回見せる値段 × 目標の倍率 ÷（残る粗利 × 10）')
P('  増える利益/日 ＝ 今の日予算 ×（目標の倍率 − 今の倍率）  ※クリック率だけ上がり、見せる値段・来た人の買い方・予算は同じ、と置いた場合')
a = st('伸縮ガラスクリーナー', '伸縮ガラスクリーナー', D14); cpm = a['cost'] / a['imp'] * 1000; gpc = a['gp'] / a['clk']
P(f"  例（伸縮ガラスクリーナー・14日）: 広告費 {a['cost']:,}円 ÷ 表示 {a['imp']:,} × 1,000 ＝ 見せる値段 {cpm:,.0f}円／粗利 {a['gp']:,.0f}円 ÷ クリック {a['clk']:,} ＝ 残る粗利 {gpc:.0f}円")
P(f"      倍率 1.5 に要るクリック率 ＝ {cpm:,.0f} × 1.5 ÷（{gpc:.0f} × 10）＝ {need(cpm,gpc,1.5):.2f}%・倍率 1.69 なら {need(cpm,gpc,1.69):.2f}%")
P('')
P(f'■ 商品ごと（見せる値段・残る粗利・倍率は 14日 {D14[0][5:]}〜{D14[-1][5:]}／いまのクリック率は 7日 {D7[0][5:]}〜{D7[-1][5:]}／いちばん押された時は 4/1 以降でこの商品の広告のクリック率がいちばん高かった14日〔新しい商品は7日〕）')
P('  商品｜見せる値段｜残る粗利｜14日の倍率｜いまのクリック率｜1.5 に要る（いまの何倍）｜1.69 に要る（いまの何倍）｜いちばん押された時｜今の日予算｜1.69 に届いたら増える利益/日')
rows = []
for n, camp, camps, adsets in ITEMS:
    a = st(n, camp, D14); b = st(n, camp, D7)
    cpm = a['cost'] / a['imp'] * 1000; gpc = a['gp'] / a['clk']; m = a['gp'] / a['cost']; ctr7 = b['clk'] / b['imp'] * 100
    n15, n169 = need(cpm, gpc, 1.5), need(cpm, gpc, 1.69)
    bud = sum(v for (c_, s_), v in BUD.items() if s_ in adsets)
    bb = best(camps, 14, 300); lab = '14日'
    if bb is None or (datetime.date.fromisoformat(bb[2]) - datetime.date.fromisoformat(sorted({d for c in camps for d in H[c]})[0])).days < 13: pass
    nd = len({d for c in camps for d in H[c]})
    if nd < 21: bb = best(camps, 7, 150); lab = '7日'
    gain = max(0, bud * (1.69 - m))
    rows.append((n, cpm, gpc, m, ctr7, n15, n169, bb, lab, bud, gain))
    P(f"  {n}｜{cpm:,.0f}円｜{gpc:.0f}円｜{m:.2f}｜{ctr7:.2f}%｜{n15:.2f}%（×{n15/ctr7:.2f}）｜{n169:.2f}%（×{n169/ctr7:.2f}）｜{bb[0]*100:.2f}%（{bb[1][5:]}〜{bb[2][5:]}・{lab}）｜{bud:,}円｜{gain:+,.0f}円")
P('')
P('■ 並べ替え: 「1.69 に要るクリック率」が、この商品の広告が出したことのある高さ以下か（＝動画で届く見込みがあるか）と、届いたときの大きさ')
for n, cpm, gpc, m, ctr7, n15, n169, bb, lab, bud, gain in sorted(rows, key=lambda r: -r[10]):
    ok = '出したことがある高さ' if bb[0] * 100 >= n169 else '出したことのない高さ'
    P(f"  {n}: 要る {n169:.2f}%（いまの ×{n169/ctr7:.2f}）↔ いちばん押された時 {bb[0]*100:.2f}% ＝ {ok}｜届いたら {gain:+,.0f}円/日（日予算 {bud:,}・倍率 {m:.2f}）")
open('scripts/daily/ic1211/ctr/ideal_ctr2_1211.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
