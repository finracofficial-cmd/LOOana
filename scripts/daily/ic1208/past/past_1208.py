# 姿勢サポートチェア・壁掛けディスペンサー: 週ごとの 広告費・1人呼ぶ値段・来た1人から残る粗利・倍率（3/16 の週〜12/07）
# 元: meta_daily_chair_disp_raw.json（Meta 日別×キャンペーン）・shop_weekly_chair_disp_raw.json（Shopify 週×商品×バリエーション）
# 原価は今の値（チェア 1,811／ディスペンサー 2本 2,114・3本 2,604）。チェアの売価は 8/2 まで 7,980・8/3 から 5,980
import json, datetime as dt, collections, re
m = json.load(open('meta_daily_chair_disp_raw.json'))['data']['data']
lines = m.split('\n')[1:]
AD = collections.defaultdict(lambda: [0.0, 0, 0, 0, 0])  # (prod, week) -> cost, imp, clicks, atc, purch
def wk(d): d = dt.date.fromisoformat(d); return (d - dt.timedelta(days=d.weekday())).isoformat()
for ln in lines:
    p = ln.strip().split(',')
    if len(p) < 7: continue
    d, c = p[0], p[1]
    prod = 'chair' if c.startswith('姿勢') else 'disp'
    v = [float(x) if x != 'null' else 0 for x in p[2:7]]
    a = AD[(prod, wk(d))]
    for i in range(5): a[i] += v[i]
s = json.load(open('shop_weekly_chair_disp_raw.json'))['data']['s']['tableData']['rows']
SH = collections.defaultdict(lambda: [0, 0.0, 0.0, 0.0, 0.0])  # orders, gross, disc, units, cogs
for r in s:
    prod = 'chair' if '姿勢' in r['product_title'] else 'disp'
    w = r['week']; g = float(r['gross_sales']); dsc = -float(r['discounts'])
    if prod == 'chair':
        price = 7980 if w < '2026-08-03' else 5980; cost = 1811
        if w == '2026-07-27': price = 7980
    else:
        three = '3本' in r['product_variant_title']; price = 6980 if three else 5980; cost = 2604 if three else 2114
    n = g / price; assert abs(n - round(n)) < 1e-9, (r, price)
    a = SH[(prod, w)]; a[0] += int(r['orders']); a[1] += g; a[2] += dsc; a[3] += n; a[4] += n * cost
out = []
def row(prod, keys, label):
    c = sum(AD[(prod, k)][0] for k in keys); im = sum(AD[(prod, k)][1] for k in keys); cl = sum(AD[(prod, k)][2] for k in keys)
    o = sum(SH[(prod, k)][0] for k in keys); g = sum(SH[(prod, k)][1] for k in keys); dsc = sum(SH[(prod, k)][2] for k in keys)
    u = sum(SH[(prod, k)][3] for k in keys); cg = sum(SH[(prod, k)][4] for k in keys); gp = g - dsc - cg
    f = lambda x: f'{x:,.0f}'
    s = (f'{label}｜広告費 {f(c)}・表示 {f(im)}・クリック {f(cl)}｜CPM {f(c/im*1000) if im else "—"}・押す人(1000回あたり) {cl/im*1000:.1f}' if im else f'{label}｜広告費 0') 
    if cl: s += f'・1人呼ぶ値段 {c/cl:.0f}円'
    s += f'｜注文 {o}・個数 {u:.0f}・売上 {f(g-dsc)}・粗利 {f(gp)}'
    if cl: s += f'｜来た1人から残る粗利 {gp/cl:.0f}円・注文÷クリック {o/cl*100:.2f}%・1注文の粗利 {f(gp/o) if o else "—"}'
    if c: s += f'｜倍率 {gp/c:.2f}・利益 {f(gp-c)}'
    out.append(s)
weeks = sorted(set(k[1] for k in AD) | set(k[1] for k in SH))
for prod, name in (('chair', '姿勢サポートチェア'), ('disp', '壁掛けディスペンサー')):
    out.append(f'\n■ {name}（週ごと・月曜はじまり）')
    for w in weeks:
        if AD[(prod, w)][0] > 0 or SH[(prod, w)][0] > 0: row(prod, [w], w)
json.dump({'out': out}, open('/dev/null', 'w'))
print('\n'.join(out))

# 時期ごとのまとめ
P = {'chair': [('4/13〜5/21（7,980円）', '2026-04-13', '2026-05-18'), ('8/4〜9/6（5,980円）', '2026-08-03', '2026-08-31'), ('9/7〜10/14', '2026-09-07', '2026-10-12'), ('10/28〜11/11（同じ広告A の再開）', '2026-10-26', '2026-11-09'), ('v2 11/24〜25', '2026-11-23', '2026-11-23')],
     'disp': [('3/16〜4/19', '2026-03-16', '2026-04-13'), ('4/20〜6/7', '2026-04-20', '2026-06-01'), ('6/8〜7/5（広告費を倍に）', '2026-06-08', '2026-06-29'), ('7/6〜8/2', '2026-07-06', '2026-07-27'), ('10/17〜24（再開）', '2026-10-12', '2026-10-19'), ('v2 11/18〜19', '2026-11-16', '2026-11-16')]}
print('\n\n■ 時期ごと')
for prod, name in (('chair', '姿勢サポートチェア'), ('disp', '壁掛けディスペンサー')):
    out.clear(); print(f'\n{name}')
    for lab, a, b in P[prod]:
        ks = [w for w in weeks if a <= w <= b]
        row(prod, ks, lab)
    print('\n'.join(out))

print('\n\n■ 通算（広告を出していた週だけ）と 1.25・1.5 に要る1人呼ぶ値段')
for prod, name, a, b in (('chair', '姿勢サポートチェア', '2026-04-13', '2026-11-23'), ('disp', '壁掛けディスペンサー', '2026-03-16', '2026-11-16')):
    ks = [w for w in weeks if a <= w <= b and AD[(prod, w)][0] > 0]
    c = sum(AD[(prod, k)][0] for k in ks); cl = sum(AD[(prod, k)][2] for k in ks)
    gp = sum(SH[(prod, k)][1] - SH[(prod, k)][2] - SH[(prod, k)][4] for k in ks)
    print(f'{name} {a}〜: 広告費 {c:,.0f}・クリック {cl:,.0f}・粗利 {gp:,.0f}・倍率 {gp/c:.2f}・1人呼ぶ値段 {c/cl:.0f}円・残る粗利 {gp/cl:.0f}円 → 1.25 に {gp/cl/1.25:.0f}円以下・1.5 に {gp/cl/1.5:.0f}円以下')
