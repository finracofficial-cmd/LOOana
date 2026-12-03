# -*- coding: utf-8 -*-
"""12/04 ユーザー「クリック率らへんの話よく分からない。分かりやすくまとめて対策を出して。なぜ過去がうまくいってたのかも」
時期ごとに「1,000回見せる値段（CPM）」「1,000回見せて押す人数」「1人呼ぶ値段（クリック1回）」「呼んだ1人から残る粗利」「倍率」「利益/日」を並べる。
売上・原価・広告費は data/daily（Shopify・6/29〜。w1203.py の積み直し）、表示・クリックは Meta のアカウント日別（ic1204/cpc/acct_daily_20251215_1203_raw.json）。
5〜6月は data/daily が無いので Meta の数字だけ（Meta 計上の売上÷クリック）。"""
import io, contextlib, json, re, os, collections, datetime as dt
R = '/home/user/LOOana/'; os.chdir(R)
g = {}
with contextlib.redirect_stdout(io.StringIO()): exec(open('scripts/daily/w1203.py').read(), g)
A, ALLD, agg, WIN, ACCT = g['A'], g['ALLD'], g['agg'], g['WIN'], g['ACCT']
def tot(days):
    k = 's' + days[0] + days[-1]; WIN[k] = days; N, DC, Q, K = agg(days, k); return sum(N.values()), sum(K.values()), ACCT(days), N, K
z = lambda x: 0.0 if x in ('null', '') else float(x)
s = json.load(open('scripts/daily/ic1204/cpc/acct_daily_20251215_1203_raw.json'))['data']['data'].split('\n')
AC = {}
for l in s[1:]:
    if l.strip(): p = l.strip().split(','); AC[p[0]] = [z(x) for x in p[1:]]   # cost, imp, reach, clicks, lpv, atc, pu, value
out = []
def P(x=''): print(x); out.append(x)
rng = lambda a, b: [d for d in sorted(AC) if a <= d <= b and AC[d][0] > 0]
P('■ Meta だけ（全期間）: 1,000回見せる値段｜1,000回で押す人数｜1人呼ぶ値段｜押した100人のうち買う人（Meta 計上）｜押した1人あたりの売上（Meta 計上）｜Meta 売上÷広告費｜広告費/日')
for lab, a, b in (('4月', '2026-04-01', '2026-04-30'), ('5月', '2026-05-01', '2026-05-31'), ('6月', '2026-06-01', '2026-06-30'), ('7月', '2026-07-01', '2026-07-31'), ('8月', '2026-08-01', '2026-08-31'), ('9月', '2026-09-01', '2026-09-30'), ('10月', '2026-10-01', '2026-10-31'), ('11/1〜24', '2026-11-01', '2026-11-24'), ('11/25〜12/03', '2026-11-25', '2026-12-03'), ('11/30〜12/03', '2026-11-30', '2026-12-03')):
    ds = rng(a, b); c, i, _, k, _, _, pu, val = (sum(AC[d][j] for d in ds) for j in range(8))
    P(f"  {lab}: {c/i*1000:,.0f}円｜{k/i*1000:.0f}人｜{c/k:.0f}円｜{pu/k*100:.1f}人｜{val/k:.0f}円｜{val/c:.2f}｜{c/len(ds):,.0f}")
P()
P('■ Shopify の売上・原価と合わせる（6/29〜）: 1人呼ぶ値段 ↔ 呼んだ1人から残る粗利 ＝ 倍率｜利益/日｜広告費/日｜押した100人のうちの注文（Shopify の全注文 ÷ Meta のクリック）｜1注文の粗利')
OR = {}
import csv
for r_ in csv.DictReader(open('data/daily/daily_order_bands.csv')): OR[r_['date']] = int(r_['orders'])
P(f"  （注文数の記録は {min(OR)}〜）")
for lab, a, b in (('7/17〜31', '2026-07-17', '2026-07-31'),   # 7/16 以前はナノガラス脱毛パッドの色別の記録が無く、原価を積めない
                   ('8月', '2026-08-01', '2026-08-31'), ('9月', '2026-09-01', '2026-09-30'), ('10月', '2026-10-01', '2026-10-31'), ('11/1〜24', '2026-11-01', '2026-11-24'), ('11/25〜12/03', '2026-11-25', '2026-12-03'), ('11/30〜12/03', '2026-11-30', '2026-12-03'), ('12/03', '2026-12-03', '2026-12-03')):
    ds = [d for d in ALLD if a <= d <= b]; sl, k_, ad, N, K = tot(ds); clk = sum(AC[d][3] for d in ds); n = len(ds); gp = sl - k_
    od = [d for d in ds if d in OR]; o = sum(OR[d] for d in od); co = sum(AC[d][3] for d in od); gpo = (lambda t: (t[0] - t[1]) / o)(tot(od)) if od and o else 0
    P(f"  {lab}（{n}日）: {ad/clk:.0f}円 ↔ {gp/clk:.0f}円 ＝ {gp/ad:.2f}｜利益 {(gp-ad)/n:,.0f}/日｜広告費 {ad/n:,.0f}/日｜" + (f"{o/co*100:.1f}人｜{gpo:,.0f}円" if od and len(od) == n else '（注文数の記録なし）'))
P()
P('■ 7/17〜31 と 11/25〜12/03 の商品（利益の多い順・上位8）: 利益/日・倍率・広告費/日')
for lab, a, b in (('7/17〜31', '2026-07-17', '2026-07-31'), ('11/25〜12/03', '2026-11-25', '2026-12-03')):
    ds = [d for d in ALLD if a <= d <= b]; sl, k_, ad, N, K = tot(ds); rows = []
    for n in N:
        a_ = A(ds, n)
        if a_ > 0: rows.append(((N[n] - K.get(n, 0) - a_) / len(ds), n, (N[n] - K.get(n, 0)) / a_, a_ / len(ds)))
    rows.sort(reverse=True)
    P(f"  {lab}: 利益 2万円/日以上 {sum(1 for r in rows if r[0] >= 20000)}本・1万円/日以上 {sum(1 for r in rows if r[0] >= 10000)}本｜" + '・'.join(f"{n} {p:,.0f}（{m:.2f}・{a_:,.0f}）" for p, n, m, a_ in rows[:8]))
open('scripts/daily/ic1204/simple/simple_1204.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
