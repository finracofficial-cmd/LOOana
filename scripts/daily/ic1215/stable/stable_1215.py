# -*- coding: utf-8 -*-
"""12/15 09時台 ユーザー「利益を安定させる為には何が必要か」
data/daily の実測だけで、①日々の利益のぶれの大きさ ②どの商品がぶれを作っているか ③週ごとの流れ（ぶれではない下がり）を出す。
窓は 11/16〜12/13 の28日（12/14 は Meta の障害で配信が止まった日なので外す）。"""
import csv, sys, math, collections, datetime, statistics as st
R = '/home/user/LOOana/'
src = open(R + 'scripts/product_tabs.py').read()
g = dict(csv=csv, sys=sys, collections=collections, datetime=datetime, SALES=R + 'data/daily/daily_sales.csv', AD=R + 'data/daily/daily_ad.csv', SNAP=R + 'data/budget-snapshots.csv', INTO=None)
exec(src[src.index('COST = {'):src.index('# ---- スタイル ----')], g); exec(src[src.index('def _mixed_qty'):src.index('def block(')], g)
NET = collections.defaultdict(int); AD = collections.defaultdict(float)
for r in csv.DictReader(open(R + 'data/daily/daily_sales.csv')): NET[r['date']] += int(r['gross']) - int(r['disc'])
for r in csv.DictReader(open(R + 'data/daily/daily_ad.csv')): AD[r['date']] += float(r['cost'])
ORD = {r['date']: int(r['orders']) for r in csv.DictReader(open(R + 'data/daily/daily_order_bands.csv'))}
PP = {n: {r['date']: r for r in g['series'](n)} for n in g['S']}
CO = collections.defaultdict(float)
for n in PP:
    for d, r in PP[n].items(): CO[d] += r['cost'] or 0
D0, D1 = datetime.date(2026, 11, 16), datetime.date(2026, 12, 13)
days = [(D0 + datetime.timedelta(k)).isoformat() for k in range((D1 - D0).days + 1)]
P = {d: NET[d] - CO[d] - AD[d] for d in days}
for d in days: assert d in ORD and AD[d] > 0, d
out = []
pv = [P[d] for d in days]; m = st.mean(pv); s = st.pstdev(pv)
rt = [(NET[d] - CO[d]) / AD[d] for d in days]
ov = [ORD[d] for d in days]
out.append(f'■ 店全体（{days[0]}〜{days[-1]}・{len(days)}日）')
out.append(f'  1日の利益: 平均 {m:,.0f}・標準偏差 {s:,.0f}（±{s/m:.0%}）・最小 {min(pv):,.0f}（{days[pv.index(min(pv))]}）・最大 {max(pv):,.0f}（{days[pv.index(max(pv))]}）・赤字の日 {sum(1 for v in pv if v < 0)}')
out.append(f'  1日の注文: 平均 {st.mean(ov):.1f}・標準偏差 {st.pstdev(ov):.1f}（数の少なさだけなら √平均 {math.sqrt(st.mean(ov)):.1f}・比 {st.pstdev(ov)/math.sqrt(st.mean(ov)):.2f}）')
out.append(f'  倍率: 平均 {st.mean(rt):.2f}・ぶれ ±{st.pstdev(rt)/st.mean(rt):.0%} → 利益のぶれは倍率のぶれの {(s/m)/(st.pstdev(rt)/st.mean(rt)):.1f}倍（理屈では 倍率÷(倍率−1) ＝ {st.mean(rt)/(st.mean(rt)-1):.1f}倍）')
wk = [days[i:i+7] for i in range(0, len(days), 7)]
out.append('  7日ずつの利益/日: ' + '・'.join(f"{w[0][5:]}〜 {st.mean(P[d] for d in w):,.0f}" for w in wk) + f'（7日平均どうしのぶれ ±{st.pstdev([st.mean(P[d] for d in w) for w in wk])/m:.0%}）')
# 長い流れ（ぶれではない動き）: 10/05〜 の7日ずつ
L0 = datetime.date(2026, 9, 28)
ld = [(L0 + datetime.timedelta(k)).isoformat() for k in range((D1 - L0).days + 1)]
lw = [ld[i:i+7] for i in range(0, len(ld), 7) if len(ld[i:i+7]) == 7]
out.append('■ 7日ずつの利益/日と倍率（9/28〜）')
for w in lw:
    pp = sum(NET[d] - CO[d] - AD[d] for d in w) / 7; r = sum(NET[d] - CO[d] for d in w) / sum(AD[d] for d in w)
    big = sum(1 for n in PP if sum((PP[n][d]['profit'] or 0) for d in w if d in PP[n]) / 7 >= 10000)
    out.append(f"  {w[0][5:]}〜{w[-1][5:]}  利益 {pp:9,.0f}/日・倍率 {r:.2f}・広告費 {sum(AD[d] for d in w)/7:9,.0f}/日・1万円/日以上の商品 {big}本")
# 商品ごと: ぶれへの寄与（cov(Pi, P)/var(P)）
out.append('■ 商品ごと（28日）: 平均の利益/日・1日のぶれ・店のぶれへの寄与（寄与の合計＝100%）')
tot = {d: P[d] for d in days}
rows = []; acc = collections.defaultdict(float)
for n in PP:
    v = {d: (PP[n][d]['profit'] or 0) if d in PP[n] else 0 for d in days}
    if not any(v.values()): continue
    for d in days: acc[d] += v[d]
    mv = st.mean(v.values()); sv = st.pstdev(v.values())
    cov = sum((v[d] - mv) * (tot[d] - m) for d in days) / len(days)
    rows.append((n, mv, sv, cov / s**2, st.mean([(PP[n][d]['qty'] or 0) if d in PP[n] else 0 for d in days])))
rest = {d: tot[d] - acc[d] for d in days}   # 商品に配らない広告費（カタログ全部（テスト）など）
mr = st.mean(rest.values()); covr = sum((rest[d] - mr) * (tot[d] - m) for d in days) / len(days)
rows.append(('（カタログ全部（テスト）など商品に配らない広告費）', mr, st.pstdev(rest.values()), covr / s**2, 0))
rows.sort(key=lambda x: -x[3])
for n, mv, sv, c, q in rows:
    if abs(c) >= 0.01 or abs(mv) >= 3000:
        out.append(f"  {n[:26]:26s} 利益 {mv:+8,.0f}/日・ぶれ ±{sv:7,.0f}・1日 {q:4.1f}個・寄与 {c:+.0%}")
out.append(f"  （寄与の合計 {sum(r[3] for r in rows):.0%}）")
# 理屈: 1日の利益のぶれ ≒ (1/√注文) × 倍率/(倍率−1)
out.append('■ 計算上の1日の利益のぶれ（注文の数だけで出る分＝最低限のぶれ）')
for r in (1.36, 1.5, 1.7, 2.0):
    out.append(f"  倍率 {r:.2f}: " + '・'.join(f"注文 {N}件/日 ±{r/(r-1)/math.sqrt(N):.0%}" for N in (50, 70, 100, 140)))
open('stable_1215.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
