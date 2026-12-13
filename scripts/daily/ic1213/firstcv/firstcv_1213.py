# -*- coding: utf-8 -*-
"""12/13 14時台 ユーザー「売れている商品が初広告からいくらで最初に売れたかが分かれば、日予算を 8,000円で縛らなくてよい？ 4,000円で売れなかったらだめな気がする」。
7/17 以降に初めて広告を出した商品ごとに、出した日からの広告費の積み上げと、最初に売れた日（Shopify の商品の売上が出た日）を並べる。
日ごとの数字なので「最初に売れた日の前日までの広告費（下限）〜その日までの広告費（上限）」の幅で出す。
入力は winners_1213.py と同じ（w1212.py・daily_ad_video.csv・daily_sales）。数字はこのスクリプトに書かない。"""
import io, contextlib, os, collections, statistics as st
D0 = os.path.dirname(os.path.abspath(__file__)) + '/'; os.chdir(D0 + '../../../..')
g = {}
g['__file__'] = os.path.abspath('scripts/daily/ic1213/winners/winners_1213.py')
with contextlib.redirect_stdout(io.StringIO()): exec(open('scripts/daily/ic1213/winners/winners_1213.py').read(), g)
os.chdir(D0 + '../../../..')
S, PW, meta, mdays, KIND, PROD = g['S'], g['PW'], g['meta'], g['mdays'], g['KIND'], g['PROD']
ALLD = g['ALLD']
rows = []
for x in sorted(PROD):
    md = mdays(x)
    if not md or md[0] < '2026-07-17': continue
    L = md[0]; days = [d for d in ALLD if d >= L]
    cum = 0.0; F = None; lo = hi = None; cost_by = {}
    for d in days:
        c = meta(x, {d})[0]; cost_by[d] = c
        gross = S.get(x, {}).get(d, (0,))[0] if x in S else 0
        if F is None and gross > 0:
            F = d; lo = cum; hi = cum + c
        cum += c
    hw = sum(1 for r in PW if r.get(x, 0) >= 10000)
    total_ad = meta(x)[0]
    d1 = cost_by.get(L, 0)
    rows.append(dict(x=x, kind=KIND[x], L=L, F=F, lo=lo, hi=hi, d1=d1, hw=hw, ad=total_ad,
                     dayn=(ALLD.index(F) - ALLD.index(L) + 1) if F else None))
out = []
def P(s=''): print(s); out.append(s)
P('■ 7/17 以降に初めて広告を出した商品: 出した日（L）・最初に売れた日（F・何日目）・そこまでの広告費（前日まで〜その日まで）・1日目の広告費・当たりの週・広告費の合計')
for grp, cond in (('当たり（利益 1万円/日以上の週がある）', lambda r: r['hw'] > 0), ('当たらなかった', lambda r: r['hw'] == 0)):
    rs = sorted([r for r in rows if cond(r)], key=lambda r: (r['hi'] if r['hi'] is not None else 9e9))
    P(f'  ── {grp} {len(rs)}本')
    for r in rs:
        if r['F']:
            P(f"  {r['x']}｜{r['kind']}｜出した日 {r['L'][5:]}・最初に売れた {r['F'][5:]}（{r['dayn']}日目）・それまでの広告費 {r['lo']:,.0f}〜{r['hi']:,.0f}円・1日目 {r['d1']:,.0f}円｜当たりの週 {r['hw']}・広告費の合計 {r['ad']:,.0f}")
        else:
            P(f"  {r['x']}｜{r['kind']}｜出した日 {r['L'][5:]}・売れず・広告費の合計 {r['ad']:,.0f}｜1日目 {r['d1']:,.0f}")
open(D0 + 'firstcv_1213.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
