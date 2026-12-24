# -*- coding: utf-8 -*-
"""12/24 ユーザー「1日毎に予算を変更するのは普通？…最適解おしえて」
うちの数字で: 直近1日・2日・3日・5日・7日・14日の倍率のどれが「そのあとの3日」の倍率をいちばん当てるか（11/08〜12/21 の朝・商品ごと・1日の広告費 3,000円以上）。
あわせて、広告セットの予算を何日おきに動かしてきたか（budget-snapshots.csv の差分）。新しい取得なし。"""
import io, contextlib, csv, collections, datetime, statistics as st, math, os, pickle
os.chdir('/home/user/LOOana')
g = {}
with contextlib.redirect_stdout(io.StringIO()): exec(open('scripts/daily/w1223.py', encoding='utf-8').read(), g)
WIN, agg, A, ALLD = g['WIN'], g['agg'], g['A'], g['ALLD']
days = [d for d in ALLD if '2026-10-25' <= d <= '2026-12-23' and d != '2026-12-14']
day = {}
for d in days:
    WIN['y' + d] = [d]; N, DC, Q, K = agg([d], 'y' + d); day[d] = (N, K)
R = collections.defaultdict(dict)
for n in {n for d in days for n in day[d][0]}:
    for d in days:
        a = A([d], n)
        if a: R[n][d] = (day[d][0].get(n, 0) - day[d][1].get(n, 0), a)
def ratio(n, ds):
    x = [R[n][d] for d in ds if d in R[n]]
    if len(x) < len(ds): return None
    a = sum(v[1] for v in x); return None if a < 3000 * len(ds) else sum(v[0] for v in x) / a
out = []; W = (1, 2, 3, 5, 7, 14); rows = []
for n in R:
    for j, d in enumerate(days):
        if d < '2026-11-08' or j + 3 > len(days) or j < 14: continue
        y = ratio(n, days[j:j+3]); p = [ratio(n, days[j-w:j]) for w in W]
        if y is None or None in p: continue
        rows.append((n, d, y, p))
cnt = collections.Counter(r[0] for r in rows); rows = [r for r in rows if cnt[r[0]] >= 10]
out.append(f'# ① 何日分を見て決めると、そのあとの3日の倍率を当てられるか（{len(set(r[0] for r in rows))}商品・のべ{len(rows)}日・11/08〜12/21 の朝・12/14 を除く）')
mu = st.mean(r[2] for r in rows)
def corr(x, y):
    a, b = st.mean(x), st.mean(y); return sum((i-a)*(k-b) for i, k in zip(x, y)) / math.sqrt(sum((i-a)**2 for i in x) * sum((k-b)**2 for k in y))
for i, w in enumerate(W):
    out.append(f'  直近{w}日: 外れ幅の平均 {st.mean(abs(r[2]-r[3][i]) for r in rows):.2f}・相関 {corr([r[3][i] for r in rows],[r[2] for r in rows]):+.2f}')
out.append(f'  （何も見ずに「全部 {mu:.2f}」と置く: 外れ幅 {st.mean(abs(r[2]-mu) for r in rows):.2f}）')
def grp(lab, f):
    v = [r[2] for r in rows if f(r)]
    if v: out.append(f'  {lab}: のべ{len(v)}日 → そのあとの3日 平均 {st.mean(v):.2f}・1.25 以上 {sum(x>=1.25 for x in v)/len(v):.0%}')
out.append('# ② 前日の良し悪し × 7日の良し悪し → そのあとの3日')
grp('7日 1.25 以上・前日 1.25 未満', lambda r: r[3][4] >= 1.25 and r[3][0] < 1.25)
grp('7日 1.25 以上・前日 1.25 以上', lambda r: r[3][4] >= 1.25 and r[3][0] >= 1.25)
grp('7日 1.25 未満・前日 1.25 以上', lambda r: r[3][4] < 1.25 and r[3][0] >= 1.25)
grp('7日 1.25 未満・前日 1.25 未満', lambda r: r[3][4] < 1.25 and r[3][0] < 1.25)
# ③ 予算を動かした回数
S = collections.OrderedDict()
for r in csv.DictReader(open('data/budget-snapshots.csv', encoding='utf-8')):
    S.setdefault(r['snapshot_date'], {})[(r['campaign'], r['adset'])] = int(float(r['daily_budget'] or 0))
ch = collections.defaultdict(list); prev = None
for sd, m in S.items():
    if prev is not None:
        for k, v in m.items():
            if k in prev and prev[k] and v and prev[k] != v: ch[sd[:10]].append((k, prev[k], v))
    prev = m
out.append('# ③ 日予算の金額を動かした回数（止めた・出したは除く）')
for a, b, lab in (('2026-11-13', '2026-12-15', '毎日版の前（2日あける）'), ('2026-12-16', '2026-12-24', '毎日版')):
    nd = (datetime.date.fromisoformat(b) - datetime.date.fromisoformat(a)).days + 1
    c = [x for d, v in ch.items() if a <= d <= b for x in v]
    big = sum(abs(v/p-1) > .21 for _, p, v in c)
    out.append(f'  {lab} {a[5:]}〜{b[5:]}: {len(c)}回／{nd}日（1日 {len(c)/nd:.1f}回）・2割を超えた {big}回')
per = collections.Counter(k for d, v in ch.items() if '2026-12-16' <= d <= '2026-12-24' for k, _, _ in v)
out.append('  毎日版の9日で動かした回数: ' + '・'.join(f'{k[1]} {c}回' for k, c in per.most_common(10)))
open('scripts/daily/ic1224/freq/freq_1224.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
