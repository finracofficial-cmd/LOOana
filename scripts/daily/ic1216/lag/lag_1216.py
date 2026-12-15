# -*- coding: utf-8 -*-
"""12/16 ユーザー「広告費は前日とか7日のパフォーマンス見ながら毎日動かせば実態に沿った調整できるくない？いまだとディレイがある気がする」
商品ごとの1日の倍率（(実売−原価)÷広告費）が、翌日の倍率をどれだけ言い当てるか: 前日だけ／直近3日／直近7日（広告費で重みづけ）。
11/01〜12/15・広告費が1日 3,000円以上の日だけ・商品の平均を引いてから相関（商品の差ではなく、その商品の中で上下を当てられるか）。数字は data/daily から（w1215.py の積み直し関数）"""
import io, contextlib, statistics as st, math, collections, os
os.chdir('/home/user/LOOana')
g = {}
with contextlib.redirect_stdout(io.StringIO()): exec(open('scripts/daily/w1215.py').read(), g)
WIN, agg, A, ALLD = g['WIN'], g['agg'], g['A'], g['ALLD']
days = [d for d in ALLD if '2026-10-25' <= d <= '2026-12-15']
day = {}
for d in days:
    WIN['y' + d] = [d]; N, DC, Q, K = agg([d], 'y' + d); day[d] = (N, K)
names = set()
for d in days: names |= set(day[d][0])
R = collections.defaultdict(dict)   # R[n][d] = (粗利, 広告費)
for n in names:
    for d in days:
        a = A([d], n)
        if a: R[n][d] = (day[d][0].get(n, 0) - day[d][1].get(n, 0), a)
def ratio(n, ds):
    x = [R[n][d] for d in ds if d in R[n]]; a = sum(v[1] for v in x)
    return None if a < 3000 * len(ds) * 0.6 or len(x) < len(ds) else sum(v[0] for v in x) / a
rows = []
for n in R:
    ds = sorted(R[n])
    for i, d in enumerate(days):
        if d < '2026-11-01' or d not in R[n] or R[n][d][1] < 3000: continue
        j = days.index(d); prev1 = days[j-1:j]; prev3 = days[j-3:j]; prev7 = days[j-7:j]
        y = R[n][d][0] / R[n][d][1]; p1, p3, p7 = ratio(n, prev1), ratio(n, prev3), ratio(n, prev7)
        if None in (p1, p3, p7): continue
        rows.append((n, d, y, p1, p3, p7))
by = collections.defaultdict(list)
for r in rows: by[r[0]].append(r)
keep = {n for n, v in by.items() if len(v) >= 15}
rows = [r for r in rows if r[0] in keep]
def corr(xs, ys):
    mx, my = st.mean(xs), st.mean(ys); sx = math.sqrt(sum((x - mx) ** 2 for x in xs)); sy = math.sqrt(sum((y - my) ** 2 for y in ys)); return sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sx / sy
mu = {n: st.mean(r[2] for r in by[n]) for n in keep}
out = [f'# 対象: {len(keep)}商品・{len(rows)}日（11/01〜12/15・その日の広告費 3,000円以上・前7日もそろう日）']
ys = [r[2] - mu[r[0]] for r in rows]
for lab, k in (('前日だけ', 3), ('直近3日', 4), ('直近7日', 5)):
    xs = [r[k] - mu[r[0]] for r in rows]; err = st.mean(abs(r[2] - r[k]) for r in rows)
    out.append(f'{lab}: 翌日の倍率との相関（商品の平均を引いて）{corr(xs, ys):+.2f}・外れ幅の平均 {err:.2f}')
# 前日が悪かった日（前日 < 1.25 かつ 直近7日 >= 1.4）の翌日
bad = [r for r in rows if r[3] < 1.25 and r[5] >= 1.4]; good = [r for r in rows if r[3] >= 1.8 and r[5] < 1.6]
out.append(f'前日 1.25 未満・7日 1.4 以上だった翌日（{len(bad)}回）: 翌日の倍率の平均 {st.mean(r[2] for r in bad):.2f}・中央値 {st.median(r[2] for r in bad):.2f}・1.25 以上に戻った割合 {sum(r[2] >= 1.25 for r in bad)/len(bad):.0%}（前日の平均 {st.mean(r[3] for r in bad):.2f}・7日の平均 {st.mean(r[5] for r in bad):.2f}）')
out.append(f'前日 1.8 以上・7日 1.6 未満だった翌日（{len(good)}回）: 翌日の倍率の平均 {st.mean(r[2] for r in good):.2f}・中央値 {st.median(r[2] for r in good):.2f}・1.5 以上だった割合 {sum(r[2] >= 1.5 for r in good)/len(good):.0%}（前日の平均 {st.mean(r[3] for r in good):.2f}・7日の平均 {st.mean(r[5] for r in good):.2f}）')
# 1日の倍率のぶれ（同じ商品の中）
sd = st.mean(st.pstdev([r[2] for r in by[n]]) / mu[n] for n in keep)
out.append(f'1日の倍率の上下（同じ商品の中・標準偏差÷平均の平均）±{sd:.0%}')
for n in sorted(keep, key=lambda n: -len(by[n])): out.append(f'  {n}: {len(by[n])}日・平均 {mu[n]:.2f}・±{st.pstdev([r[2] for r in by[n]])/mu[n]:.0%}・前日→翌日の相関 {corr([r[3]-mu[n] for r in by[n]], [r[2]-mu[n] for r in by[n]]):+.2f}・7日→翌日 {corr([r[5]-mu[n] for r in by[n]], [r[2]-mu[n] for r in by[n]]):+.2f}')
open('scripts/daily/ic1216/lag/lag_1216.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
