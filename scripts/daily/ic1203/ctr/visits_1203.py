# -*- coding: utf-8 -*-
"""12/03 ユーザー「クリック率低下は外的要因が濃厚？」→ 手元のデータで確かめる分。
クリック（Meta のリンククリック）が減ったとき、実際にページに着いた数（Meta の LPV・Shopify の来訪）も同じだけ減ったか。
入力: scripts/daily/o11xx・o12xx の meta_camp_*_raw.txt（キャンペーン別・1日ずつ。後のファイル＝確定値で上書き）・sess_source_*_raw.json（Shopify 入口別・日別）"""
import glob, json, collections, math
M = {}
for f in sorted(glob.glob('scripts/daily/o112[3-9]/meta_camp_*_raw.txt') + glob.glob('scripts/daily/o1130/meta_camp_*_raw.txt') + glob.glob('scripts/daily/o120*/meta_camp_*_raw.txt')):   # 列の並びを確かめた 11/22〜12/02 の分だけ
    for l in open(f, encoding='utf-8'):
        if l[0] == '#' or not l.strip() or not l[:4] == '2026': continue
        p = l.strip().split(',')
        if len(p) < 6: continue
        M[(p[0], p[1])] = [0 if x in ('', 'null') else int(float(x)) for x in p[2:6]]   # cost, imp, clk, lpv
B = [f'2026-11-{d}' for d in range(23, 30)]; A = ['2026-11-30', '2026-12-01', '2026-12-02']
def S(c, ds): return [sum(M.get((d, c), [0, 0, 0, 0])[i] for d in ds) for i in range(4)]
camps = sorted({c for _, c in M})
keep = [c for c in camps if S(c, B)[2] >= 100 and S(c, A)[2] >= 50]
ec = el = ac = al = ai = 0
print('① 同じキャンペーンの中（11/23〜29 → 11/30〜12/02）: クリック÷表示｜ページに着いた（LPV）÷表示｜LPV÷クリック')
for c in sorted(keep, key=lambda c: -S(c, A)[1]):
    b = S(c, B); a = S(c, A)
    ec += a[1] * b[2] / b[1]; el += a[1] * b[3] / b[1]; ac += a[2]; al += a[3]; ai += a[1]
    print(f'  {c}: {b[2]/b[1]:.2%} → {a[2]/a[1]:.2%}（{a[2]/a[1]/(b[2]/b[1])-1:+.0%}）｜{b[3]/b[1]:.2%} → {a[3]/a[1]:.2%}（{a[3]/a[1]/(b[3]/b[1])-1:+.0%}）｜{b[3]/b[2]:.2f} → {a[3]/a[2]:.2f}')
print(f'  合計（後の表示でそろえた・{len(keep)}キャンペーン）: クリック 見込み {ec:,.0f} → 実際 {ac:,}（{ac/ec-1:+.1%}）｜LPV 見込み {el:,.0f} → 実際 {al:,}（{al/el-1:+.1%}）｜LPV÷クリック {el/ec:.3f} → {al/ac:.3f}')
# 日別（アカウント全体）: Meta の表示・クリック・LPV と Shopify の来訪
print('\n② 日別（アカウント全体・Shopify は入口別）: 表示｜クリック率｜LPV÷表示｜social の来訪÷表示｜全部の来訪÷表示｜social÷クリック｜全部÷クリック')
SS = {}
for f in sorted(glob.glob('scripts/daily/o1[12]*/sess_source_*_raw.json')):
    j = json.load(open(f)); d = j['query'].split('SINCE ')[1][:10]
    SS[d] = {r[0]: int(r[1]) for r in j['rows']}
rowsB = [0] * 5; rowsA = [0] * 5
for d in sorted(SS):
    imp = sum(v[1] for (dd, c), v in M.items() if dd == d); clk = sum(v[2] for (dd, c), v in M.items() if dd == d); lpv = sum(v[3] for (dd, c), v in M.items() if dd == d)
    so = SS[d].get('social', 0); al_ = sum(SS[d].values())
    print(f'  {d[5:]}: {imp:,}｜{clk/imp:.2%}｜{lpv/imp:.2%}｜{so/imp:.2%}｜{al_/imp:.2%}｜{so/clk:.2f}｜{al_/clk:.2f}')
    T = rowsB if d in B else rowsA if d in A else None
    if T is not None:
        for i, v in enumerate((imp, clk, lpv, so, al_)): T[i] += v
f = lambda T, i: T[i] / T[0]
print(f'  11/23〜29 → 11/30〜12/02（アカウント全体・商品の入れ替わりを含む）: クリック率 {f(rowsB,1):.2%} → {f(rowsA,1):.2%}（{f(rowsA,1)/f(rowsB,1)-1:+.1%}）｜LPV÷表示 {f(rowsB,2):.2%} → {f(rowsA,2):.2%}（{f(rowsA,2)/f(rowsB,2)-1:+.1%}）｜social÷表示 {f(rowsB,3):.2%} → {f(rowsA,3):.2%}（{f(rowsA,3)/f(rowsB,3)-1:+.1%}）｜全部の来訪÷表示 {f(rowsB,4):.2%} → {f(rowsA,4):.2%}（{f(rowsA,4)/f(rowsB,4)-1:+.1%}）')
print(f'  social の来訪÷クリック {rowsB[3]/rowsB[1]:.3f} → {rowsA[3]/rowsA[1]:.3f}｜全部の来訪÷クリック {rowsB[4]/rowsB[1]:.3f} → {rowsA[4]/rowsA[1]:.3f}')
