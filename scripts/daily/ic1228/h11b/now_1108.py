# -*- coding: utf-8 -*-
"""12/28 11:08 ユーザー「でも今日買われてないやん」: 今日 0〜10時台を、12/15〜12/27 の同じ時間と並べる（広告費・来訪・注文・1件の広告費）。
今日の数字は 11:08 の Shopify・Meta の取得を写した（Meta はキャンペーン別の合計 43,161円＝11時台の数分を含む）。"""
import json, csv, collections, math
O = 'scripts/daily/ic1228/h10/'
t = json.load(open(O + 'meta_hourly_1215_1228_raw.json'))['data']['data']
M = collections.defaultdict(dict)
for l in t.splitlines()[1:]:
    p = l.strip().split(','); M[p[0]][int(p[1][1:3])] = [0 if x in ('', 'null') else float(x) for x in p[2:5]]
S = collections.defaultdict(dict)
for r in csv.DictReader(open('data/daily/daily_sessions_hour.csv')):
    S[r['date']][int(r['hour'])] = (int(r['visits']), int(r['cart']), int(r['buy']))
HOL = {'2026-12-19', '2026-12-20', '2026-12-26', '2026-12-27', '2026-12-21x'}
WE = {'2026-12-19', '2026-12-20', '2026-12-26', '2026-12-27'}
le = lambda k, m: sum(math.exp(-m + i * math.log(m) - math.lgamma(i + 1)) for i in range(int(k) + 1))
TV, TC, TB, TS, TCL = 642, 26, 10, 43161, 567
out = [f"今日 0〜10時台（11:08）: 広告費 {TS:,}円・来訪 {TV}・カート {TC}（{TC/TV:.1%}）・注文 {TB}（{TB/TV:.2%}）・1件の広告費 {TS/TB:,.0f}円・広告費÷3,000円 ＝ {TS/3000:.1f}件 → 実際 {TB}件（この数以下 {le(TB, TS/3000):.0%}）"]
rows = []
for d in sorted(M):
    if d == '2026-12-28' or d not in S: continue
    a = sum(M[d].get(h, [0, 0, 0])[0] for h in range(11)); v = sum(S[d].get(h, (0, 0, 0))[0] for h in range(11))
    c = sum(S[d].get(h, (0, 0, 0))[1] for h in range(11)); b = sum(S[d].get(h, (0, 0, 0))[2] for h in range(11))
    rows.append((d, a, v, c, b))
    out.append(f"{d}{'（土日）' if d in WE else ''} 広告費 {a:,.0f}・来訪 {v}・カート {c/v:.1%}・注文 {b}・1件 {a/b if b else 0:,.0f}円")
wd = [r for r in rows if r[0] not in WE]
A = sum(r[1] for r in wd); V = sum(r[2] for r in wd); B = sum(r[4] for r in wd); C = sum(r[3] for r in wd)
out.append(f"平日{len(wd)}日の合計: 1件 {A/B:,.0f}円・カート {C/V:.1%}・注文/来訪 {B/V:.2%} → 今日の見込み（広告費から）{TS*B/A:.1f}件→{TB}（この数以下 {le(TB, TS*B/A):.0%}）・（来訪から）{TV*B/V:.1f}件（{le(TB, TV*B/V):.0%}）")
out.append(f"今日より1件の広告費が高い平日 {sum((r[1]/r[4] if r[4] else 9e9) > TS/TB for r in wd)}/{len(wd)}・注文が少ない平日 {sum(r[4] < TB for r in wd)}/{len(wd)}")
open('scripts/daily/ic1228/h11b/now_1108.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
