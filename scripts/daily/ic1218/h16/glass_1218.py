# -*- coding: utf-8 -*-
"""12/18 16時台 ユーザー「特にガラスクリーナーがここ数日大きくへこんでるのが気になる」
伸縮ガラスクリーナーを 日ごと・広告セットごと・ページの段ごとに分ける。あわせてナノガラス脱毛パッド２・スマートノーズEMS美顔器v2 の配信面と年代。
数字は保存した取得結果と data/daily から読む（手で写さない）。12/18 は 16:3x までの途中。"""
import json, math, collections, csv, sys
ROOT = '/home/user/LOOana/'
G = json.load(open('shop_glass_raw.json'))['data']
f = lambda v: float(v) if v not in ('null', '', None) else 0.0
def ple(k, lam): return sum(math.exp(-lam) * lam ** i / math.factorial(i) for i in range(int(k) + 1))
out = []; P = out.append
def rows(fn): return [next(csv.reader([l.strip()])) for l in json.load(open(fn))['data']['data'].splitlines()[1:]]
AG = rows('meta_glass_agegender_1204_1218_raw.json'); PL = rows('meta_glass_placement_1204_1218_raw.json')
# ---- 商品の日ごと（data/daily・12/17 まで）
src = open(ROOT + 'scripts/product_tabs.py', encoding='utf-8').read(); g = {}
exec('import csv, sys, collections, datetime', g)
g['SALES'] = ROOT + 'data/daily/daily_sales.csv'; g['AD'] = ROOT + 'data/daily/daily_ad.csv'; g['SNAP'] = ROOT + 'data/budget-snapshots.csv'; g['INTO'] = None
exec(src[src.index('COST = {'):src.index('# ---- スタイル ----')], g); exec(src[src.index('def _mixed_qty'):src.index('def block(')], g)
ser = {r['date']: r for r in g['series']('伸縮ガラスクリーナー')}
# ---- Meta（広告セット×日）: 年代別の取得を日ごとに足す（12/18 を含む）
M = collections.defaultdict(lambda: [0.0] * 5)
for p in AG:
    for i in range(5): M[(p[0], p[1])][i] += f(p[4 + i])
# ---- Shopify（広告ID×日）
ADSET = {'52565416390412': '主', '52590122221812': '主', '52574893796212': 'sabu', '52592442991012': 'sabu2'}
S = collections.defaultdict(lambda: [0] * 4)
for r in G['gday']['tableData']['rows']:
    a = ADSET.get(r['utm_content'] or '')
    if a:
        for i, k in enumerate(('sessions', 'sessions_with_cart_additions', 'sessions_that_reached_checkout', 'sessions_that_completed_checkout')): S[(r['day'], a)][i] += int(r[k])
NM = {'主': '伸縮ガラスクリーナー', 'sabu': '伸縮ガラスクリーナー sabu'}
days = sorted({p[0] for p in AG})
P('■ 伸縮ガラスクリーナー 日ごと（商品全体・12/17 まで）: 個数｜売上（値引後）｜広告費｜利益｜倍率')
for d in days:
    if d in ser:
        r = ser[d]; n = r['sales'] - r['disc']; gp = n - r['cost']
        P(f"{d[5:]}｜{r['qty']:.0f}｜{n:,.0f}｜{r['ad']:,.0f}｜{gp - r['ad']:,.0f}｜{(gp / r['ad'] if r['ad'] else 0):.2f}")
td = [r for r in G['gsales']['tableData']['rows'] if r['day'] == '2026-12-18']
P(f"12-18（〜16:3x）｜注文 {sum(int(r['orders']) for r in td)}・個数 {sum(int(r['net_items_sold']) for r in td)}・売上 {sum(float(r['gross_sales']) + float(r['discounts']) for r in td):,.0f}｜広告費 {sum(M[('2026-12-18', a)][0] for a in NM.values()):,.0f}")
P(''); P('■ 広告セットごと・日ごと: 広告費｜1,000回見せる値段｜クリック率｜1人呼ぶ値段｜Meta のカート｜来訪（Shopify）｜カート｜決済画面｜購入｜来た100人の購入')
for a, nm in NM.items():
    P(f'［{nm}］')
    for d in days:
        m = M[(d, nm)]; s = S[(d, a)]
        if m[0] == 0: continue
        P(f"{d[5:]}｜{m[0]:,.0f}｜{m[0]/m[1]*1000:,.0f}｜{m[2]/m[1]:.2%}｜{m[0]/m[2]:.0f}円｜{m[3]:.0f}｜{s[0]}｜{s[1]}｜{s[2]}｜{s[3]}｜{(s[3]/s[0]*100 if s[0] else 0):.1f}")
def win(a, nm, d0, d1):
    D = [d for d in days if d0 <= d <= d1]; m = [sum(M[(d, nm)][i] for d in D) for i in range(5)]; s = [sum(S[(d, a)][i] for d in D) for i in range(4)]
    return m, s
