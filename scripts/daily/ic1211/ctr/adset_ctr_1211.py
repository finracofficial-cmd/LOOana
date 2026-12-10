# -*- coding: utf-8 -*-
"""12/11 08時台 ユーザー「各商品の各広告セット毎のctrと目標ctrだして。目標ctrにいく広告作れたら儲かるんだよね？購入率一定とかんがえたら」
広告セットごと: いまのクリック率・1人呼ぶ値段 ↔ 目標（倍率 1.69＝利益率 30%／1.5）。
  要るクリック率(%) ＝ その広告セットの 1,000回見せる値段 × 目標の倍率 ÷（来た1人から残る粗利 × 10）／目標の1人呼ぶ値段 ＝ 残る粗利 ÷ 目標の倍率
  残る粗利は商品ごと（14日・Shopify の粗利 ÷ Meta のクリック）。広告セットで買われ方が違うかは、印（utm_content＝広告ID）つきの注文 ÷ クリックで確かめる。
数字: w1210.py・o1210/ad_level_1026_1210.txt・data/budget-snapshots.csv・ic1211/ctr/utm_content_1127_1210_raw.json（12/11 08時台の取得）"""
import io, contextlib, collections, os, csv, json, math
os.chdir('/home/user/LOOana'); g = {}
with contextlib.redirect_stdout(io.StringIO()): exec(open('scripts/daily/w1210.py').read(), g)
ALLD, agg, WIN = g['ALLD'], g['agg'], g['WIN']
D14, D7 = ALLD[-14:], ALLD[-7:]
R = collections.defaultdict(lambda: collections.defaultdict(lambda: [0, 0, 0]))   # (campaign, adset) -> day -> cost, imp, clk
for l in open('scripts/daily/o1210/ad_level_1026_1210.txt'):
    if l[0] == '#': continue
    d, c, a_, ad, cost, imp, clk = l.strip().split(','); x = R[(c, a_)][d]; x[0] += int(cost); x[1] += int(imp); x[2] += int(clk)
BUD = collections.OrderedDict()
for r in csv.DictReader(open('data/budget-snapshots.csv', encoding='utf-8')): BUD[r['adset']] = int(r['daily_budget'])
U = json.load(open('scripts/daily/ic1211/ctr/utm_content_1127_1210_raw.json'))['rows']
UT = {r['order_utm_content']: (int(r['orders']), float(r['gross_sales']) + float(r['discounts'])) for r in U if r['order_utm_content']}
# 商品, キャンペーン, [(広告セット, 印〔utm_content〕の広告ID)]
ITEMS = (('伸縮ガラスクリーナー', '伸縮ガラスクリーナー', (('伸縮ガラスクリーナー', ('52565416390412', '52590122221812', '52585513475212')), ('伸縮ガラスクリーナー sabu', ('52574893796212',)))),
         ('ナノガラス脱毛パッド', 'ナノガラス脱毛パッド', (('ナノガラス脱毛パッド２', ('6982375685008',)), ('ナノガラス脱毛パッド２冬テスト', ('52591064841012',)))),
         ('W固定スマホ車載ホルダー', 'W固定スマホ車載ホルダー', (('W固定スマホ車載ホルダー', ('52575817432012', '52575817434812', '52550574687012')), ('W固定スマホ車載ホルダー -sab', ('52576417698612',)))),
         ('2WAY防眩サンバイザー', '2WAY防眩サンバイザー', (('2WAY防眩サンバイザー', ('52588964232412',)),)),
         ('スマートノーズEMS美顔器', 'スマートノーズEMS美顔器v2', (('スマートノーズEMS美顔器v2', ('52585778170012', '52585638480212')),)),
         ('4-in-1マルチクリーナー', '4-in-1マルチクリーナー', (('4-in-1マルチクリーナー', ('52573510000212',)),)),
         ('ワイド水切りワイパー', 'ワイド水切りワイパー', (('ワイド水切りワイパー', ('52583270619612', '52585526941412')),)),
         ('快適マジックインソール', '快適マジックインソール v3', (('快適マジックインソール v3', ('52585861144012',)),)),
         ('ナノガラス爪やすり', 'ナノガラス爪やすり', (('ナノガラス爪やすり', ('52589490013212',)),)),
         ('クリアビューレインガードフィルム', 'クリアビューレインガードフィルムv2', (('クリアビューレインガードフィルムv2', ('52587770019812', '52590113642212')),)),
         ('360°マルチクリップ車載スマホホルダー', '360°マルチクリップ車載スマホホルダー', (('360°マルチクリップ車載スマホホルダー', ('52585953590612', '52591066737012')),)))
