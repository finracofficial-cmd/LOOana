# -*- coding: utf-8 -*-
"""12/04 ユーザー「でも昔はもっとクリックされてたやん」（ナノガラス脱毛パッド）
キャンペーン「ナノガラス脱毛パッド」（6982162094208）の月ごと×年代×性別（Meta・5/1〜12/03）。クリック率が下がったのは「見ている人が変わった分」か「同じ人たちが押さなくなった分」か。
入力: nano_month_agegender_raw.json"""
import json, re, collections
W = '/home/user/LOOana/scripts/daily/ic1204/nano/'
z = lambda x: 0.0 if x in ('null', '') else float(x)
s = json.load(open(W + 'nano_month_agegender_raw.json'))['data']['data'].split('\n'); n0 = int(re.match(r'\[(\d+)\]', s[0]).group(1)); rows = [l.strip() for l in s[1:] if l.strip()]; assert len(rows) == n0
AGES = ('18-24', '25-34', '35-44', '45-54', '55-64', '65+'); K12 = [(a, g) for a in AGES for g in ('female', 'male')]
M = collections.defaultdict(lambda: collections.defaultdict(lambda: [0.0, 0.0, 0.0, 0.0]))
for l in rows:
    ym, age, g, c, i, k, pu = l.split(',')
    if g in ('female', 'male') and age in AGES: v = M[ym.replace('|', '-')][(age, g)]; v[0] += z(c); v[1] += z(i); v[2] += z(k); v[3] += z(pu)
out = []
def P(x=''): print(x); out.append(x)
G4 = (('女性18〜44', [(a, 'female') for a in AGES[:3]]), ('女性45以上', [(a, 'female') for a in AGES[3:]]), ('男性18〜44', [(a, 'male') for a in AGES[:3]]), ('男性45以上', [(a, 'male') for a in AGES[3:]]))
P('■ ナノガラス脱毛パッド（キャンペーン全体）月ごと: 広告費/日ではなく月の合計。全体の CPM｜クリック率｜クリック1回｜Meta 購入÷クリック ／ 4区分の 表示の割合｜クリック率｜クリック1回')
for ym in sorted(M):
    T = M[ym]; t = [sum(T[k][j] for k in K12) for j in range(4)]
    P(f"  {ym}（広告費 {t[0]/10000:,.0f}万円）: CPM {t[0]/t[1]*1000:,.0f}｜{t[2]/t[1]:.2%}｜{t[0]/t[2]:.0f}円｜{t[3]/t[2]:.2%} ／ " + '・'.join(f"{lab} {sum(T[k][1] for k in ks)/t[1]:.0%}｜{sum(T[k][2] for k in ks)/max(1,sum(T[k][1] for k in ks)):.2%}｜{sum(T[k][0] for k in ks)/max(1,sum(T[k][2] for k in ks)):.0f}円" for lab, ks in G4))
P('■ 同じ区分のクリック率（月ごと）')
for a, g in (('45-54', 'female'), ('35-44', 'female'), ('25-34', 'female'), ('18-24', 'female'), ('45-54', 'male'), ('25-34', 'male'), ('18-24', 'male')):
    P(f"  {'女性' if g == 'female' else '男性'} {a}: " + ' → '.join(f"{ym[5:]}月 {M[ym][(a, g)][2]/M[ym][(a, g)][1]:.2%}" for ym in sorted(M) if M[ym][(a, g)][1] > 500) + f"（5月 → 11月 ×{(M['2026-11'][(a, g)][2]/M['2026-11'][(a, g)][1])/(M['2026-05'][(a, g)][2]/M['2026-05'][(a, g)][1]):.2f}）")
def dec(a, b):
    A_, B_ = M[a], M[b]; ia = sum(A_[k][1] for k in K12); ib = sum(B_[k][1] for k in K12); ca = sum(A_[k][2] for k in K12) / ia; cb = sum(B_[k][2] for k in K12) / ib
    mix = sum((B_[k][1] / ib) * (A_[k][2] / A_[k][1]) for k in K12 if A_[k][1] > 0) / ca
    cpa = sum(A_[k][0] for k in K12) / ia; cpb = sum(B_[k][0] for k in K12) / ib; mixp = sum((B_[k][1] / ib) * (A_[k][0] / A_[k][1]) for k in K12 if A_[k][1] > 0) / cpa
    P(f"  {a[5:]}月 → {b[5:]}月: クリック率 {ca:.2%} → {cb:.2%}（×{cb/ca:.2f}）＝ 見ている人が変わった分 ×{mix:.2f} × 同じ区分の中 ×{cb/ca/mix:.2f}｜CPM ×{cpb/cpa:.2f} ＝ 顔ぶれの分 ×{mixp:.2f} × 同じ区分の中 ×{cpb/cpa/mixp:.2f}｜クリック1回 {cpa/ca/1000*1000:.0f} → {cpb/cb:.0f}円")
P('■ 分け方（12区分）')
for a, b in (('2026-05', '2026-11'), ('2026-05', '2026-07'), ('2026-07', '2026-09'), ('2026-09', '2026-10'), ('2026-10', '2026-11'), ('2026-09', '2026-11')): dec(a, b)
open(W + 'nano_ctr_1204.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
