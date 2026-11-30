# -*- coding: utf-8 -*-
"""12/01 ユーザー「広告してる各商品の利益まで知りたい」。11/30 に広告費が出た全商品（＋カタログ）の利益を
前日（11/30）・3日（11/28〜30）・7日（11/24〜30）・30日（11/1〜30）と、出してからの通算（新しい商品）で並べる。
w1130.py の積み直し関数（agg・A）をそのまま使う（CSV の実測のみ）。利益＝売上（値引後）−原価−広告費。決済手数料（売上の約3.5%）は引く前。11/30 の広告費は 12/01 00時台の暫定"""
import io, contextlib, os
g = {}
with contextlib.redirect_stdout(io.StringIO()): exec(open('scripts/daily/w1130.py').read(), g)
A, ALLD, agg, WIN, CAT, ACCT = g['A'], g['ALLD'], g['agg'], g['WIN'], g['CAT'], g['ACCT']
def W(days):
    k = 'p' + days[0] + days[-1]; WIN[k] = days; N, DC, Q, K = agg(days, k); return N, Q, K
T = '2026-11-30'
PER = [('前日 11/30', [T]), ('3日 11/28〜30', ALLD[-3:]), ('7日 11/24〜30', ALLD[-7:]), ('30日 11/1〜30', ALLD[-30:])]
assert PER[3][1][0] == '2026-11-01' and PER[2][1][0] == '2026-11-24'
X = {lab: W(days) for lab, days in PER}
START = {'2WAY防眩サンバイザー': '2026-11-27', 'ナノガラス爪やすり': '2026-11-29', '裏起毛タッチ防寒グローブ': '2026-11-30', 'クリアビューレインガードフィルム': '2026-11-23',
         '360°マルチクリップ車載スマホホルダー': '2026-11-16', '快適マジックインソール': '2026-11-16', 'スマートノーズEMS美顔器': '2026-11-14', 'ワイド水切りワイパー': '2026-11-04', 'マグネットドアクッション': '2026-10-31'}
# 11/30 に広告費が出た商品
import json
names = [o['n'] for o in json.load(open('scripts/daily/o1130/an1201_out.json')) if o['a1']]   # an1201.py の商品表（11/30 に広告費が出た商品）
assert all(A([T], n) for n in names)
names.sort(key=lambda n: -A(ALLD[-7:], n))
out = []
def P(s=''): print(s); out.append(s)
P('■ 広告を出している商品の利益（売上（値引後）−原価−広告費・決済手数料の前）。各欄＝利益（倍率・広告費）')
tot = {lab: [0, 0, 0] for lab, _ in PER}
rows = []
for n in names:
    cells = []
    for lab, days in PER:
        N, Q, K = X[lab]; a = A(days, n); s = N.get(n, 0); k = K.get(n, 0); p = s - k - a
        t_ = tot[lab]; t_[0] += s - k; t_[1] += a; t_[2] += p
        adays = sum(1 for d in days if A([d], n))
        cells.append((p, (s - k) / a if a else None, a, Q.get(n, 0), adays, len(days)))
    rows.append((n, cells))
    f = lambda c: f"{c[0]:+,.0f}（{'—' if c[1] is None else format(c[1], '.2f')}・{c[2]:,.0f}・{c[3]}個" + (f"・広告{c[4]}日" if c[4] < c[5] else '') + '）'
    P(f"  {n}: " + ' ｜ '.join(f"{lab.split(' ')[0]} {f(c)}" for (lab, _), c in zip(PER, cells)))
for lab, days in PER:
    c = CAT(days); tot[lab][1] += c; tot[lab][2] -= c
P('  カタログ全部（テスト）: ' + ' ｜ '.join(f"{lab.split(' ')[0]} −{CAT(days):,.0f}（広告費だけ・売上は商品側に入っている）" for lab, days in PER))
P('  上の合計（カタログを引いたもの）: ' + ' ｜ '.join(f"{lab.split(' ')[0]} {tot[lab][2]:+,.0f}（倍率 {tot[lab][0]/tot[lab][1]:.2f}・広告費 {tot[lab][1]:,.0f}）" for lab, _ in PER))
SH = {}
for lab, days in PER:
    N, Q, K = X[lab]; SH[lab] = sum(N.values()) - sum(K.values()) - ACCT(days)
P('  店全体: ' + ' ｜ '.join(f"{lab.split(' ')[0]} {SH[lab]:+,.0f}（差 {SH[lab]-tot[lab][2]:+,.0f}＝今は広告を止めた商品・広告なしで売れた商品）" for lab, _ in PER))
P('  （7日・30日の1日あたり）' + ' ｜ '.join(f"{n}: 7日 {c[2][0]/7:+,.0f}/日・30日 {c[3][0]/c[3][4]:+,.0f}/広告日" for n, c in rows))
P('■ 出してからの通算（11月に出した商品・出し直し）')
for n, st in START.items():
    if n not in names: continue
    days = [d for d in ALLD if d >= st]; N, Q, K = W(days); a = A(days, n); s = N.get(n, 0); k = K.get(n, 0)
    P(f"  {n}（{st}〜・{len(days)}日）: 利益 {s-k-a:+,.0f}（倍率 {(s-k)/a:.2f}・広告費 {a:,.0f}・{Q.get(n,0)}個・1日あたり {(s-k-a)/len(days):+,.0f}）")
open(os.path.dirname(os.path.abspath(__file__)) + '/prod_profit_1201.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
