# -*- coding: utf-8 -*-
"""商品ごとの最初の14日: 押す割合（クリック率・見た人が押す割合）× 来た100人の個数 で4つに分け、当たりと特徴を並べる。
対象: 6/29 以降に最初の配信・最初の14日に 100クリック以上。個数は商品の全部の注文（カタログなどを含む）。"""
import os, math, statistics as st, collections
exec(open('/home/user/LOOana/scripts/daily/ic1223/ctrcvr/base_1223.py', encoding='utf-8').read())
rows, meta, tot, ALLD, A = W['rows'], W['meta'], W['tot'], W['ALLD'], W['A']
out = []
def P(s=''): print(s); out.append(s)
R2 = []
for r in rows:
    if not r['first'] or r['first'] < '2026-06-29': continue
    dd = [d for d in ALLD if d >= r['first']][:14]
    N, DC, Q, K = tot(dd); m = meta(r['x'], set(dd))
    if m[2] < 100: continue
    u = Q.get(r['x'], 0); gp = N.get(r['x'], 0) - K.get(r['x'], 0); ad = A(dd, r['x'])
    r.update(days=len(dd), ctr=m[2] / m[1], v3=m[2] / m[3], hook=m[3] / m[1], cpm=m[0] / m[1] * 1000, u100=u / m[2] * 100, gpc=gp / m[2], cpc=m[0] / m[2], rat=gp / ad, clk=m[2], u=u, pr=gp - ad)
    R2.append(r)
med = lambda k: st.median(r[k] for r in R2)
mv, mu = 0.08, med('u100')
P(f'対象 {len(R2)}本。真ん中: クリック率 {med("ctr"):.2%}・見た人が押す {med("v3"):.1%}・来た100人の個数 {mu:.1f}個・1人呼ぶ値段 {med("cpc"):.0f}円')
def spear(a, b):
    rk = lambda v: [sorted(v).index(x) + (v.count(x) - 1) / 2 for x in v]
    x, y = rk(a), rk(b); mx, my = st.mean(x), st.mean(y)
    return sum((i - mx) * (j - my) for i, j in zip(x, y)) / math.sqrt(sum((i - mx) ** 2 for i in x) * sum((j - my) ** 2 for j in y))
P('■ 最初の14日の倍率との順位の相関')
for k, n in [('v3', '見た人が押す割合'), ('ctr', 'クリック率'), ('u100', '来た100人の個数'), ('gpc', '来た1人から残る粗利'), ('cpc', '1人呼ぶ値段'), ('cpm', '見せる値段')]:
    P(f"  {n}: {spear([r[k] for r in R2], [r['rat'] for r in R2]):+.2f}")
P(f"  見た人が押す割合 ↔ 来た100人の個数: {spear([r['v3'] for r in R2], [r['u100'] for r in R2]):+.2f}")
box = collections.OrderedDict((k, []) for k in ('押される×買われる', '押される×買われない', '押されない×買われる', '押されない×買われない'))
for r in R2: box[('押される' if r['v3'] >= mv else '押されない') + '×' + ('買われる' if r['u100'] >= mu else '買われない')].append(r)
P(f'\n■ 4つの箱（押される＝見た人が押す割合 8% 以上・買われる＝来た100人の個数 {mu:.1f}個以上）')
for k, rs in box.items():
    h = [r for r in rs if r['nh'] >= 1]
    P(f"\n  ── {k} {len(rs)}本・当たり（利益 1万円/日以上の週あり）{len(h)}本・倍率の真ん中 {st.median(r['rat'] for r in rs):.2f}・黒字1.25以上 {sum(r['rat'] >= 1.25 for r in rs)}本・種類 " + '・'.join(f'{a}{b}' for a, b in collections.Counter(r['kind'] for r in rs).most_common()))
    for r in sorted(rs, key=lambda r: -r['rat']):
        P(f"    {'★' if r['nh'] else '　'}{r['x']}｜{r['kind']}｜{r['first'][5:]}〜{r['days']}日｜CTR {r['ctr']:.1%}・見た人が押す {r['v3']:.1%}｜来た100人 {r['u100']:.1f}個（{r['u']}個/{r['clk']}）｜1人 {r['cpc']:.0f}円・残る粗利 {r['gpc']:.0f}円｜倍率 {r['rat']:.2f}｜売価 {r['price'] or 0:,.0f}・原価率 {(r['cr'] or 0):.0%}")
P('\n■ 種類ごと（最初の14日の真ん中）')
G = collections.defaultdict(list)
for r in R2: G[r['kind']].append(r)
for k, rs in sorted(G.items(), key=lambda kv: -st.median(r['rat'] for r in kv[1])):
    m = lambda f: st.median(r[f] for r in rs)
    P(f"  {k} {len(rs)}本（当たり {sum(r['nh'] >= 1 for r in rs)}）: CTR {m('ctr'):.1%}・見た人が押す {m('v3'):.1%}・来た100人 {m('u100'):.1f}個・1人 {m('cpc'):.0f}円・残る粗利 {m('gpc'):.0f}円・倍率 {m('rat'):.2f}")
open('/home/user/LOOana/scripts/daily/ic1223/ctrcvr/ctrcvr_1223.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
