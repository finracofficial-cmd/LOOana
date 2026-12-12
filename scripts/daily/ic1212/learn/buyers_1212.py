# -*- coding: utf-8 -*-
"""12/12 10:5x ユーザー「多少なりとも購入する層に変えた説は？」
確かめられること: ①同じ年代×性別の中で、見せる値段（CPM）・押す割合・買う割合は今日だけ違うか（14日の日ごとの幅と比べる）
②今日買った人は、前に買ったことのある人（リピート）に寄っているか
入力: meta_age_gender_1128_1212_raw.json（10:4x 取得・12/12 は途中）・shop_new_returning_1128_1212_raw.json（10:5x 取得）。数字はここに書かない"""
import json, collections, statistics as st, math, os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
out = []
def P(s=''): print(s); out.append(s)
f = lambda s: 0.0 if s in ('null', '') else float(s)
A = collections.defaultdict(lambda: collections.defaultdict(lambda: [0.0] * 5))
for l in json.load(open('meta_age_gender_1128_1212_raw.json'))['data'].splitlines()[1:]:
    q = l.strip().split(',')
    if q[1] == 'Unknown' or q[2] == 'unknown': continue
    x = A[q[0]][(q[1], q[2])]
    for i in range(5): x[i] += f(q[3 + i])
days = sorted(A); TD = days[-1]; T = A[TD]
P(f'■ ① 同じ年代×性別の中（今日 {TD[5:]} の顔ぶれにそろえた値・今日は途中）')
rows = {}
for d in days:
    a = A[d]
    cpm = sum(T[k][1] * (a[k][0] / a[k][1] * 1000) for k in T if a[k][1]) / sum(T[k][1] for k in T if a[k][1])
    ctr = sum(T[k][1] * (a[k][2] / a[k][1]) for k in T if a[k][1]) / sum(T[k][1] for k in T if a[k][1])
    atc = sum(T[k][2] * (a[k][3] / a[k][2]) for k in T if a[k][2]) / sum(T[k][2] for k in T if a[k][2])
    pur = sum(T[k][2] * (a[k][4] / a[k][2]) for k in T if a[k][2]) / sum(T[k][2] for k in T if a[k][2])
    rows[d] = (cpm, ctr, atc, pur)
    P(f"  {d[5:]}: 見せる値段 {cpm:,.0f}円・押す割合 {ctr:.2%}・カート÷クリック {atc:.1%}・購入÷クリック {pur:.2%}（クリック {sum(v[2] for v in a.values()):.0f}・購入 {sum(v[4] for v in a.values()):.0f}）")
prev = [d for d in days if d != TD]
for i, name, fm in ((0, '見せる値段', '{:,.0f}円'), (1, '押す割合', '{:.2%}'), (2, 'カート÷クリック', '{:.1%}'), (3, '購入÷クリック', '{:.2%}')):
    xs = [rows[d][i] for d in prev]; t = rows[TD][i]
    P(f"  {name}: その前の{len(xs)}日 {fm.format(min(xs))}〜{fm.format(max(xs))}（真ん中 {fm.format(st.median(xs))}）→ 今日 {fm.format(t)}（今日より低い日 {sum(1 for x in xs if x < t)}/{len(xs)}）")
B = collections.defaultdict(lambda: [0.0] * 5)
BAD = ['2026-12-09', '2026-12-10', '2026-12-11']
for d in BAD:
    for k, v in A[d].items():
        for i in range(5): B[k][i] += v[i]
n = u1 = u2 = u3 = 0
P(f'  区分ごと（悪かった3日 → 今日・今日のクリック20以上の区分）')
for k in sorted(T):
    t = T[k]; b = B[k]
    if t[2] < 20: continue
    n += 1; u1 += t[0] / t[1] > b[0] / b[1]; u2 += t[2] / t[1] > b[2] / b[1]; u3 += t[4] / t[2] > b[4] / b[2]
    P(f"    {k[1]} {k[0]}: 見せる値段 {b[0]/b[1]*1000:,.0f} → {t[0]/t[1]*1000:,.0f}円・押す割合 {b[2]/b[1]:.2%} → {t[2]/t[1]:.2%}・購入÷クリック {b[4]/b[2]:.2%} → {t[4]/t[2]:.2%}（今日 {t[2]:.0f}クリック・購入 {t[4]:.0f}）")
P(f"  {n}区分のうち 今日のほうが高い: 見せる値段 {u1}・押す割合 {u2}・購入÷クリック {u3}")
P()
P('■ ② 買った人は、前に買ったことのある人（リピート）に寄ったか（Shopify・注文数）')
R = collections.defaultdict(lambda: [0, 0])
for r in json.load(open('shop_new_returning_1128_1212_raw.json'))['data']['tableData']['rows']:
    R[r['day']][0 if r['new_or_returning_customer'] == 'New' else 1] += int(r['orders'])
def pb(k, n_, p):  # P(X<=k)
    return sum(math.comb(n_, i) * p ** i * (1 - p) ** (n_ - i) for i in range(k + 1))
base = [d for d in sorted(R) if d < BAD[0]]
bn = sum(R[d][0] for d in base); br = sum(R[d][1] for d in base); p0 = br / (bn + br)
P(f"  {base[0][5:]}〜{base[-1][5:]}（{len(base)}日）: 注文 {bn+br}・うちリピート {br}（{p0:.1%}）｜日ごと " + '・'.join(f"{d[8:]}日 {R[d][1]}/{sum(R[d])}" for d in base))
b3n = sum(R[d][0] for d in BAD); b3r = sum(R[d][1] for d in BAD)
P(f"  悪かった3日（12/09〜12/11）: 注文 {b3n+b3r}・うちリピート {b3r}（{b3r/(b3n+b3r):.1%}）｜その前の割合なら {p0*(b3n+b3r):.1f}件・{b3r}件以下は {pb(b3r, b3n+b3r, p0):.1%}")
tn, tr = R[TD]
P(f"  今日（{TD[5:]}・途中）: 注文 {tn+tr}・うちリピート {tr}（{tr/(tn+tr):.1%}）｜その前の割合なら {p0*(tn+tr):.1f}件・{tr}件以下は {pb(tr, tn+tr, p0):.1%}・{tr}件以上は {1-pb(tr-1, tn+tr, p0):.1%}")
open('buyers_1212.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
