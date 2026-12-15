# -*- coding: utf-8 -*-
"""12/15 09時台 ユーザー「それぞれの広告商品のパフォーマンス、利益も出して欲しいな」
w1214.py（12/14 まで・Meta は 08:30 の取り直し）から、商品ごとの 前日／3日／7日／30日 の
売上・原価・広告費・利益・個数・倍率を出す。数字はスクリプトに書かず、w1214 の集計を使う。"""
import io, contextlib
g = {}
with contextlib.redirect_stdout(io.StringIO()):
    exec(open('scripts/daily/w1214.py', encoding='utf-8').read(), g)
WIN, agg, A, ACCT, ALLD, CAT = g['WIN'], g['agg'], g['A'], g['ACCT'], g['ALLD'], g['CAT']
assert ALLD[-1] == '2026-12-14'
def W(days):
    key = 'x' + '_'.join(days); WIN[key] = days; N, DC, Q, K = agg(days, key); return N, Q, K
per, out = {}, []
for lab, days in (('1', ALLD[-1:]), ('3', ALLD[-3:]), ('7', ALLD[-7:]), ('30', ALLD[-30:])):
    N, Q, K = W(days)
    for n in set(N) | set(g['MAP']):
        s = N.get(n, 0); k = K.get(n, 0); a = A(days, n)
        if s == 0 and a == 0: continue
        per.setdefault(n, {})[lab] = (s, k, a, s - k - a, Q.get(n, 0))
    per.setdefault('カタログ全部（テスト）', {})[lab] = (0, 0, CAT(days), -CAT(days), 0)
    tot = sum(N.values()) - sum(K.values()) - ACCT(days)
    out.append(f"TOTAL {lab}日 {days[0]}〜{days[-1]} 利益 {tot:,.0f}（広告 {ACCT(days):,.0f}）")
for n, v in sorted(per.items(), key=lambda x: -x[1].get('7', (0, 0, 0, 0, 0))[3]):
    row = [n]
    for lab in ('1', '3', '7', '30'):
        s, k, a, p, q = v.get(lab, (0, 0, 0, 0, 0)); m = (s - k) / a if a else None
        row.append(f"{lab}日 {p:+,.0f}（売上{s:,}・広告{a:,.0f}・{q}個・倍率{'—' if m is None else f'{m:.2f}'}）")
    out.append(' | '.join(row))
open('scripts/daily/o1214/prod_profit_1214.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
print('\n'.join(out))
