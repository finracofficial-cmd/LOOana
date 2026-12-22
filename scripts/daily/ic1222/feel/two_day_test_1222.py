# -*- coding: utf-8 -*-
"""12/22 15時台 「この2日悪い」は、その後を言い当てるか（data/daily だけ・新しい取得なし）。
商品×日（10/01〜12/18 の朝）を、直前2日の倍率・直前7日の倍率・直前7日の赤字の日数で分けて、その朝からの3日・7日の倍率を並べる。
・倍率＝粗利÷広告費（商品の全部の注文）。広告費 2,000円/日以上の日だけ。続いた日は重なるので、日数より商品の数を見る。
・出して14日以内（その広告の開始から）と、それより長い商品を分ける。出力 two_day_test_1222.txt"""
import csv, sys, collections, datetime, math
R = '/home/user/LOOana/'; H = R + 'scripts/daily/ic1222/feel/'
src = open(R + 'scripts/product_tabs.py', encoding='utf-8').read()
g = dict(csv=csv, sys=sys, collections=collections, datetime=datetime, SALES=R + 'data/daily/daily_sales.csv', AD=R + 'data/daily/daily_ad.csv', SNAP=R + 'data/budget-snapshots.csv', INTO=None)
exec(src[src.index('COST = {'):src.index('# ---- スタイル ----')], g); exec(src[src.index('def _mixed_qty'):src.index('def block(')], g)
PP = {n: {r['date']: r for r in g['series'](n)} for n in g['S']}
D = lambda s, k: (datetime.date.fromisoformat(s) + datetime.timedelta(k)).isoformat()
def win(p, ds):
    rs = [p[d] for d in ds if d in p and p[d]['ad'] >= 1000]; return sum(r['ad'] for r in rs), sum(r['sales'] - (r['cost'] or 0) for r in rs), len(rs)
rec = []
for n, p in PP.items():
    act = sorted(d for d in p if p[d]['ad'] >= 1000)
    if not act: continue
    t = '2026-10-01'
    while t <= '2026-12-18':
        p2 = [D(t, -1), D(t, -2)]; p7 = [D(t, -k) for k in range(1, 8)]
        if all(d in p and p[d]['ad'] >= 2000 for d in p2):
            a2, g2, _ = win(p, p2); a7, g7, k7 = win(p, p7)
            # 今の出稿が始まった日（10日以上の空きがあれば出し直し）
            s = t
            while any(D(s, -k) in p and p[D(s, -k)]['ad'] >= 1000 for k in range(1, 5)): s = next(D(s, -k) for k in range(1, 5) if D(s, -k) in p and p[D(s, -k)]['ad'] >= 1000)
            age = (datetime.date.fromisoformat(t) - datetime.date.fromisoformat(s)).days
            red = sum(1 for d in p7 if d in p and p[d]['ad'] >= 1000 and p[d]['sales'] - (p[d]['cost'] or 0) < p[d]['ad'])
            f3 = [D(t, k) for k in range(3)]; f7 = [D(t, k) for k in range(7)]
            if D(t, 6) <= '2026-12-21' or True:
                a3f, g3f, k3 = win(p, [d for d in f3 if d <= '2026-12-21']); a7f, g7f, kk = win(p, [d for d in f7 if d <= '2026-12-21'])
                if k3 >= 2: rec.append(dict(n=n, t=t, age=age, k7=k7, m2=g2 / a2, m7=g7 / a7, red=red, a3=a3f, g3=g3f, a7=a7f, g7=g7f, pa=a7, pg=g7))
        t = D(t, 1)
out = []; O = out.append
def show(lab, f):
    x = [r for r in rec if f(r)]
    if not x: O(f'  {lab}: なし'); return
    ps = len({r['n'] for r in x}); s = lambda k: sum(r[k] for r in x)
    # 商品ごとに1票にした場合（同じ商品の続いた日が重なるため）
    by = collections.defaultdict(lambda: [0, 0])
    for r in x: by[r['n']][0] += r['a7']; by[r['n']][1] += r['g7']
    up = sum(1 for a, gg in by.values() if gg / a >= 1.25)
    O(f"  {lab}: {len(x)}日・{ps}商品｜そのときの7日 {s('pg')/s('pa'):.2f} → その後3日 {s('g3')/s('a3'):.2f}・その後7日 {s('g7')/s('a7'):.2f}｜その後7日が 1.25 以上だった商品 {up}/{ps}")
for lab, f0 in (('出して15日目から', lambda r: r['age'] >= 14 and r['k7'] >= 7), ('出して14日以内（5日目から）', lambda r: 4 <= r['age'] < 14 and r['k7'] >= 4)):
    O(f'■ {lab}')
    show('全部', f0)
    show('7日 1.25 以上・この2日も 1.0 以上', lambda r: f0(r) and r['m7'] >= 1.25 and r['m2'] >= 1.0)
    show('7日 1.25 以上だが、この2日は 1.0 未満', lambda r: f0(r) and r['m7'] >= 1.25 and r['m2'] < 1.0)
    show('7日 1.25 以上だが、この2日は 0.7 未満', lambda r: f0(r) and r['m7'] >= 1.25 and r['m2'] < 0.7)
    show('7日 1.25 以上・赤字の日 4日以上/7日', lambda r: f0(r) and r['m7'] >= 1.25 and r['red'] >= 4)
    show('7日 1.25 以上・赤字の日 3日/7日', lambda r: f0(r) and r['m7'] >= 1.25 and r['red'] == 3)
    show('7日 1.25 以上・赤字の日 0〜2日/7日', lambda r: f0(r) and r['m7'] >= 1.25 and r['red'] <= 2)
    show('7日 1.25 未満', lambda r: f0(r) and r['m7'] < 1.25)
    O('')
# 当てはまった商品と日（出して14日以内・7日 1.25 以上・この2日 1.0 未満）
O('■ 出して14日以内・7日 1.25 以上・この2日 1.0 未満 だった日')
for r in rec:
    if 4 <= r['age'] < 14 and r['k7'] >= 4 and r['m7'] >= 1.25 and r['m2'] < 1.0: O(f"  {r['t'][5:]} {r['n']}（{r['age']+1}日目）: 7日 {r['m7']:.2f}・この2日 {r['m2']:.2f}・赤字 {r['red']}日 → その後3日 {r['g3']/r['a3']:.2f}・7日 {r['g7']/r['a7']:.2f}")
open(H + 'two_day_test_1222.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
