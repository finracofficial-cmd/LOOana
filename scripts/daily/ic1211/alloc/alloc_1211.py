# -*- coding: utf-8 -*-
"""12/11 09時台 ユーザー「ガラスクリーナーは sub に広告費回した方が良くない？今後は複数広告セットあるならその配分も案内して」
同じ商品の広告セットどうしを週ごとに並べる: 広告費/日・1人呼ぶ値段（Meta）・印つきの注文と売上（Shopify utm_content）・売上÷広告費。
週は月曜始まり（Shopify の TIMESERIES week）。12/07 の週は 12/10 までの4日。"""
import json, collections, datetime, os, math
os.chdir('/home/user/LOOana')
R = collections.defaultdict(lambda: collections.defaultdict(lambda: [0, 0, 0]))
for l in open('scripts/daily/o1210/ad_level_1026_1210.txt'):
    if l[0] == '#': continue
    d, c, a_, ad, cost, imp, clk = l.strip().split(','); x = R[(c, a_)][d]; x[0] += int(cost); x[1] += int(imp); x[2] += int(clk)
U = json.load(open('scripts/daily/ic1211/alloc/utm_week_1026_1210_raw.json'))
def wk(d): dd = datetime.date.fromisoformat(d); return (dd - datetime.timedelta(days=dd.weekday())).isoformat()
SETS = {'glass': ('伸縮ガラスクリーナー', (('伸縮ガラスクリーナー', '主', ('52565416390412', '52590122221812', '52585522589612', '52585522590812', '52585513475212')), ('伸縮ガラスクリーナー sabu', 'sabu', ('52574893796212',)))),
        'wfix': ('W固定スマホ車載ホルダー', (('W固定スマホ車載ホルダー', '主', ('52575817432012', '52575817434812', '52550574687012')), ('W固定スマホ車載ホルダー -sab', '-sab', ('52576417698612',))))}
out = []
def P(s=''): print(s); out.append(s)
for key, (camp, sets) in SETS.items():
    rows = U[key]['rows']; weeks = sorted({r['week'] for r in rows})
    P(f'■ {camp}: 週ごと（月曜始まり）｜広告セット: 広告費/日・1人呼ぶ値段・見せる値段・クリック率・印つきの注文（来た100人あたり）・売上÷広告費')
    tot = {lab: [0, 0, 0, 0, 0.0] for _, lab, _ in sets}; wins = 0; nw = 0
    for w in weeks:
        line = []; rr = {}
        for aset, lab, ids in sets:
            days = [d for d in R[(camp, aset)] if wk(d) == w]
            c = sum(R[(camp, aset)][d][0] for d in days); i = sum(R[(camp, aset)][d][1] for d in days); k = sum(R[(camp, aset)][d][2] for d in days)
            o = sum(r['orders'] for r in rows if r['week'] == w and r['order_utm_content'] in ids); s = sum(r['gross_sales'] + r['discounts'] for r in rows if r['week'] == w and r['order_utm_content'] in ids)
            if not k: line.append(f'{lab} —'); continue
            rr[lab] = (c / k, s / c); t = tot[lab]
            if w >= '2026-11-23': t[0] += c; t[1] += i; t[2] += k; t[3] += o; t[4] += s
            line.append(f"{lab} {c/len(days):,.0f}円/日・{c/k:.0f}円・{c/i*1000:,.0f}円・{k/i*100:.2f}%・{o}件（{o/k*100:.2f}）・{s/c:.2f}")
        P(f"  {w[5:]}〜: " + '｜'.join(line))
    labs = [lab for _, lab, _ in sets]; a, b = tot[labs[0]], tot[labs[1]]
    P(f"  11/23〜12/10 の合計: {labs[0]} 1人呼ぶ値段 {a[0]/a[2]:.0f}円・注文 {a[3]}（広告費1万円あたり {a[3]/a[0]*1e4:.2f}件）・売上÷広告費 {a[4]/a[0]:.2f}｜{labs[1]} {b[0]/b[2]:.0f}円・{b[3]}（{b[3]/b[0]*1e4:.2f}件）・{b[4]/b[0]:.2f}")
    r = (a[3] / a[0]) / (b[3] / b[0]); se = math.sqrt(1 / a[3] + 1 / b[3])
    P(f"    → 広告費あたりの注文の比（{labs[0]} ÷ {labs[1]}）{r:.2f}（偶然のぶれを含めた幅 {r*math.exp(-2*se):.2f}〜{r*math.exp(2*se):.2f}）")
    P('')