P(''); P('■ 期間ごと: 広告費/日｜1,000回見せる値段｜クリック率｜1人呼ぶ値段｜来訪｜カートに入れる割合｜決済画面からの完了｜来た100人の購入｜購入1件の広告費')
W = [('12/04〜12/07', '2026-12-04', '2026-12-07', 4), ('12/08〜12/09', '2026-12-08', '2026-12-09', 2), ('12/10〜12/16', '2026-12-10', '2026-12-16', 7), ('12/17', '2026-12-17', '2026-12-17', 1), ('12/18（途中）', '2026-12-18', '2026-12-18', 1)]
base = {}
for a, nm in NM.items():
    P(f'［{nm}］')
    for lab, d0, d1, n in W:
        m, s = win(a, nm, d0, d1)
        P(f"{lab}｜{m[0]/n:,.0f}｜{m[0]/m[1]*1000:,.0f}｜{m[2]/m[1]:.2%}｜{m[0]/m[2]:.0f}円｜{s[0]}｜{s[1]/s[0]:.1%}｜{(s[3]/s[2] if s[2] else 0):.0%}｜{s[3]/s[0]*100:.2f}｜{(m[0]/s[3] if s[3] else 0):,.0f}円")
        if lab == '12/10〜12/16': base[a] = (s[1] / s[0], s[3] / s[0], m[0] / m[2])
P(''); P('■ 12/17 と 12/18 を 12/10〜12/16 の割合と比べる（広告セットごと・偶然で起きる確率）')
for lab, d0 in (('12/17', '2026-12-17'), ('12/18（途中）', '2026-12-18')):
    for a, nm in NM.items():
        m, s = win(a, nm, d0, d0); ec = s[0] * base[a][0]; eb = s[0] * base[a][1]
        P(f"{lab}｜{nm}: 来訪 {s[0]}・カート {s[1]}（見込み {ec:.1f}・この数以下 {ple(s[1], ec):.1%}）・購入 {s[3]}（見込み {eb:.1f}・この数以下 {ple(s[3], eb):.1%}）・1人呼ぶ値段 {m[0]/m[2]:.0f}円（12/10〜12/16 は {base[a][2]:.0f}円）")
    sA = [sum(S[(d0, a)][i] for a in NM) for i in range(4)]; ec = sum(S[(d0, a)][0] * base[a][0] for a in NM); eb = sum(S[(d0, a)][0] * base[a][1] for a in NM)
    P(f"{lab}｜2つ合わせて: カート {sA[1]}（見込み {ec:.1f}・この数以下 {ple(sA[1], ec):.2%}）・購入 {sA[3]}（見込み {eb:.1f}・この数以下 {ple(sA[3], eb):.1%}）")
# 12/17 に倍率が落ちた中身
P(''); P('■ 12/17（上げた日）の倍率 1.05 の中身: 12/10〜12/16 との比')
r = ser['2026-12-17']; D7 = [d for d in days if '2026-12-10' <= d <= '2026-12-16']
ad7 = sum(ser[d]['ad'] for d in D7) / 7; q7 = sum(ser[d]['qty'] for d in D7) / 7; gp7 = sum(ser[d]['sales'] - ser[d]['disc'] - ser[d]['cost'] for d in D7) / 7
gp = r['sales'] - r['disc'] - r['cost']
mA = [sum(M[('2026-12-17', nm)][i] for nm in NM.values()) for i in range(5)]; mB = [sum(M[(d, nm)][i] for d in D7 for nm in NM.values()) for i in range(5)]
P(f"広告費 {r['ad']:,.0f}（7日の平均 {ad7:,.0f}・×{r['ad']/ad7:.2f}）・個数 {r['qty']:.0f}（{q7:.1f}）・粗利 {gp:,.0f}（{gp7:,.0f}）")
P(f"クリック {mA[2]:.0f}（7日の平均 {mB[2]/7:.0f}・×{mA[2]/(mB[2]/7):.2f}）・1人呼ぶ値段 {mA[0]/mA[2]:.0f}円（{mB[0]/mB[2]:.0f}円）・1,000回見せる値段 {mA[0]/mA[1]*1000:,.0f}円（{mB[0]/mB[1]*1000:,.0f}円）・クリック率 {mA[2]/mA[1]:.2%}（{mB[2]/mB[1]:.2%}）")
# ---- 年代・配信面の割合
def mix(R, key, pick, lab):
    P(f'■ {lab}（広告費の割合）')
    for nm in sorted({p[1] for p in R}):
        if nm.endswith('sabu2'): continue
        line = []
        for wl, d0, d1 in [('12/08〜12/14', '2026-12-08', '2026-12-14'), ('12/15', '2026-12-15', '2026-12-15'), ('12/16', '2026-12-16', '2026-12-16'), ('12/17', '2026-12-17', '2026-12-17'), ('12/18', '2026-12-18', '2026-12-18')]:
            t = sum(f(p[4]) for p in R if p[1] == nm and d0 <= p[0] <= d1); x = sum(f(p[4]) for p in R if p[1] == nm and d0 <= p[0] <= d1 and pick(p))
            line.append(f"{wl} {x/t:.0%}" if t else f"{wl} —")
        P(f"{nm}｜" + '・'.join(line))
