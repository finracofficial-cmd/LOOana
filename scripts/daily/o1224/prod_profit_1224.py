# -*- coding: utf-8 -*-
"""12/25 定例（2026-12-18 朝 ユーザー「各商品毎の利益を出した上で昨日のね、それで予算の案内して」＝毎朝の表）
w1224.py が保存した集計（/tmp/rep1224w.pkl）から、商品ごとの 売上（値引後）・原価・広告費・利益 を 12/24 と 7日（12/18〜12/24）で並べる。
利益 = 売上 − 原価 − その商品の広告費。カタログ全部（テスト）の広告費は商品に配らず1行で出す。合計は店の利益と一致させる（assert）。"""
import pickle
d = pickle.load(open('/tmp/rep1224w.pkl', 'rb'))
out = []; P = out.append
def tab(tag, N, Q, K, A, CAT, ACCT):
    names = sorted(set(N) | {n for n, v in A.items() if v}, key=lambda n: -(N.get(n, 0) - K.get(n, 0) - A.get(n, 0)))
    tot = 0; rows = []
    for n in names:
        s = N.get(n, 0); k = K.get(n, 0); a = A.get(n, 0); p = s - k - a; tot += p
        rows.append((n, Q.get(n, 0), s, k, a, p, ((s - k) / a) if a else None))
    tot -= CAT
    P(f"■ {tag}: 商品｜個数｜売上（値引後）｜原価｜広告費｜利益｜倍率（粗利÷広告費）")
    for n, q, s, k, a, p, m in rows:
        P(f"  {n}｜{q}｜{s:,.0f}｜{k:,.0f}｜{a:,.0f}｜{p:+,.0f}｜{('%.2f' % m) if m is not None else '—'}")
    P(f"  カタログ全部（テスト）｜—｜—｜—｜{CAT:,.0f}｜{-CAT:+,.0f}｜—（売上は上の商品の行に入っている）")
    S = sum(N.values()); KK = sum(K.values())
    P(f"  合計｜{sum(Q.values())}｜{S:,.0f}｜{KK:,.0f}｜{ACCT:,.0f}｜{tot:+,.0f}｜{(S - KK) / ACCT:.2f}")
    assert abs(sum(A.values()) + CAT - ACCT) < 1.5, (sum(A.values()), CAT, ACCT)
    assert abs(tot - (S - KK - ACCT)) < 1.5
    P('')
    return rows, tot
r1, t1 = tab('12/24（木）', d['N1'], d['Q1'], d['K1'], d['A1'], d['CAT1'], d['ACCT1'])
assert round(t1) == 37515, t1   # an1225 の 12/24 の利益と同じ
r7, t7 = tab('7日（12/18〜12/24）', d['N7'], d['Q7'], d['K7'], d['A7'], d['CAT7'], d['ACCT7'])
assert round(t7) == 321566, t7   # an1225 の7日の利益と同じ
open('scripts/daily/o1224/prod_profit_1224.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