# 寄せた先の1人呼ぶ値段は、広告費が多い日に高くなるか（日ごと・11/18〜12/10）
P('■ 寄せた先は、広告費を増やしても安いままか（日ごと 11/18〜12/10: その広告セットの広告費が多い半分の日 ↔ 少ない半分の日）')
for camp, aset in (('伸縮ガラスクリーナー', '伸縮ガラスクリーナー sabu'), ('伸縮ガラスクリーナー', '伸縮ガラスクリーナー'), ('W固定スマホ車載ホルダー', 'W固定スマホ車載ホルダー -sab'), ('W固定スマホ車載ホルダー', 'W固定スマホ車載ホルダー')):
    ds = sorted(d for d in R[(camp, aset)] if '2026-11-18' <= d <= '2026-12-10'); v = sorted(ds, key=lambda d: R[(camp, aset)][d][0]); h = len(v) // 2
    lo, hi = v[:h], v[h:]
    f = lambda xs: (sum(R[(camp, aset)][d][0] for d in xs) / len(xs), sum(R[(camp, aset)][d][0] for d in xs) / sum(R[(camp, aset)][d][2] for d in xs))
    P(f"  {aset}: 少ない日 平均 {f(lo)[0]:,.0f}円/日・1人 {f(lo)[1]:.0f}円｜多い日 平均 {f(hi)[0]:,.0f}円/日・1人 {f(hi)[1]:.0f}円")
open('scripts/daily/ic1211/alloc/alloc_1211.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')

# 7週の合計（10/26〜12/10）と直近14日（11/27〜12/10 は utm_content_1127_1210_raw.json）
out2 = []
def P2(s=''): print(s); out2.append(s)
P2('')
P2('■ 7週の合計（10/26〜12/10）: 来た100人あたりの注文・広告費1万円あたりの注文・売上÷広告費（印つきの注文）')
for key, (camp, sets) in SETS.items():
    rows = U[key]['rows']; T = {}
    for aset, lab, ids in sets:
        days = [d for d in R[(camp, aset)] if '2026-10-26' <= d <= '2026-12-10']
        c = sum(R[(camp, aset)][d][0] for d in days); k = sum(R[(camp, aset)][d][2] for d in days)
        o = sum(r['orders'] for r in rows if r['order_utm_content'] in ids); s = sum(r['gross_sales'] + r['discounts'] for r in rows if r['order_utm_content'] in ids)
        T[lab] = (c, k, o, s); P2(f"  {camp} {lab}: 広告費 {c:,}・クリック {k:,}（1人 {c/k:.0f}円）・注文 {o}（来た100人に {o/k*100:.2f}件・1万円あたり {o/c*1e4:.2f}件）・売上÷広告費 {s/c:.2f}")
    (la, a), (lb, b) = list(T.items())
    r1 = (a[2] / a[1]) / (b[2] / b[1]); r2 = (a[2] / a[0]) / (b[2] / b[0]); se = math.sqrt(1 / a[2] + 1 / b[2])
    P2(f"    → 来た人の買い方の比（{la} ÷ {lb}）{r1:.2f}（幅 {r1*math.exp(-2*se):.2f}〜{r1*math.exp(2*se):.2f}）｜広告費あたりの注文の比 {r2:.2f}（幅 {r2*math.exp(-2*se):.2f}〜{r2*math.exp(2*se):.2f}）")
    wk_better = sum(1 for w in sorted({r['week'] for r in rows}) if (lambda f: f(sets[1]) > f(sets[0]))(lambda st_: (sum(r['gross_sales'] + r['discounts'] for r in rows if r['week'] == w and r['order_utm_content'] in st_[2]) / max(1, sum(R[(camp, st_[0])][d][0] for d in R[(camp, st_[0])] if wk(d) == w)))))
    P2(f"    → 売上÷広告費で {lb} が上だった週: 7週のうち {wk_better}週")
open('scripts/daily/ic1211/alloc/alloc_1211.txt', 'a', encoding='utf-8').write('\n'.join(out2) + '\n')
