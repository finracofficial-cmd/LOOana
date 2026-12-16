# -*- coding: utf-8 -*-
"""12/16 18時台: 広告セットごとに、0〜12時台 ↔ 13〜17時台（今日・昨日）の広告費・クリック率・1人呼ぶ値段。
Shopify の印（utm_content）ごとの来訪・カートを 13〜17時台の 12/02〜12/15 の割合と比べる。"""
import json, collections, math
txt = json.load(open('meta_hour_adset_1215_1216_raw.json'))['data']['data']
A = collections.defaultdict(lambda: [0.0, 0.0, 0.0])
import csv, io
for row in csv.reader(io.StringIO('\n'.join(l.strip() for l in txt.splitlines()[1:]))):
    d, hr, camp, ad = row[0], int(row[1][:2]), row[2], row[3]
    f = lambda x: 0.0 if x in ('null', '') else float(x)
    w = 'am' if hr <= 12 else ('pm' if hr <= 17 else 'ev')
    a = A[(d, w, ad)]; a[0] += f(row[4]); a[1] += f(row[5]); a[2] += f(row[6])
out = ['■ 広告セットごと（広告費｜クリック率｜1人呼ぶ値段）0〜12時台 → 13〜17時台（今日）｜昨日の13〜17時台']
ads = sorted({k[2] for k in A if k[0] == '2026-12-16'}, key=lambda x: -A[('2026-12-16', 'pm', x)][0])
tot = {w: [0, 0, 0] for w in ('am', 'pm')}; toty = [0, 0, 0]
def s(a): return f"{a[0]:>6,.0f}円｜{(a[2]/a[1] if a[1] else 0):.2%}｜{(a[0]/a[2] if a[2] else 0):>4.0f}円"
for ad in ads:
    am, pm, y = A[('2026-12-16', 'am', ad)], A[('2026-12-16', 'pm', ad)], A[('2026-12-15', 'pm', ad)]
    for i in range(3): tot['am'][i] += am[i]; tot['pm'][i] += pm[i]; toty[i] += y[i]
    out.append(f"- {ad}: {s(am)} → {s(pm)}｜昨日 {s(y)}")
out.append(f"- 合計: {s(tot['am'])} → {s(tot['pm'])}｜昨日 {s(toty)}")
# 同じ広告セットどうしでそろえた 午前→午後 のクリック率（午後の表示で重み）
num = sum(A[('2026-12-16','pm',ad)][1] * (A[('2026-12-16','am',ad)][2] / A[('2026-12-16','am',ad)][1]) for ad in ads if A[('2026-12-16','am',ad)][1] > 0)
den = sum(A[('2026-12-16','pm',ad)][1] for ad in ads if A[('2026-12-16','am',ad)][1] > 0)
clk = sum(A[('2026-12-16','pm',ad)][2] for ad in ads if A[('2026-12-16','am',ad)][1] > 0)
out.append(f"- 同じ広告セットどうし: 午後のクリック {clk:.0f} ↔ 午前のクリック率のままなら {num:.0f}（×{clk/num:.2f}）")
numy = sum(A[('2026-12-15','pm',ad)][1] * (A[('2026-12-15','am',ad)][2] / A[('2026-12-15','am',ad)][1]) for ad in ads if A[('2026-12-15','am',ad)][1] > 0 and A[('2026-12-15','pm',ad)][1] > 0)
clky = sum(A[('2026-12-15','pm',ad)][2] for ad in ads if A[('2026-12-15','am',ad)][1] > 0 and A[('2026-12-15','pm',ad)][1] > 0)
out.append(f"- 参考 昨日 12/15: 午後のクリック {clky:.0f} ↔ 午前のクリック率のままなら {numy:.0f}（×{clky/numy:.2f}）")

# Shopify の印ごと（13〜17時台）
sh = json.load(open('ut_raw.json'))
def rows(k): return sh[k]['tableData']['rows']
T = {(r['utm_campaign'], r['utm_content']): (int(r['sessions']), int(r['sessions_with_cart_additions']), int(r['sessions_that_completed_checkout'])) for r in rows('ut')}
P = {(r['utm_campaign'], r['utm_content']): (int(r['sessions']), int(r['sessions_with_cart_additions']), int(r['sessions_that_completed_checkout'])) for r in rows('utp')}
pt = (sum(v[0] for v in P.values()), sum(v[1] for v in P.values()))
exp = 0.0; got = 0; ses = 0
out.append('\n■ Shopify の印ごと 13〜17時台: 今日 来訪・カート ↔ 12/02〜12/15 の同じ時間のカート率で見込んだカート')
for k, (s_, c_, d_) in sorted(T.items(), key=lambda x: -x[1][0]):
    r = (P[k][1] / P[k][0]) if k in P and P[k][0] >= 30 else pt[1] / pt[0]
    exp += s_ * r; got += c_; ses += s_
    if s_ >= 5: out.append(f"  {str(k[0])[:16]:<16} {str(k[1])[:16]:<16} 来訪 {s_:>3}・カート {c_}（見込み {s_*r:.1f}・過去の割合 {r:.1%}）・完了 {d_}")
def pcdf(k, lam): return sum(math.exp(-lam) * lam ** i / math.factorial(i) for i in range(k + 1))
out.append(f"- 合計: 来訪 {ses}・カート {got} ↔ 印ごとの過去の割合で見込むと {exp:.1f}（この数以下 {pcdf(got, exp):.1%}）・印をそろえない過去の割合 {pt[1]/pt[0]:.2%} なら {ses*pt[1]/pt[0]:.1f}")
open('adset_h17_1216.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