def m(key, days): return [sum(R[key].get(d, [0, 0, 0])[i] for d in days) for i in range(3)]
out = []
def P(s=''): print(s); out.append(s)
P(f'■ 広告セットごと（見せる値段は 14日 {D14[0][5:]}〜{D14[-1][5:]}・いまのクリック率と1人呼ぶ値段は 7日 {D7[0][5:]}〜{D7[-1][5:]}・残る粗利は商品ごとの14日・冬テストは 12/06〜）')
P('  広告セット｜日予算｜見せる値段｜いまのクリック率｜1.5 に要る｜1.69 に要る（いまの何倍）｜いまの1人呼ぶ値段｜目標の1人呼ぶ値段（1.5／1.69）｜商品の残る粗利')
CHK = []
for n, camp, sets in ITEMS:
    k = 'q' + n; WIN[k] = D14; N, DC, Q, K = agg(D14, k); gp = N.get(n, 0) - K.get(n, 0)
    clk_all = sum(m((camp, s), D14)[2] for s, _ in sets); gpc = gp / clk_all
    for s, ids in sets:
        c14, i14, k14 = m((camp, s), D14); c7, i7, k7 = m((camp, s), D7)
        cpm = c14 / i14 * 1000; ctr7 = k7 / i7 * 100; cpc7 = c7 / k7
        n15 = cpm * 1.5 / (gpc * 10); n169 = cpm * 1.69 / (gpc * 10)
        P(f"  {s}｜{BUD.get(s, 0):,}円｜{cpm:,.0f}円｜{ctr7:.2f}%｜{n15:.2f}%｜{n169:.2f}%（×{n169/ctr7:.2f}）｜{cpc7:.0f}円｜{gpc/1.5:.0f}円／{gpc/1.69:.0f}円｜{gpc:.0f}円")
        o = sum(UT.get(i, (0, 0))[0] for i in ids); sales = sum(UT.get(i, (0, 0))[1] for i in ids)
        CHK.append((n, s, k14, o, sales, c14))
P('')
P('■ 確かめ: 同じ商品の広告セットで、来た人の買い方は違うか（14日・印〔utm_content〕つきの注文だけ。印の無い注文は入らない）')
by = collections.defaultdict(list)
for row in CHK: by[row[0]].append(row)
for n, rows in by.items():
    if len(rows) < 2: continue
    for (_, s, k14, o, sales, c14) in rows:
        P(f"  {s}: クリック {k14:,}・注文 {o}（来た100人に {o/k14*100:.2f}件）・売上 {sales:,.0f}（1人あたり {sales/k14:.0f}円）・売上÷広告費 {sales/c14:.2f}")
    a, b = rows[0], rows[1]
    if a[3] and b[3]:
        r = (a[3] / a[2]) / (b[3] / b[2]); se = math.sqrt(1 / a[3] + 1 / b[3])
        P(f"    → 注文÷クリックの比（{a[1]} ÷ {b[1]}）{r:.2f}（偶然のぶれを含めた幅 {r*math.exp(-2*se):.2f}〜{r*math.exp(2*se):.2f}）")
P('  ※ W固定スマホ車載ホルダー の主は、印の広告ID（52575817432012・52575817434812）が今の広告A の ID と違う。-sab でない方をまとめて主とした（推定）')
P('')
P('■ 「目標のクリック率に届く広告ができたら儲かるか（買う割合が同じなら）」')
P('  計算上は、はい。来る人が f 倍 → 粗利 f 倍・広告費は同じ → 増える利益/日 ＝ 日予算 ×（目標の倍率 − 今の倍率）。')
P('  ただし新しい広告セットは「見せる値段」も変わる（冬テストは 14日の ナノガラス脱毛パッド２ より高い）ので、合否はクリック率ではなく「1人呼ぶ値段」が目標以下かで見る。')
open('scripts/daily/ic1211/ctr/adset_ctr_1211.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
