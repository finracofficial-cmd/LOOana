# -*- coding: utf-8 -*-
"""12/22 昼 「下げる線」は利益を減らしていないか（data/daily だけ・新しい取得なし）。
いまの決まり（毎日版）: 前日 1.25 未満 かつ 7日 1.5 未満 → −2割。
商品×日（10/01〜12/15 の朝）を「前日の倍率・その前7日の倍率」で分けて、その朝からの7日間に実際どれだけの倍率だったかを並べる。
その後の倍率が 1.05（決済手数料 3.346% まで入れて損も得も無い線）より上なら、下げた分だけ利益も減る（1人呼ぶ値段は予算を2割動かしても変わらない＝7/19〜12/02 の142件 ×1.02・×1.03）。
出して10日以内の商品は 3-A の決まりなので外す。同じ商品の続いた日は重なるので、日数より商品の数を見る。"""
import csv, sys, collections, datetime, math, statistics as st
R = '/home/user/LOOana/'
src = open(R + 'scripts/product_tabs.py').read()
g = dict(csv=csv, sys=sys, collections=collections, datetime=datetime, SALES=R + 'data/daily/daily_sales.csv', AD=R + 'data/daily/daily_ad.csv', SNAP=R + 'data/budget-snapshots.csv', INTO=None)
exec(src[src.index('COST = {'):src.index('# ---- スタイル ----')], g); exec(src[src.index('def _mixed_qty'):src.index('def block(')], g)
PP = {n: {r['date']: r for r in g['series'](n)} for n in g['S']}
D = lambda s, k: (datetime.date.fromisoformat(s) + datetime.timedelta(k)).isoformat()
def win(p, ds):
    rs = [p[d] for d in ds if d in p]; a = sum(r['ad'] for r in rs); gp = sum(r['sales'] - (r['cost'] or 0) for r in rs); return a, gp
FEE = 0.03346
rec = []
for n, p in PP.items():
    t = '2026-10-01'
    while t <= '2026-12-15':
        prev = [D(t, -k) for k in range(1, 8)]
        if all(d in p and p[d]['ad'] >= 2000 for d in prev) and sum(1 for k in range(1, 15) if D(t, -k) in p and p[D(t, -k)]['ad'] >= 1000) >= 11:
            a1, g1 = win(p, prev[:1]); a7, g7 = win(p, prev); fw = [D(t, k) for k in range(7)]
            fa = [d for d in fw if d in p and p[d]['ad'] >= 1000]
            if len(fa) >= 3:
                af, gf = win(p, fa); sf = sum(p[d]['sales'] for d in fa)
                rec.append(dict(n=n, t=t, m1=g1 / a1, m7=g7 / a7, af=af, gf=gf, sf=sf, nd=len(fa), a7=a7, g7=g7))
        t = D(t, 1)
out = []; O = out.append
def show(lab, f, since='2026-10-01'):
    x = [r for r in rec if f(r) and r['t'] >= since]
    if not x: O(f'  {lab}: なし'); return
    af, gf, sf = (sum(r[k] for r in x) for k in ('af', 'gf', 'sf')); ps = collections.defaultdict(lambda: [0, 0])
    for r in x: ps[r['n']][0] += r['af']; ps[r['n']][1] += r['gf']
    net = (gf - af - sf * FEE) / af
    O(f"  {lab}: {len(x)}日・{len(ps)}商品｜そのときの7日 {sum(r['g7'] for r in x)/sum(r['a7'] for r in x):.2f} → その後の7日の倍率 {gf/af:.2f}｜広告費1万円あたりの利益（決済手数料のあと）{net*1e4:+,.0f}円｜その後が 1.05 未満だった日 {sum(1 for r in x if r['gf']/r['af']<1.05)/len(x):.0%}｜1.05 より上の商品 {sum(1 for a, b in ps.values() if b/a>1.05)}/{len(ps)}")
for since, ttl in (('2026-10-01', '10/01〜12/15 の朝'), ('2026-11-25', '11/25〜12/15 の朝（相場が上がってから）')):
    O(f'■ {ttl}')
    show('いまの「下げる線」に当たる（前日 1.25 未満・7日 1.5 未満）', lambda r: r['m1'] < 1.25 and r['m7'] < 1.5, since)
    show('　うち 7日 1.25〜1.5', lambda r: r['m1'] < 1.25 and 1.25 <= r['m7'] < 1.5, since)
    show('　うち 7日 1.05〜1.25', lambda r: r['m1'] < 1.25 and 1.05 <= r['m7'] < 1.25, since)
    show('　うち 7日 1.05 未満', lambda r: r['m1'] < 1.25 and r['m7'] < 1.05, since)
    show('いまの「上げる線」（前日・7日とも 1.5 以上）', lambda r: r['m1'] >= 1.5 and r['m7'] >= 1.5, since)
    show('全部の商品×日', lambda r: True, since)
# 予算の合計の動き（消化の実績）と、下げなかった場合の目安
A = collections.defaultdict(float)
for r in csv.DictReader(open(R + 'data/daily/daily_ad_video.csv', encoding='utf-8')): A[r['date']] += float(r['cost'] or 0)
for a, b in (('2026-11-18', '2026-12-01'), ('2026-12-02', '2026-12-15'), ('2026-12-16', '2026-12-21')):
    ds = [d for d in A if a <= d <= b]; O(f"  広告費/日 {a[5:]}〜{b[5:]}: {sum(A[d] for d in ds)/len(ds):,.0f}円")
open('cutline_1222.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
