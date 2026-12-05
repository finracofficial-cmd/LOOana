# -*- coding: utf-8 -*-
"""12/06 00時台 ユーザー「ガラスクリーナーさげる？打ち手ある？…各商品に対する打ち手も知りたい」
商品ごとの「1人呼ぶ値段（クリック1回の値段）↔ 呼んだ1人から残る粗利（クリック1回の粗利）」を 7日（11/29〜12/05）・3日（12/03〜05）・その前の7日（11/22〜28）で並べる。
数字は w1205.py（CSV の積み直し）と o1205/ad_level_1026_1205.txt（Meta のクリック）・注文は o1*/orders_by_product_*.txt。12/05 の広告費は暫定。"""
import io, contextlib, collections, glob, json, os
os.chdir('/home/user/LOOana'); g = {}
with contextlib.redirect_stdout(io.StringIO()): exec(open('scripts/daily/w1205.py').read(), g)
A, ALLD, agg, WIN = g['A'], g['ALLD'], g['agg'], g['WIN']
R = collections.defaultdict(lambda: collections.defaultdict(lambda: [0, 0, 0]))
for l in open('scripts/daily/o1205/ad_level_1026_1205.txt'):
    if l[0] == '#': continue
    d, c, a_, ad, cost, imp, clk = l.strip().split(','); x = R[c][d]; x[0] += int(cost); x[1] += int(imp); x[2] += int(clk)
OB = collections.defaultdict(dict)
for f in sorted(glob.glob('scripts/daily/o1*/orders_by_product_*.txt')):
    for l in open(f):
        if l[0] == '#': continue
        q = l.strip().split(',')
        if len(q) >= 6 and q[0][:5] == '2026-' and q[2].isdigit(): OB[q[1]][q[0]] = (int(q[2]), int(q[5]))
def st(n, camp, days):
    k = 'u' + days[0] + days[-1]; WIN[k] = days; N, DC, Q, K = agg(days, k); gp = N.get(n, 0) - K.get(n, 0); a = A(days, n)
    c = sum(R[camp].get(d, [0, 0, 0])[2] for d in days); i = sum(R[camp].get(d, [0, 0, 0])[1] for d in days); o = sum(OB[n].get(d, (0, 0))[0] for d in days); q = sum(OB[n].get(d, (0, 0))[1] for d in days)
    return dict(gp=gp, a=a, c=c, i=i, o=o, q=q)
ITEMS = (('伸縮ガラスクリーナー', '伸縮ガラスクリーナー'), ('ナノガラス脱毛パッド', 'ナノガラス脱毛パッド'), ('2WAY防眩サンバイザー', '2WAY防眩サンバイザー'), ('W固定スマホ車載ホルダー', 'W固定スマホ車載ホルダー'), ('スマートノーズEMS美顔器', 'スマートノーズEMS美顔器v2'),
         ('4-in-1マルチクリーナー', '4-in-1マルチクリーナー'), ('クリアビューレインガードフィルム', 'クリアビューレインガードフィルムv2'), ('ワイド水切りワイパー', 'ワイド水切りワイパー'), ('快適マジックインソール', '快適マジックインソール v3'),
         ('ナノガラス爪やすり', 'ナノガラス爪やすり'), ('360°マルチクリップ車載スマホホルダー', '360°マルチクリップ車載スマホホルダー'), ('ワイパーリフレッシュツール', 'ワイパーリフレッシュツール'))
D7, D3, P7 = ALLD[-7:], ALLD[-3:], ALLD[-14:-7]
out = []
def P(s=''): print(s); out.append(s)
P(f'■ 商品ごとの「1人呼ぶ値段 ↔ 呼んだ1人から残る粗利」（7日 {D7[0][5:]}〜{D7[-1][5:]}｜3日 {D3[0][5:]}〜{D3[-1][5:]}｜その前の7日 {P7[0][5:]}〜{P7[-1][5:]}）')
for n, camp in ITEMS:
    s = []
    for lab, ds in (('7日', D7), ('3日', D3), ('前7日', P7)):
        t = st(n, camp, ds)
        if not t['c'] or not t['a']: s.append(f'{lab} —'); continue
        s.append(f"{lab} 呼ぶ値段 {t['a']/t['c']:.0f}円 ↔ 残る粗利 {t['gp']/t['c']:.0f}円（倍率 {t['gp']/t['a']:.2f}・利益 {(t['gp']-t['a'])/len(ds):+,.0f}/日・{t['o']}注文 {t['q']}個・買う人 {t['o']/t['c']:.2%}・1注文の粗利 {t['gp']/max(1,t['o']):,.0f}・クリック率 {t['c']/t['i']:.2%}・CPM {t['a']/t['i']*1000:,.0f}）")
    P(f'  {n}: ' + '｜'.join(s))
