# -*- coding: utf-8 -*-
# 12/22 16時台: 仕上げ。①ほかの車のページは同じ2日どうだったか ②前の落ち込みのあと何日で戻ったか ③年代×性別・配信面の顔ぶれをそろえた見込み ④窓ふき2商品の合計
import json, math, collections, csv
D = json.load(open('shop_pages_0907_1222_raw.json'))['data']
def rows(k): return {x['day']: [int(x['sessions']), int(x['sessions_with_cart_additions']), int(x['sessions_that_reached_checkout']), int(x['sessions_that_completed_checkout'])] for x in D[k]['tableData']['rows']}
le = lambda k, m: sum(math.exp(-m)*m**i/math.factorial(i) for i in range(k+1))
out = []
def p(*a): out.append(' '.join(str(x) for x in a))
def rng(R, s, e, ex=('2026-12-14',)): 
    v = [R[d] for d in R if s <= d <= e and d not in ex]; return [sum(x[i] for x in v) for i in range(4)]
p('■ ① 同じ2日（12/21〜22 途中）のほかのページ ↔ 12/08〜12/20')
for k, n in (('g', '伸縮ガラスクリーナー'), ('w', 'ほかの車のページ'), ('n', 'ナノガラス脱毛パッド')):
    R = rows(k); a = rng(R, '2026-12-21', '2026-12-22'); b = rng(R, '2026-12-08', '2026-12-20'); m = a[0]*b[3]/b[0]; mc = a[0]*b[1]/b[0]
    p(f"  {n}: 来訪 {a[0]}・カート {a[1]}（見込み {mc:.1f}・この数以下 {le(a[1], mc):.1%}）・買った {a[3]}（見込み {m:.1f}・この数以下 {le(a[3], m):.1%}）｜来た100人 {100*a[3]/a[0]:.1f} ↔ {100*b[3]/b[0]:.1f}件")
p('■ ② 前にあった同じくらいの落ち込みと、そのあと3日')
R = rows('g'); ds = sorted(R)
for s, e in (('2026-10-03', '2026-10-04'), ('2026-11-08', '2026-11-09'), ('2026-11-17', '2026-11-18'), ('2026-12-08', '2026-12-09'), ('2026-12-17', '2026-12-18'), ('2026-12-21', '2026-12-22')):
    a = rng(R, s, e, ()); i = ds.index(e); nx = ds[i+1:i+4]; b = [sum(R[d][j] for d in nx) for j in range(4)] if nx else None
    i0 = ds.index(s); pr = ds[max(0, i0-14):i0]; c = [sum(R[d][j] for d in pr) for j in range(4)]
    p(f"  {s[5:]}〜{e[8:]}: 来た100人 {100*a[3]/a[0]:.1f}件（{a[3]}/{a[0]}）｜前の14日 {100*c[3]/c[0]:.1f}" + (f"｜そのあと3日 {100*b[3]/b[0]:.1f}件（{b[3]}/{b[0]}）" if b else ''))
def meta(f):
    L = json.load(open(f))['data']['data'].splitlines(); h = L[0][L[0].index('{')+1:L[0].rindex('}')].split(',')
    return [dict(zip(h, r)) for r in csv.reader(x.strip() for x in L[1:])]
F = lambda v: 0.0 if v in (None, 'null', '') else float(v)
for f, ks, lab in (('meta_glass_agegender_raw.json', ('age', 'gender'), '年代×性別'), ('meta_glass_place_raw.json', ('publisher_platform', 'platform_position'), '配信面')):
    A = collections.defaultdict(lambda: [0]*4); B = collections.defaultdict(lambda: [0]*4)
    M = meta(f)
    for r in M:
        if r['date'] == '2026-12-14': continue
        t = A if r['date'] >= '2026-12-21' else B
        k = tuple(r[x] for x in ks)
        for i, c in enumerate(('cost', 'link_clicks', 'offsite_conversions_fb_pixel_add_to_cart', 'offsite_conversions_fb_pixel_purchase')): t[k][i] += F(r[c])
    a = [sum(v[i] for v in A.values()) for i in range(4)]; b = [sum(v[i] for v in B.values()) for i in range(4)]
    ec = sum(v[1]*(B[k][2]/B[k][1] if B[k][1] >= 30 else b[2]/b[1]) for k, v in A.items()); ep = sum(v[1]*(B[k][3]/B[k][1] if B[k][1] >= 30 else b[3]/b[1]) for k, v in A.items())
    p(f"■ ③ {lab}をそろえた見込み（Meta の数え方・12/21〜22 ↔ 12/08〜20）: クリック {a[1]:.0f}・カート {a[2]:.0f}（顔ぶれをそろえた見込み {ec:.1f}・そろえない {a[1]*b[2]/b[1]:.1f}）・買った {a[3]:.0f}（{ep:.1f}・{a[1]*b[3]/b[1]:.1f}）")
    for k, v in sorted(A.items(), key=lambda x: -x[1][1])[:8]:
        w = B[k]; p(f"    {'・'.join(k)}: クリックの割合 {v[1]/a[1]:.0%}（前 {w[1]/b[1]:.0%}）・カート {v[2]:.0f}（見込み {v[1]*w[2]/max(1,w[1]):.1f}）")
    if ks[0] == 'age':
        o = lambda T, s: sum(v[1] for k, v in T.items() if k[0] in ('45-54', '55-64', '65+'))/s
        p(f"    45歳以上のクリックの割合 {o(A, a[1]):.0%} ↔ {o(B, b[1]):.0%}")
S = json.load(open('shop_sales_raw.json')); S = S.get('data', S)
g = collections.Counter(); y = collections.Counter()
for r in S['sd']['tableData']['rows']: g[r['day']] += int(r['orders'])
for r in S['sy']['tableData']['rows']: y[r['day']] += int(r['orders'])
p('■ ④ 窓ふき2商品の注文（伸縮ガラスクリーナー＋油膜除去＆撥水ガラスクリーナー）')
for d in sorted(set(g)|set(y)):
    if d >= '2026-12-08': p(f"  {d[5:]} {g[d]}＋{y[d]}＝{g[d]+y[d]}")
pre = [d for d in g if '2026-12-08' <= d <= '2026-12-17' and d != '2026-12-14']; post = ['2026-12-19', '2026-12-20', '2026-12-21']
p(f"  伸縮ガラスクリーナーだけ: 12/08〜17（12/14 除く）{sum(g[d] for d in pre)/len(pre):.1f}件/日 → 12/19〜21 {sum(g[d] for d in post)/3:.1f}件/日")
open('close_1222.txt', 'w', encoding='utf-8').write('\n'.join(out)+'\n'); print('\n'.join(out))
