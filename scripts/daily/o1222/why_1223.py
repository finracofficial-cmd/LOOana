# -*- coding: utf-8 -*-
"""12/23 定例: 12/22（火・終日）を平日どうしで比べ、利益の差を 人数・1人の広告費・買う割合・1注文の粗利 に分ける。
もと: ic1222/root/weekday_1222.py の agg と money_1222.py の分け方（入れ替え方の平均）。入力は 12/22 までの保存済みファイル。1人の広告費＝広告費÷来訪"""
import io, contextlib, itertools, math
B = '/home/user/LOOana/scripts/daily/'
src = open(B + 'ic1222/root/weekday_1222.py', encoding='utf-8').read()
src = src.replace("scripts/daily/o1221/", "scripts/daily/o1222/").replace('sess_daily_1004_1221', 'sess_daily_1004_1222').replace('meta_acct_daily_1004_1221', 'meta_acct_daily_1004_1222').replace('datetime.date(2026, 12, 21) - ', 'datetime.date(2026, 12, 22) - ')
src = src[:src.index("open('weekday_1222.txt'")]
g = {}
with contextlib.redirect_stdout(io.StringIO()): exec(src, g)
agg, off, wk = g['agg'], g['off'], g['wk']
days = [d for w in wk.values() for k in (0, 1) for d in w[k]]
R_ = lambda a, b, k: agg([d for d in days if a <= d <= b and off(d) == k])
out = []
def p(s): out.append(s); print(s)
def dec(A, C, lab):
    K = ['ses', 'cvr', 'gpo', 'cost']; f = lambda v: v['ses'] * (v['cvr'] * v['gpo'] - v['cost']); R = dict.fromkeys(K, 0); P = list(itertools.permutations(K))
    for q in P:
        v = {k: A[k] for k in K}
        for k in q: a = f(v); v[k] = C[k]; R[k] += (f(v) - a) / len(P)
    p(f"{lab}: 利益/日 {f(A):,.0f} → {f(C):,.0f}（{f(C)-f(A):+,.0f}）＝ 人数 {R['ses']:+,.0f}〔{A['ses']:,.0f}→{C['ses']:,.0f}人〕・1人の広告費 {R['cost']:+,.0f}〔{A['cost']:.0f}→{C['cost']:.0f}円〕・買う割合 {R['cvr']:+,.0f}〔{A['cvr']:.2%}→{C['cvr']:.2%}〕・1注文の粗利 {R['gpo']:+,.0f}〔{A['gpo']:,.0f}→{C['gpo']:,.0f}円〕")
le = lambda k, m: sum(math.exp(-m) * m**i / math.factorial(i) for i in range(k + 1))
Y = agg(['2026-12-22'])
p('■ ' + __doc__.split('\n')[0]); dec(R_('2026-12-07', '2026-12-18', False), Y, '12/07〜18 の平日 → 12/22'); dec(R_('2026-12-15', '2026-12-18', False), Y, '先週の平日 → 12/22'); dec(agg(['2026-12-21']), Y, '12/21 → 12/22'); dec(R_('2026-11-09', '2026-11-20', False), Y, '11/09〜20 の平日 → 12/22')
c = R_('2026-12-07', '2026-12-18', False)['cvr']; m = c * Y['ses']; p(f"来た人 {Y['ses']:.0f}人 × ふだんの平日 {c:.2%} ＝ {m:.1f}件 → 実際 {Y['ord']:.0f}件（この数以下 {le(int(Y['ord']), m):.0%}）")
for d in ('2026-12-07','2026-12-08','2026-12-09','2026-12-10','2026-12-11','2026-12-15','2026-12-16','2026-12-17','2026-12-18','2026-12-21','2026-12-22'):
    a = agg([d]); p(f"  {d[5:]}: 利益 {a['prof']:,.0f}・倍率 {a['mer']:.2f}・広告費 {a['ad']:,.0f}・{a['ses']:,.0f}人・1人 {a['cost']:.0f}円・買う {a['cvr']:.2%}・注文 {a['ord']:.0f}")
open(B + 'o1222/why_1223.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
