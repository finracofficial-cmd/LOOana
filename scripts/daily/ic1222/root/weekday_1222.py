# -*- coding: utf-8 -*-
"""12/22 22時台 ユーザー「とにかく原因を解明して。この2日何が起きたのか・なぜよくなったり悪くなったりするのか」
平日と土日祝を分けて、週ごとの利益・倍率と、その中身（呼んだ人数・1人呼ぶ値段・来た人の買う割合・1注文の粗利）を並べる。
保存済みファイルだけ（12/21 まで終日・12/14 は Meta の障害で除く）。1人呼ぶ値段は 広告費÷来訪（Shopify）で置く。"""
import csv, json, math, collections, datetime, statistics as st
R = '/home/user/LOOana/'; O = R + 'scripts/daily/o1221/'
HOL = {'2026-07-20','2026-08-11','2026-09-21','2026-09-22','2026-09-23','2026-10-12','2026-11-03','2026-11-23'}; BAD = {'2026-12-14'}
NET = collections.defaultdict(int); AD = collections.defaultdict(float)
for r in csv.DictReader(open(R + 'data/daily/daily_sales.csv')): NET[r['date']] += int(r['gross']) - int(r['disc'])
for r in csv.DictReader(open(R + 'data/daily/daily_ad.csv')): AD[r['date']] += float(r['cost'])
src = open(R + 'scripts/product_tabs.py').read()
g = dict(csv=csv, collections=collections, datetime=datetime, SALES=R + 'data/daily/daily_sales.csv', AD=R + 'data/daily/daily_ad.csv', SNAP=R + 'data/budget-snapshots.csv', INTO=None)
exec(src[src.index('COST = {'):src.index('# ---- スタイル ----')], g); exec(src[src.index('def _mixed_qty'):src.index('def block(')], g)
CO = collections.defaultdict(float)
for n in g['S']:
    for r in g['series'](n): CO[r['date']] += r['cost'] or 0
ORD = {r['date']: int(r['orders']) for r in csv.DictReader(open(R + 'data/daily/daily_order_bands.csv'))}
SES = {r[0]: [int(x) for x in r[1:]] for r in json.load(open(O + 'sess_daily_1004_1221.json'))['rows']}
CLK = {}
for l in open(O + 'meta_acct_daily_1004_1221.txt'):
    if l.startswith('#') or not l.strip(): continue
    x = l.strip().split(','); CLK[x[0]] = (int(x[4]), int(x[3]) if len(x) > 3 else 0)
def d_(s): return datetime.date.fromisoformat(s)
def off(d): return d_(d).weekday() >= 5 or d in HOL
def agg(ds):
    a = sum(AD[d] for d in ds); gp = sum(NET[d] - CO[d] for d in ds); n = len(ds)
    r = dict(n=n, ad=a / n, prof=(gp - a) / n, mer=gp / a)
    if all(d in SES and d in ORD for d in ds):
        s = sum(SES[d][0] for d in ds); o = sum(ORD[d] for d in ds)
        r.update(ses=s / n, cost=a / s, cvr=o / s, gpo=gp / o, ord=o / n, cart=sum(SES[d][1] for d in ds) / s)
    return r
out = []
def P(*x): out.append(' '.join(str(i) for i in x)); print(*x)
days = [(datetime.date(2026, 6, 29) + datetime.timedelta(i)).isoformat() for i in range((datetime.date(2026, 12, 21) - datetime.date(2026, 6, 29)).days + 1)]
wk = collections.OrderedDict()
for d in days:
    if d in BAD or not AD[d]: continue
    wk.setdefault((d_(d) - datetime.timedelta(d_(d).weekday())).isoformat(), {0: [], 1: []})[int(off(d))].append(d)
P('■ 週ごと（月曜始まり）: 平日 ｜ 土日祝 の 利益/日・倍率・来訪/日・1人呼ぶ値段・来た100人の注文・1注文の粗利')
rat = []
for w, x in wk.items():
    t = []
    for k in (0, 1):
        if not x[k]: t.append('—'); continue
        a = agg(x[k]); t.append(f"{len(x[k])}日 {a['prof']:>8,.0f}円 {a['mer']:.2f}" + (f" {a['ses']:,.0f}人 {a['cost']:.0f}円 {a['cvr']:.2%} {a['gpo']:,.0f}円" if 'ses' in a else ''))
    if x[0] and x[1]:
        A, B = agg(x[0]), agg(x[1]); rat.append((w, B['mer'] / A['mer'], B['prof'] - A['prof'], B.get('cvr', 0) / A['cvr'] if 'cvr' in A else None, B['cost'] / A['cost'] if 'cost' in A else None))
    P(w[5:], ' ｜ '.join(t))
P(''); P('■ 土日祝 ÷ 平日（週ごと）: 倍率の比・利益の差・買う割合の比・1人呼ぶ値段の比')
for r in rat: P(r[0][5:], f"×{r[1]:.2f}", f"{r[2]:+,.0f}円", f"買う ×{r[3]:.2f}・呼ぶ値段 ×{r[4]:.2f}" if r[3] else '')
v = [math.log(r[1]) for r in rat]; m = st.mean(v); se = st.stdev(v) / math.sqrt(len(v))
P(f"平均 ×{math.exp(m):.3f}（±2σ {math.exp(m-2*se):.3f}〜{math.exp(m+2*se):.3f}・{len(v)}週・1を超えた週 {sum(x>0 for x in v)}）")
P(''); P('■ 祝日と連休（倍率・利益）と、その前後の平日')
for d in sorted(HOL) + ['2026-08-12','2026-08-13','2026-08-14','2026-08-15','2026-08-16']:
    if d in AD and AD[d]:
        near = [(d_(d) + datetime.timedelta(k)).isoformat() for k in range(-10, 11)]
        near = [x for x in near if x in AD and AD[x] and not off(x) and x not in BAD and not ('2026-08-12' <= x <= '2026-08-14')]
        a, b = agg([d]), agg(near); P(d[5:], '月火水木金土日'[d_(d).weekday()], f"{a['mer']:.2f}（前後の平日 {b['mer']:.2f}・×{a['mer']/b['mer']:.2f}） 利益 {a['prof']:,.0f}（{b['prof']:,.0f}）")
P(''); P('■ 直近の1日ごと')
for d in days[-24:]:
    if d in BAD: P(d[5:], 'Meta 障害'); continue
    a = agg([d]); P(d[5:], '月火水木金土日'[d_(d).weekday()], f"利益 {a['prof']:,.0f} 倍率 {a['mer']:.2f} 広告費 {a['ad']:,.0f} 来訪 {a['ses']:,.0f} 1人 {a['cost']:.0f}円 注文 {a['ord']:.0f}（{a['cvr']:.2%}） 1注文の粗利 {a['gpo']:,.0f} カート {a['cart']:.2%}")
open('weekday_1222.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
