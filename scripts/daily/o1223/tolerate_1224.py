# -*- coding: utf-8 -*-
"""12/24 定例の原因メモ用（もと: ic1222/tolerate/tolerate_1222.py）。12/22 23時台 ユーザー「つまりは、cpm を許容できるくらいの商品単価じゃないものが死んでるってことね」
商品ごとに「1人呼ぶ値段」と「来た1人から残る粗利（＝呼ぶ値段の上限）」を並べ、生き死にを決めているのが
値段（売価・1個の粗利）なのか、来た人の買う割合なのかを見る。保存済みファイルだけ。
期間 12/10〜12/23（12/14 は Meta の障害で除く＝13日）。売上は商品の全部の注文（カタログなどからの分も入る）。"""
import csv, collections, datetime, math, re
R = '/home/user/LOOana/'
src = open(R + 'scripts/product_tabs.py').read()
g = dict(csv=csv, collections=collections, datetime=datetime, re=re, SALES=R + 'data/daily/daily_sales.csv', AD=R + 'data/daily/daily_ad.csv', SNAP=R + 'data/budget-snapshots.csv', INTO=None)
exec(src[src.index('COST = {'):src.index('# ---- スタイル ----')], g); exec(src[src.index('def _mixed_qty'):src.index('def block(')], g)
base = next(v for k, v in g.items() if callable(v) and getattr(v, '__code__', None) and 'ALIAS' in v.__code__.co_names and v.__code__.co_argcount == 1 and k != 'series')
CLK = collections.defaultdict(lambda: [0., 0., 0])
for r in csv.DictReader(open(R + 'data/daily/daily_ad_video.csv')):
    a = CLK[base(r['campaign']), r['date']]; a[0] += float(r['cost']); a[1] += float(r['imp']); a[2] += int(r['link_clicks'])
D = [f'2026-12-{d:02d}' for d in range(10, 24) if d != 14]
out = []
def P(*x): s = ' '.join(map(str, x)); out.append(s); print(s)
rows = []
for n in g['S']:
    camp = g['CAMP'].get(n, n)
    s = [r for r in g['series'](n) if r['date'] in D]
    k0 = list(s[0].keys()) if s else []
    c = [sum(CLK[camp, d][i] for d in D) for i in range(3)]
    if c[2] < 100 or n == '壁掛けディスペンサー': continue   # 壁掛けは 12/11 に止めたあともカタログなどから売れて、残る粗利が高く出るので外す
    net = sum(g['S'][n].get(d, [0, 0])[0] - g['S'][n].get(d, [0, 0])[1] for d in D); cg = sum(r['cost'] or 0 for r in s)
    q = sum((r.get('qty') or r.get('q') or 0) for r in s)
    rows.append(dict(n=n, sp=c[0], clk=c[2], cpm=c[0] / c[1] * 1000, cpc=c[0] / c[2], gp=net - cg, q=q, gpc=(net - cg) / c[2], price=net / q if q else 0, gpu=(net - cg) / q if q else 0, per=q / c[2] * 100, m=(net - cg) / c[0]))
if not any(r['q'] for r in rows): print(k0)
rows.sort(key=lambda r: -r['m'])
P('■ 12/10〜12/23（13日）: 商品｜倍率｜見せる値段｜1人呼ぶ値段｜来た1人から残る粗利（＝呼ぶ値段の上限）｜余裕｜1個の売上｜1個の粗利｜来た100人の個数')
for r in rows: P(f"  {r['n']}｜{r['m']:.2f}｜{r['cpm']:,.0f}円｜{r['cpc']:.0f}円｜{r['gpc']:.0f}円｜{r['gpc']-r['cpc']:+.0f}円｜{r['price']:,.0f}円｜{r['gpu']:,.0f}円｜{r['per']:.1f}個｜広告費 {r['sp']:,.0f}・{r['clk']}人")
def rk(v):
    o = sorted(range(len(v)), key=lambda i: v[i]); z = [0] * len(v)
    for i, j in enumerate(o): z[j] = i
    return z
def co(a, b):
    a, b = rk(a), rk(b); n = len(a); ma = sum(a) / n; mb = sum(b) / n
    return sum((x - ma) * (y - mb) for x, y in zip(a, b)) / math.sqrt(sum((x - ma) ** 2 for x in a) * sum((y - mb) ** 2 for y in b))
P(''); P(f"■ 倍率との順位の相関（{len(rows)}商品）")
for k, t in (('price', '1個の売上'), ('gpu', '1個の粗利'), ('per', '来た100人の個数'), ('gpc', '来た1人から残る粗利'), ('cpc', '1人呼ぶ値段'), ('cpm', '見せる値段')): P(f"  {t}: {co([r[k] for r in rows], [r['m'] for r in rows]):+.2f}")
P(f"  1個の粗利 ↔ 来た100人の個数: {co([r['gpu'] for r in rows], [r['per'] for r in rows]):+.2f}")
P(''); P('■ 値段の帯ごと（1個の売上 4,400円未満 ／ 以上）')
for t, f in (('3,980円前後', lambda r: r['price'] < 4400), ('4,400円以上', lambda r: r['price'] >= 4400)):
    x = [r for r in rows if f(r)]; sp = sum(r['sp'] for r in x); ck = sum(r['clk'] for r in x); gp = sum(r['gp'] for r in x); q = sum(r['q'] for r in x)
    P(f"  {t}: {len(x)}商品 倍率 {gp/sp:.2f}・1人呼ぶ値段 {sp/ck:.0f}円・残る粗利 {gp/ck:.0f}円・1個の粗利 {gp/q:,.0f}円・来た100人 {q/ck*100:.1f}個")
P(''); P('■ いま基準に要る「来た1人から残る粗利」: 1人呼ぶ値段が 78円（11/06〜12）・106円（12/15〜21）・136円（新しい広告）なら')
for c in (78, 106, 136): P(f"  {c}円: 1.0＝{c}円・1.25＝{c*1.25:.0f}円・1.5＝{c*1.5:.0f}円 ｜ 1.25 に当たる商品 {sum(r['gpc']>=c*1.25 for r in rows)}/{len(rows)}")
P(''); P('■ 1万円/日以上もうけた商品の本数（7日・商品の利益＝粗利−その商品の広告費）')
for a, b in (('2026-07-22', '2026-07-28'), ('2026-09-28', '2026-10-04'), ('2026-11-06', '2026-11-12'), ('2026-11-16', '2026-11-22'), ('2026-12-15', '2026-12-21'), ('2026-12-17', '2026-12-23')):
    h = []
    for n in g['S']:
        x = [r for r in g['series'](n) if a <= r['date'] <= b]
        net = sum(v[0] - v[1] for d, v in g['S'][n].items() if a <= d <= b); pf = (net - sum(r['cost'] or 0 for r in x) - sum(g['A'][g['CAMP'].get(n, n)].get(r['date'], 0) for r in x)) / 7
        if pf >= 10000: h.append((pf, n))
    P(f"  {a[5:]}〜{b[5:]}: {len(h)}本（" + '・'.join(f"{n} {p:,.0f}" for p, n in sorted(h, reverse=True)) + '）')
open('tolerate_1224.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
