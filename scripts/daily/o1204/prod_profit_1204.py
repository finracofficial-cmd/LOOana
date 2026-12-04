# -*- coding: utf-8 -*-
"""12/05 朝 ユーザー「各商品の利益含めた表も出して」
12/04 の商品別: 注文・個数・売上（値引後）・原価・広告費・利益・倍率・利益率 ＋ 直近7日（11/28〜12/04）の倍率・利益。w1204.py の積み直し（data/daily の CSV）をそのまま使う。
広告費は 12/05 02時台の暫定（o1204/meta_camp_1203_1204_raw.txt）。カタログは商品に分けられないので別の行。合計は店全体の利益と一致することを確かめる"""
import io, contextlib, os
D0 = os.path.dirname(os.path.abspath(__file__)); os.chdir(os.path.join(D0, '..', '..', '..'))
g = {}
with contextlib.redirect_stdout(io.StringIO()): exec(open('scripts/daily/w1204.py').read(), g)
A, ALLD, agg, WIN, ACCT, CAT = g['A'], g['ALLD'], g['agg'], g['WIN'], g['ACCT'], g['CAT']
T = ['2026-12-04']; assert ALLD[-1] == T[0]
WIN['pp'] = T; N, DC, Q, K = agg(T, 'pp')
O1 = {}
for l in open(os.path.join(D0, 'orders_by_product_1203_1204.txt')):
    if l[0] == '#': continue
    p = l.strip().split(',')
    if p[0] == T[0]: O1[p[1]] = int(p[2])
D7 = ALLD[-7:]; WIN['pp7'] = D7; N7, DC7, Q7, K7 = agg(D7, 'pp7')
names = set(N) | {n for n in g['ALLN'] if A(T, n)}
rows = []
for n in names:
    s = N.get(n, 0); k = K.get(n, 0); a = A(T, n); rows.append((n, O1.get(n, 0), Q.get(n, 0), s, k, a, s - k - a))
rows.sort(key=lambda r: -r[6])
out = []
def P(x=''): print(x); out.append(x)
P('商品｜注文｜個数｜売上（値引後）｜原価｜広告費｜利益｜倍率｜利益率｜7日の倍率｜7日の利益')
for n, o, q, s, k, a, p in rows:
    a7 = A(D7, n); g7 = N7.get(n, 0) - K7.get(n, 0)
    P(f"{n}｜{o}｜{q}｜{s:,}｜{k:,}｜{a:,.0f}｜{p:+,.0f}｜{(s-k)/a if a else float('nan'):.2f}｜{p/s if s else float('nan'):.1%}｜{g7/a7 if a7 else float('nan'):.2f}｜{g7-a7:+,.0f}")
cat = CAT(T)
P(f"カタログ全部（テスト）｜—｜—｜—｜—｜{cat:,.0f}｜{-cat:+,.0f}｜—｜—｜—｜{-CAT(D7):+,.0f}")
S = sum(r[3] for r in rows); KK = sum(r[4] for r in rows); AA = sum(r[5] for r in rows) + cat; PP = sum(r[6] for r in rows) - cat
assert abs(AA - ACCT(T)) < 1 and abs(S - g['STORE'][T[0]]) < 1, (AA, ACCT(T), S)
s7 = sum(N7.values()); k7 = sum(K7.values()); a7 = ACCT(D7)
P(f"合計｜{sum(r[1] for r in rows)}｜{sum(r[2] for r in rows)}｜{S:,}｜{KK:,}｜{AA:,.0f}｜{PP:+,.0f}｜{(S-KK)/AA:.2f}｜{PP/S:.1%}｜{(s7-k7)/a7:.2f}｜{s7-k7-a7:+,.0f}")
P(f"（注文の合計は商品ごとの注文を足した数。1つの注文に2商品が入ると2回数える。店の注文は {g['json'].load(open('scripts/daily/o1204/store_1204_raw.json'))['rows'][0][4]}件）")
open(os.path.join(D0, 'prod_profit_1204.txt'), 'w', encoding='utf-8').write('\n'.join(out) + '\n')
