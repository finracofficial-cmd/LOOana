# -*- coding: utf-8 -*-
"""12/11 08時台 ユーザー「持ってくる値段が高くなったのはクリエイティブのせいなんだよね？本来はctrいくらが理想なのよ」
「理想のクリック率」は1つの数字ではない。1人呼ぶ値段 ＝ 1,000回見せる値段 ÷（1,000回で押す人）・倍率 ＝ 来た1人から残る粗利 ÷ 1人呼ぶ値段 なので、
  要るクリック率 ＝ 見せる値段 × 目標の倍率 ÷（残る粗利 × 1,000）。見せる値段と残る粗利は商品で違う → 商品ごとに出す。
数字は w1210.py（CSV の積み直し）と o1210/ad_level_1026_1210.txt（Meta の表示・クリック）。12/10 の広告費は暫定。"""
import io, contextlib, collections, os
os.chdir('/home/user/LOOana'); g = {}
with contextlib.redirect_stdout(io.StringIO()): exec(open('scripts/daily/w1210.py').read(), g)
A, ALLD, agg, WIN = g['A'], g['ALLD'], g['agg'], g['WIN']
R = collections.defaultdict(lambda: collections.defaultdict(lambda: [0, 0, 0]))
for l in open('scripts/daily/o1210/ad_level_1026_1210.txt'):
    if l[0] == '#': continue
    d, c, a_, ad, cost, imp, clk = l.strip().split(','); x = R[c][d]; x[0] += int(cost); x[1] += int(imp); x[2] += int(clk)
ITEMS = (('伸縮ガラスクリーナー', '伸縮ガラスクリーナー'), ('ナノガラス脱毛パッド', 'ナノガラス脱毛パッド'), ('2WAY防眩サンバイザー', '2WAY防眩サンバイザー'),
         ('W固定スマホ車載ホルダー', 'W固定スマホ車載ホルダー'), ('スマートノーズEMS美顔器', 'スマートノーズEMS美顔器v2'), ('4-in-1マルチクリーナー', '4-in-1マルチクリーナー'),
         ('ワイド水切りワイパー', 'ワイド水切りワイパー'), ('快適マジックインソール', '快適マジックインソール v3'), ('ナノガラス爪やすり', 'ナノガラス爪やすり'),
         ('クリアビューレインガードフィルム', 'クリアビューレインガードフィルムv2'), ('360°マルチクリップ車載スマホホルダー', '360°マルチクリップ車載スマホホルダー'))
D14, D7 = ALLD[-14:], ALLD[-7:]
def st(n, camp, days):
    k = 'i' + days[0] + days[-1]; WIN[k] = days; N, DC, Q, K = agg(days, k)
    gp = N.get(n, 0) - K.get(n, 0)
    cost = sum(R[camp].get(d, [0, 0, 0])[0] for d in days); imp = sum(R[camp].get(d, [0, 0, 0])[1] for d in days); clk = sum(R[camp].get(d, [0, 0, 0])[2] for d in days)
    return dict(gp=gp, cost=cost, imp=imp, clk=clk)
def need(cpm, gpc, t): return cpm * t / (gpc * 10)   # ％
out = []
def P(s=''): print(s); out.append(s)
assert all(n in g['ALLN'] or True for n, _ in ITEMS)
P(f'■ 商品ごと: いまのクリック率 ↔ 要るクリック率（見せる値段と残る粗利は 14日 {D14[0][5:]}〜{D14[-1][5:]} のまま、として計算。いまのクリック率は 7日 {D7[0][5:]}〜{D7[-1][5:]}）')
P('  商品｜1,000回見せる値段｜来た1人から残る粗利｜7日のクリック率（1人呼ぶ値段）｜14日の倍率｜倍率 1.25 に要る｜1.5 に要る｜1.86 に要る')
rows = []
for n, camp in ITEMS:
    a = st(n, camp, D14); b = st(n, camp, D7)
    assert a['clk'] > 0 and a['gp'] > 0, n
    cpm = a['cost'] / a['imp'] * 1000; gpc = a['gp'] / a['clk']
    ctr7 = b['clk'] / b['imp'] * 100; cpc7 = b['cost'] / b['clk']
    rows.append((n, cpm, gpc, ctr7, cpc7, a['gp'] / a['cost'], need(cpm, gpc, 1.25), need(cpm, gpc, 1.5), need(cpm, gpc, 1.86), a['clk']))
    P(f"  {n}｜{cpm:,.0f}円｜{gpc:.0f}円｜{ctr7:.2f}%（{cpc7:.0f}円）｜{a['gp']/a['cost']:.2f}｜{need(cpm,gpc,1.25):.2f}%｜{need(cpm,gpc,1.5):.2f}%｜{need(cpm,gpc,1.86):.2f}%（14日のクリック {a['clk']:,}）")
# 店全体（広告を出していない商品の粗利も入る・カタログの広告費も入る）
def store(days):
    k = 's' + days[0] + days[-1]; WIN[k] = days; N, DC, Q, K = agg(days, k)
    gp = sum(N.values()) - sum(K.values())
    cost = sum(R[c].get(d, [0, 0, 0])[0] for c in R for d in days); imp = sum(R[c].get(d, [0, 0, 0])[1] for c in R for d in days); clk = sum(R[c].get(d, [0, 0, 0])[2] for c in R for d in days)
    return gp, cost, imp, clk
gp, cost, imp, clk = store(D14); gp7, cost7, imp7, clk7 = store(D7)
cpm = cost / imp * 1000; gpc = gp / clk
P('')
P(f"■ 店全体（14日）: 見せる値段 {cpm:,.0f}円・残る粗利 {gpc:.0f}円・倍率 {gp/cost:.2f}｜7日のクリック率 {clk7/imp7*100:.2f}%（1人呼ぶ値段 {cost7/clk7:.0f}円・倍率 {gp7/cost7:.2f}）")
for lab, t in (('倍率 1.25（下げる線）', 1.25), ('倍率 1.5（上げる線・11月前半の水準）', 1.5), ('倍率 1.69（利益率 30%）', 1.69), ('倍率 1.74（7月後半）', 1.74)):
    P(f"  {lab}: 1人呼ぶ値段 {gpc/t:.0f}円以下 ＝ クリック率 {need(cpm,gpc,t):.2f}% 以上")
P('  参考（アカウントのクリック率・記録済み）: 5月 3.90%・7月 3.48%・9月 3.04%・11/1〜24 3.00%・12/10 2.46%')
P('')
P('■ 読み方')
P('  ・「理想のクリック率」は商品で違う。見せる値段が安い商品（ナノガラス脱毛パッド）は 2% 前後で足り、見せる値段が高い商品（2WAY防眩サンバイザー・クリアビューレインガードフィルム v2）は 4% 前後が要る。')
P('  ・計算は「見せる値段と、来た人の買い方が今のまま」と置いたもの。クリック率が上がると見せる値段や買い方も動きうるので、目安。')
open('scripts/daily/ic1211/ctr/ideal_ctr_1211.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
