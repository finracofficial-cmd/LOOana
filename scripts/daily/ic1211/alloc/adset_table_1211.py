# -*- coding: utf-8 -*-
"""12/11 09時台 ユーザー「それぞれ cpm もないとわからん。その上で優先順位も」
広告セットごと: 見せる値段（CPM）・クリック率・1人呼ぶ値段（どれも 7日 12/04〜12/10。CPM ÷（クリック率×10）＝1人呼ぶ値段）↔ 目標の1人呼ぶ値段（倍率 1.69／1.5）。
目標 ＝ 来た1人から残る粗利（商品ごと・14日）÷ 目標の倍率。伸縮ガラスクリーナーだけ、7週の「来た100人あたりの注文」（主 3.36・sabu 2.84）で広告セットごとに置き直す（目安）。"""
import io, contextlib, collections, os, csv, json
os.chdir('/home/user/LOOana'); g = {}
with contextlib.redirect_stdout(io.StringIO()): exec(open('scripts/daily/w1210.py').read(), g)
ALLD, agg, WIN = g['ALLD'], g['agg'], g['WIN']; D14, D7 = ALLD[-14:], ALLD[-7:]
R = collections.defaultdict(lambda: collections.defaultdict(lambda: [0, 0, 0]))
for l in open('scripts/daily/o1210/ad_level_1026_1210.txt'):
    if l[0] == '#': continue
    d, c, a_, ad, cost, imp, clk = l.strip().split(','); x = R[(c, a_)][d]; x[0] += int(cost); x[1] += int(imp); x[2] += int(clk)
BUD = collections.OrderedDict()
for r in csv.DictReader(open('data/budget-snapshots.csv', encoding='utf-8')): BUD[r['adset']] = int(r['daily_budget'])
# 7週の買い方（伸縮ガラスクリーナーだけ広告セットで差が偶然の外）: alloc_1211 と同じ数え方
U = json.load(open('scripts/daily/ic1211/alloc/utm_week_1026_1210_raw.json'))['glass']['rows']
GID = {'伸縮ガラスクリーナー': ('52565416390412', '52590122221812', '52585522589612', '52585522590812', '52585513475212'), '伸縮ガラスクリーナー sabu': ('52574893796212',)}
gk = {s: sum(R[('伸縮ガラスクリーナー', s)][d][2] for d in R[('伸縮ガラスクリーナー', s)] if '2026-10-26' <= d <= '2026-12-10') for s in GID}
go = {s: sum(r['orders'] for r in U if r['order_utm_content'] in ids) for s, ids in GID.items()}
pooled = sum(go.values()) / sum(gk.values()); ADJ = {s: (go[s] / gk[s]) / pooled for s in GID}
ITEMS = (('伸縮ガラスクリーナー', '伸縮ガラスクリーナー', ('伸縮ガラスクリーナー', '伸縮ガラスクリーナー sabu')), ('ナノガラス脱毛パッド', 'ナノガラス脱毛パッド', ('ナノガラス脱毛パッド２', 'ナノガラス脱毛パッド２冬テスト')),
         ('W固定スマホ車載ホルダー', 'W固定スマホ車載ホルダー', ('W固定スマホ車載ホルダー', 'W固定スマホ車載ホルダー -sab')), ('2WAY防眩サンバイザー', '2WAY防眩サンバイザー', ('2WAY防眩サンバイザー',)),
         ('スマートノーズEMS美顔器', 'スマートノーズEMS美顔器v2', ('スマートノーズEMS美顔器v2',)), ('4-in-1マルチクリーナー', '4-in-1マルチクリーナー', ('4-in-1マルチクリーナー',)),
         ('ワイド水切りワイパー', 'ワイド水切りワイパー', ('ワイド水切りワイパー',)), ('快適マジックインソール', '快適マジックインソール v3', ('快適マジックインソール v3',)),
         ('ナノガラス爪やすり', 'ナノガラス爪やすり', ('ナノガラス爪やすり',)), ('クリアビューレインガードフィルム', 'クリアビューレインガードフィルムv2', ('クリアビューレインガードフィルムv2',)),
         ('360°マルチクリップ車載スマホホルダー', '360°マルチクリップ車載スマホホルダー', ('360°マルチクリップ車載スマホホルダー',)))
rows = []
for n, camp, sets in ITEMS:
    k = 't' + n; WIN[k] = D14; N, DC, Q, K = agg(D14, k); gp = N.get(n, 0) - K.get(n, 0)
    gpc = gp / sum(sum(R[(camp, s)].get(d, [0, 0, 0])[2] for d in D14) for s in sets)
    for s in sets:
        c = sum(R[(camp, s)].get(d, [0, 0, 0])[0] for d in D7); i = sum(R[(camp, s)].get(d, [0, 0, 0])[1] for d in D7); kk = sum(R[(camp, s)].get(d, [0, 0, 0])[2] for d in D7)
        gs = gpc * ADJ.get(s, 1.0)
        rows.append((s, BUD.get(s, 0), c / i * 1000, kk / i * 100, c / kk, gs / 1.69, gs / 1.5, gs, kk))
out = []
def P(s_=''): print(s_); out.append(s_)
P(f'■ 広告セットごと（7日 {D7[0][5:]}〜{D7[-1][5:]}）: 目標（倍率 1.69）に近い順')
P('  広告セット｜日予算｜1,000回見せる値段｜クリック率｜1人呼ぶ値段｜目標 1.69｜目標 1.5｜目標 1.69 との差｜7日のクリック')
for s, b, cpm, ctr, cpc, t169, t15, gs, kk in sorted(rows, key=lambda r: r[4] / r[5]):
    P(f"  {s}｜{b:,}円｜{cpm:,.0f}円｜{ctr:.2f}%｜{cpc:.0f}円｜{t169:.0f}円｜{t15:.0f}円｜{(cpc/t169-1)*100:+.0f}%｜{kk:,}")
P(f"  ※ 伸縮ガラスクリーナーは 7週の来た100人あたりの注文で置き直し（主 ×{ADJ['伸縮ガラスクリーナー']:.2f}・sabu ×{ADJ['伸縮ガラスクリーナー sabu']:.2f}）。冬テストは 12/06〜10 の5日")
open('scripts/daily/ic1211/alloc/adset_table_1211.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
