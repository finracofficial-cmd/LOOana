# -*- coding: utf-8 -*-
"""12/22 15時台 ユーザー「今日新商品出すのもよくないのかなー」
①お店の調子が悪い日に出した新商品は当たりにくいか（7/17〜12/09 に初めて出した商品・firstcv_1213 の一覧と同じ）
②1人呼ぶ値段が高い今、止める線（粗利×1.5）までに来る人の数と、良い商品を取りこぼす確率（計算上の目安）
新しい取得なし。出力 launch_day_1222.txt"""
import os, re, csv, sys, collections, datetime, math, statistics as st
R = '/home/user/LOOana/'; H = R + 'scripts/daily/ic1222/feel/'; os.chdir(R)
# 新商品の一覧は firstcv_1213.txt（出した日・当たりの週）を読む
rows = []
for l in open(R + 'scripts/daily/ic1213/firstcv/firstcv_1213.txt', encoding='utf-8'):
    m = re.match(r'\s+(\S.*?)｜.*?出した日 (\d\d-\d\d)', l)
    if m: w = re.search(r'当たりの週 (\d+)', l); rows.append(dict(x=m.group(1), L='2026-' + m.group(2), hw=int(w.group(1)) if w else 0))
assert len(rows) == 46 and sum(r['hw'] > 0 for r in rows) == 11, (len(rows), sum(r['hw'] > 0 for r in rows))
src = open(R + 'scripts/product_tabs.py', encoding='utf-8').read()
g = dict(csv=csv, sys=sys, collections=collections, datetime=datetime, SALES=R + 'data/daily/daily_sales.csv', AD=R + 'data/daily/daily_ad.csv', SNAP=R + 'data/budget-snapshots.csv', INTO=None)
exec(src[src.index('COST = {'):src.index('# ---- スタイル ----')], g); exec(src[src.index('def _mixed_qty'):src.index('def block(')], g)
D = lambda s, k: (datetime.date.fromisoformat(s) + datetime.timedelta(k)).isoformat()
gp = collections.defaultdict(float); ad = collections.defaultdict(float); PS = {}
for n in g['S']:
    PS[n] = {r['date']: r for r in g['series'](n)}
    for d, r in PS[n].items(): gp[d] += r['sales'] - (r['cost'] or 0)
for r in csv.DictReader(open(R + 'data/daily/daily_ad.csv', encoding='utf-8')): ad[r['date']] += float(r['cost'])
ratio = {d: gp[d] / ad[d] for d in ad if ad[d] > 20000}
def rel(d):   # その日の店の倍率 ÷ 前後7日ずつの真ん中（季節の動きを消す）
    w = [ratio[D(d, k)] for k in range(-7, 8) if k and D(d, k) in ratio]; return ratio[d] / st.median(w) if d in ratio and len(w) >= 8 else None
out = []; O = out.append; X = []
for r in rows:
    L = r['L']
    if L > '2026-12-09': continue
    pre = [rel(D(L, -k)) for k in (1, 2)]; on = [rel(D(L, k)) for k in (0, 1)]
    if None in pre or None in on: continue
    p = PS.get(r['x'], {}); d14 = [D(L, k) for k in range(14) if D(L, k) in p and p[D(L, k)]['ad'] >= 500]
    a = sum(p[d]['ad'] for d in d14); gg = sum(p[d]['sales'] - (p[d]['cost'] or 0) for d in d14)
    X.append(dict(x=r['x'], L=L, pre=st.mean(pre), on=st.mean(on), hit=r['hw'] > 0, r14=gg / a if a else 0, a=a, g=gg))
O(f'■ ① 新商品 {len(X)}本（7/17〜12/09 に初めて出した）: お店の調子（倍率 ÷ 前後7日の真ん中）で分けた当たりの数')
for lab, key in (('出す前の2日', 'pre'), ('出した日と翌日', 'on')):
    X.sort(key=lambda r: r[key]); h = len(X) // 2; lo, hi = X[:h], X[h:]
    for nm, z in (('悪かった側', lo), ('良かった側', hi)):
        O(f"  {lab}が{nm} {len(z)}本: 店の倍率 {min(r[key] for r in z):.2f}〜{max(r[key] for r in z):.2f}倍｜当たり {sum(r['hit'] for r in z)}本｜最初の14日の倍率（合計）{sum(r['g'] for r in z)/sum(r['a'] for r in z):.2f}・真ん中 {st.median(r['r14'] for r in z):.2f}")
O('  当たりの商品: ' + '・'.join(f"{r['x']}（{r['L'][5:]}・前2日 {r['pre']:.2f}・当日と翌日 {r['on']:.2f}）" for r in sorted(X, key=lambda r: r['L']) if r['hit']))
pc = lambda k, m: sum(math.exp(-m) * m ** i / math.factorial(i) for i in range(k + 1))
O(''); O('■ ② 3,980円・粗利 3,000円の商品を、止める線（粗利×1.5＝4,500円）まで試したとき')
for cpc, lab in ((135, '12月の新しい広告の1人呼ぶ値段'), (110, '新しい広告のふつう（11/1〜12/15）'), (88, '11/18〜24 のアカウント')):
    n = 4500 / cpc; O(f"  1人 {cpc}円（{lab}）: 来る人 {n:.0f}人・注文0になる確率 来た100人の注文が 6件の商品 {pc(0, n*.06):.0%}・5件 {pc(0, n*.05):.0%}・3件（店のふつう）{pc(0, n*.03):.0%}｜倍率 1.25 に要る来た100人の注文 {cpc*1.25/3000*100:.1f}件・1.5 に {cpc*1.5/3000*100:.1f}件")
open(H + 'launch_day_1222.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
