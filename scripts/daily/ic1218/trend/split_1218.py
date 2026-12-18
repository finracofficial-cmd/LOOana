# -*- coding: utf-8 -*-
"""12/18 trend の続き: 1人呼ぶ値段の上がりを「1,000回見せる値段」と「押す割合（リンククリック÷表示）」に分ける。
比べるのは、その商品が11/06以降でいちばん良かった週（利益/日が最大）↔ 直近7日（12/11〜12/17）。data/daily だけ。"""
import csv, collections, datetime, sys
R = '/home/user/LOOana/'
src = open(R + 'scripts/product_tabs.py').read()
g = dict(csv=csv, sys=sys, collections=collections, datetime=datetime, SALES=R + 'data/daily/daily_sales.csv', AD=R + 'data/daily/daily_ad.csv', SNAP=R + 'data/budget-snapshots.csv', INTO=None)
exec(src[src.index('COST = {'):src.index('# ---- スタイル ----')], g); exec(src[src.index('def _mixed_qty'):src.index('def block(')], g)
V = collections.defaultdict(lambda: collections.defaultdict(lambda: [0.0, 0, 0]))
ALLV = collections.defaultdict(lambda: [0.0, 0, 0])
for r in csv.DictReader(open(R + 'data/daily/daily_ad_video.csv', encoding='utf-8')):
    p = g['_camp'](r['campaign']); a = V[p][r['date']]; c, i, k = float(r['cost']), int(float(r['imp'])), int(float(r['link_clicks'] or 0))
    a[0] += c; a[1] += i; a[2] += k
    b = ALLV[r['date']]; b[0] += c; b[1] += i; b[2] += k
END = datetime.date(2026, 12, 17)
W = []; e = END
for _ in range(6): W.append((e - datetime.timedelta(6), e)); e -= datetime.timedelta(7)
W = W[::-1]
def days(a, b): return [(a + datetime.timedelta(k)).isoformat() for k in range((b - a).days + 1)]
def m(src, ds):
    c = sum(src[d][0] for d in ds); i = sum(src[d][1] for d in ds); k = sum(src[d][2] for d in ds)
    return dict(c=c, i=i, k=k, cpm=c / i * 1000 if i else None, ctr=k / i if i else None, cpv=c / k if k else None)
LIVE = ['ナノガラス脱毛パッド', '伸縮ガラスクリーナー', 'スマートノーズEMS美顔器', '4-in-1マルチクリーナー', 'W固定スマホ車載ホルダー',
        'ワイド水切りワイパー', '快適マジックインソール', 'クリアビューレインガードフィルム', '2WAY防眩サンバイザー', '360°マルチクリップ車載スマホホルダー']
out = []; P = out.append
a0 = m(ALLV, days(*W[0])); a5 = m(ALLV, days(*W[-1]))
P(f"■ アカウント全体 {W[0][0]:%m/%d}〜 ↔ 直近7日: 見せる値段 {a0['cpm']:,.0f} → {a5['cpm']:,.0f}円（×{a5['cpm']/a0['cpm']:.2f}）・押す割合 {a0['ctr']:.2%} → {a5['ctr']:.2%}（×{a5['ctr']/a0['ctr']:.2f}）・1人 {a0['cpv']:.0f} → {a5['cpv']:.0f}円")
P('')
P('■ 商品ごと: いちばん良かった週 → 直近7日｜見せる値段｜押す割合｜1人呼ぶ値段｜上がりのうち見せる値段の分')
for n in LIVE:
    S = {r['date']: r for r in g['series'](n)}
    best = None
    for a, b in W[:-1]:
        ds = days(a, b); ad = sum(S[d]['ad'] or 0 for d in ds if d in S)
        if ad < 7000: continue
        pr = sum(S[d]['profit'] for d in ds if d in S)
        if best is None or pr > best[0]: best = (pr, a, b)
    if not best: continue
    x = m(V[n], days(best[1], best[2])); y = m(V[n], days(*W[-1]))
    if not y['i']: continue
    rc, rt = y['cpm'] / x['cpm'], y['ctr'] / x['ctr']
    import math
    share = math.log(rc) / (math.log(rc) - math.log(rt)) if (math.log(rc) - math.log(rt)) else 0
    P(f"{n}｜{best[1]:%m/%d}〜 → 12/11〜｜{x['cpm']:,.0f} → {y['cpm']:,.0f}円（×{rc:.2f}）｜{x['ctr']:.2%} → {y['ctr']:.2%}（×{rt:.2f}）｜{x['cpv']:.0f} → {y['cpv']:.0f}円（×{y['cpv']/x['cpv']:.2f}）｜{share:.0%}")
open('split_1218.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