# 伸縮ガラスクリーナー: 広告セット別（Meta 購入）
PUR = {}
for f_ in sorted(glob.glob('scripts/daily/o1*/ad_purchase_*.txt')):
    for l in open(f_):
        if l[0] == '#': continue
        q = l.strip().split(',')
        if len(q) == 8 and q[0][:5] == '2026-': PUR[(q[0], q[1], q[2], q[3])] = (int(q[4]), int(q[5]), int(q[6]), int(q[7]))
def asum(camp, aset, days): v = [x for (d_, c_, a_, ad_), x in PUR.items() if c_ == camp and a_ == aset and d_ in days]; return [sum(x[i] for x in v) for i in range(4)]
import math
P('■ 伸縮ガラスクリーナー: 広告セット別（Meta の購入計上・確定値で上書き）')
for lab, days in (('14日', ALLD[-14:]), ('7日', D7), ('4日（広告C を足してから 12/02〜05）', ALLD[-4:]), ('2日（予算を下げてから 12/04〜05）', ALLD[-2:])):
    a_, b_ = asum('伸縮ガラスクリーナー', '伸縮ガラスクリーナー', days), asum('伸縮ガラスクリーナー', '伸縮ガラスクリーナー sabu', days)
    r = (a_[3] / a_[0]) / (b_[3] / b_[0]) if a_[3] and b_[3] else 0; se = math.sqrt(1 / max(1, a_[3]) + 1 / max(1, b_[3]))
    P(f"  {lab}: 主 広告費 {a_[0]:,}・クリック1回 {a_[0]/a_[2]:.0f}円・購入 {a_[3]}（1万円あたり {a_[3]/a_[0]*1e4:.2f}）／sabu {b_[0]:,}・{b_[0]/b_[2]:.0f}円・{b_[3]}（{b_[3]/b_[0]*1e4:.2f}）→ 主÷sabu {r:.2f}（幅 {r*math.exp(-1.96*se):.2f}〜{r*math.exp(1.96*se):.2f}）")
P('  日ごと（Shopify の注文・倍率・広告費）: ' + '・'.join(f"{d[5:]} {OB['伸縮ガラスクリーナー'].get(d,(0,0))[0]}注文・{st('伸縮ガラスクリーナー','伸縮ガラスクリーナー',[d])['gp']/A([d],'伸縮ガラスクリーナー'):.2f}・{A([d],'伸縮ガラスクリーナー'):,.0f}" for d in ALLD[-10:]))
for n, camp in (('2WAY防眩サンバイザー', '2WAY防眩サンバイザー'), ('ナノガラス脱毛パッド', 'ナノガラス脱毛パッド'), ('360°マルチクリップ車載スマホホルダー', '360°マルチクリップ車載スマホホルダー')):
    P(f'  {n} 日ごと（注文・倍率・広告費・クリック1回）: ' + '・'.join(f"{d[5:]} {OB[n].get(d,(0,0))[0]}注文・{st(n,camp,[d])['gp']/A([d],n):.2f}・{A([d],n):,.0f}・{R[camp][d][0]/max(1,R[camp][d][2]):.0f}円" for d in ALLD[-9:] if A([d], n)))
# ナノガラス爪やすり: 1注文9個を1個と数えた「残る粗利」
t = st('ナノガラス爪やすり', 'ナノガラス爪やすり', D7); unit = g['PRICE']['ナノガラス爪やすり'] - g['COST']['ナノガラス爪やすり']
big = [o for o in json.load(open('scripts/daily/o1205/bands_vip_1205_raw.json'))['data']['vip']['nodes'] if any(l['product']['id'].endswith('/15581127475442') and l['quantity'] >= 5 for l in o['lineItems']['nodes'])][0]
bt = int(float(big['currentTotalPriceSet']['shopMoney']['amount'])); gp1 = t['gp'] - (bt - 9 * g['COST']['ナノガラス爪やすり']) + unit
P(f"■ ナノガラス爪やすり（7日）: 呼ぶ値段 {t['a']/t['c']:.0f}円 ↔ 残る粗利 {t['gp']/t['c']:.0f}円｜1注文9個を1個と数えると 残る粗利 {gp1/t['c']:.0f}円（倍率 {gp1/t['a']:.2f}）")
open('scripts/daily/ic1206/moves/unit_1206.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
