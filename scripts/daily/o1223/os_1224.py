# -*- coding: utf-8 -*-
"""12/24 定例: 12/23 の終日を iPhone／Android に分ける（12/23 の約束）。平日は平日と比べる（祝日 11/23・12/14 は除く）。入力 fafp_1222_1223_raw.json の osd（日×OS・11/20〜12/23）"""
import json, math, collections, datetime
o = json.load(open('fafp_1222_1223_raw.json')); d = o.get('data', o); rows = d['osd']['tableData']['rows']
cols = [c['name'] for c in d['osd']['tableData']['columns']]; rows = [r if isinstance(r, dict) else dict(zip(cols, r)) for r in rows]
K = ['sessions', 'sessions_with_cart_additions', 'sessions_that_reached_checkout', 'sessions_that_completed_checkout']
T = collections.defaultdict(lambda: collections.defaultdict(lambda: [0] * 4))
for r in rows:
    for i, k in enumerate(K): T[r['session_device_os']][r['day'][:10]][i] += int(r[k])
le = lambda k, m: sum(math.exp(-m + i * math.log(m) - math.lgamma(i + 1)) for i in range(k + 1))
out = []
def P(s): print(s); out.append(s)
wk = lambda x: datetime.date.fromisoformat(x).weekday() < 5 and x not in ('2026-11-23', '2026-12-14')
P('# ' + __doc__)
for os_ in ('iOS', 'Android'):
    A = T[os_]; base = [x for x in sorted(A) if wk(x) and x <= '2026-12-18']; b = [sum(A[x][i] for x in base) for i in range(4)]
    P(f"■ {os_}: ふだんの平日 {len(base)}日（11/20〜12/18）来た100人の購入 {b[3]/b[0]*100:.2f}件・カート {b[1]/b[0]*100:.1f}%・決済画面→購入 {b[3]/b[2]*100:.0f}%")
    for x in ('2026-12-15', '2026-12-16', '2026-12-17', '2026-12-18', '2026-12-21', '2026-12-22', '2026-12-23'):
        a = A[x]; e = a[0] * b[3] / b[0]; ec = a[0] * b[1] / b[0]
        P(f"  {x[5:]}: {a[0]:,}人・カート {a[1]/a[0]*100:.1f}%（見込み {ec:.0f}→{a[1]}・以下 {le(a[1], ec):.1%}）・購入 {a[3]/a[0]*100:.2f}件（見込み {e:.1f}→{a[3]}・以下 {le(a[3], e):.1%}）・決済画面→購入 {a[3]/a[2]*100:.0f}%")
    z = [A['2026-12-21'][i] + A['2026-12-22'][i] + A['2026-12-23'][i] for i in range(4)]; e = z[0] * b[3] / b[0]; ec = z[0] * b[1] / b[0]
    P(f"  12/21〜23: 購入 見込み {e:.1f}→{z[3]}（以下 {le(z[3], e):.1%}）・カート {ec:.0f}→{z[1]}（以下 {le(z[1], ec):.1%}）")
    v = sorted((A[x][3] / A[x][0] * 100, x[5:]) for x in base + ['2026-12-21', '2026-12-22', '2026-12-23'])
    P('  低い順の平日: ' + '・'.join(f'{q} {p:.2f}' for p, q in v[:6]))
open('os_1224.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
