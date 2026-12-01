# -*- coding: utf-8 -*-
"""12/02 08時台 ユーザー「だって昨日の利益率悪い原因はこれでしょ？」（＝伸縮ガラスクリーナー）
12/01 の利益率を、商品を1つずつ除いた場合／ガラスクリーナーが前7日（11/24〜30）の倍率だった場合で並べる。入力は prod_profit_1201.txt と w1201.py"""
import io, contextlib, os
W = os.path.dirname(os.path.abspath(__file__)) + '/'; os.chdir(W + '../../../..')
g = {}
with contextlib.redirect_stdout(io.StringIO()): exec(open('scripts/daily/w1201.py').read(), g)
A, ALLD, agg, WIN, ACCT, CAT = g['A'], g['ALLD'], g['agg'], g['WIN'], g['ACCT'], g['CAT']
def tot(days, k):
    WIN[k] = days; N, DC, Q, K = agg(days, k); return N, K
T = ['2026-12-01']; N, K = tot(T, 'r1'); S = sum(N.values()); KK = sum(K.values()); AA = ACCT(T); P = S - KK - AA
out = []
def O(x=''): print(x); out.append(x)
O(f"12/01: 売上 {S:,}・原価 {KK:,}・広告費 {AA:,.0f}・利益 {P:+,.0f}・利益率 {P/S:.1%}")
for lab, days in (('7日 11/25〜12/01', ALLD[-7:]), ('30日 11/02〜12/01', ALLD[-30:])):
    n, k = tot(days, 'r' + days[0]); s = sum(n.values()); kk = sum(k.values()); a = ACCT(days); O(f"  参考 {lab}: 利益率 {(s-kk-a)/s:.1%}")
for n in ('伸縮ガラスクリーナー', '4-in-1マルチクリーナー', '裏起毛タッチ防寒グローブ'):
    s, k, a = N.get(n, 0), K.get(n, 0), A(T, n); O(f"  {n} を除くと: 利益 {P-(s-k-a):+,.0f}・利益率 {(P-(s-k-a))/(S-s):.1%}（この商品 売上 {s:,}・広告費 {a:,.0f}＝全体の {a/AA:.0%}・利益 {s-k-a:+,.0f}）")
c = CAT(T); O(f"  カタログを除くと: 利益 {P+c:+,.0f}・利益率 {(P+c)/S:.1%}")
pv = ALLD[-8:-1]; n7, k7 = tot(pv, 'rp'); s7 = n7['伸縮ガラスクリーナー']; kk7 = k7['伸縮ガラスクリーナー']; a7 = A(pv, '伸縮ガラスクリーナー'); m7 = (s7 - kk7) / a7; cr = kk7 / s7
s, k, a = N['伸縮ガラスクリーナー'], K['伸縮ガラスクリーナー'], A(T, '伸縮ガラスクリーナー')
gp = m7 * a; s_new = gp / (1 - cr)
O(f"  ガラスクリーナーが前7日（11/24〜30）の倍率 {m7:.2f} だったら（広告費は同じ {a:,.0f}）: ガラスの利益 {s-k-a:+,.0f} → {gp-a:+,.0f}・店の利益 {P-(s-k-a)+(gp-a):+,.0f}・利益率 {(P-(s-k-a)+(gp-a))/(S-s+s_new):.1%}")
open(W + 'rate_1201.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