P(''); mix(AG, 'age', lambda p: p[2] in ('18-24', '25-34'), '伸縮ガラスクリーナー: 18〜34歳')
mix(PL, 'pl', lambda p: 'reels' in p[3], '伸縮ガラスクリーナー: リール（Instagram・Facebook）')
NA = rows('meta_nn_agegender_1204_1218_raw.json'); NP = rows('meta_nn_placement_1204_1218_raw.json')
P(''); mix(NA, 'age', lambda p: p[2] in ('18-24', '25-34'), 'ナノガラス脱毛パッド・スマートノーズEMS美顔器: 18〜34歳')
mix(NP, 'pl', lambda p: 'reels' in p[3], 'ナノガラス脱毛パッド・スマートノーズEMS美顔器: リール')
# 日ごとの Meta（カート÷クリック・購入1件の広告費）
P(''); P('■ ナノガラス脱毛パッド２・スマートノーズEMS美顔器v2 日ごと: 広告費｜クリック｜1人呼ぶ値段｜Meta のカート÷クリック｜Meta の購入｜リールの割合｜18〜34歳の割合')
for nm in ('ナノガラス脱毛パッド２', 'スマートノーズEMS美顔器v2'):
    P(f'［{nm}］')
    for d in sorted({p[0] for p in NA}):
        if d < '2026-12-10': continue
        A_ = [p for p in NA if p[1] == nm and p[0] == d]; B_ = [p for p in NP if p[1] == nm and p[0] == d]
        c = sum(f(p[4]) for p in A_); k = sum(f(p[6]) for p in A_); atc = sum(f(p[7]) for p in A_); pu = sum(f(p[8]) for p in A_)
        rl = sum(f(p[4]) for p in B_ if 'reels' in p[3]) / sum(f(p[4]) for p in B_); yg = sum(f(p[4]) for p in A_ if p[2] in ('18-24', '25-34')) / c
        P(f"{d[5:]}｜{c:,.0f}｜{k:.0f}｜{c/k:.0f}円｜{atc/k:.1%}｜{pu:.0f}｜{rl:.0%}｜{yg:.0%}")
# 配信面ごとの「カート÷クリック」「購入1件の広告費」（12/04〜12/18 の合計）
P(''); P('■ 配信面ごと（12/04〜12/18 の合計・Meta 計上）: 広告費｜クリック｜1人呼ぶ値段｜カート÷クリック｜購入｜購入1件の広告費')
for nm in ('ナノガラス脱毛パッド２', 'スマートノーズEMS美顔器v2'):
    P(f'［{nm}］'); agg = collections.defaultdict(lambda: [0.0] * 4)
    for p in NP:
        if p[1] != nm: continue
        k = ('Instagram リール' if p[3] == 'instagram_reels' else 'Instagram フィード' if (p[2], p[3]) == ('instagram', 'feed') else 'Instagram ストーリーズ' if p[3] == 'instagram_stories' else 'そのほか')
        agg[k][0] += f(p[4]); agg[k][1] += f(p[6]); agg[k][2] += f(p[7]); agg[k][3] += f(p[8])
    for k, v in sorted(agg.items(), key=lambda x: -x[1][0]):
        P(f"{k}｜{v[0]:,.0f}｜{v[1]:.0f}｜{v[0]/v[1]:.0f}円｜{v[2]/v[1]:.1%}｜{v[3]:.0f}｜{(v[0]/v[3] if v[3] else 0):,.0f}円")
for nm in ('ナノガラス脱毛パッド２', 'スマートノーズEMS美顔器v2'):
    P(f'［{nm}・年代］'); agg = collections.defaultdict(lambda: [0.0] * 4)
    for p in NA:
        if p[1] != nm: continue
        k = '18〜34歳' if p[2] in ('18-24', '25-34') else '35〜44歳' if p[2] == '35-44' else '45歳以上'
        agg[k][0] += f(p[4]); agg[k][1] += f(p[6]); agg[k][2] += f(p[7]); agg[k][3] += f(p[8])
    for k, v in sorted(agg.items()):
        P(f"{k}｜{v[0]:,.0f}｜{v[1]:.0f}｜{v[0]/v[1]:.0f}円｜{v[2]/v[1]:.1%}｜{v[3]:.0f}｜{(v[0]/v[3] if v[3] else 0):,.0f}円")
open('glass_1218.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
