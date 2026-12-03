# -*- coding: utf-8 -*-
"""12/04: 配信中のキャンペーンごとに、クリック1回の値段と「クリック1回の粗利」（7日 11/27〜12/03）を並べる。倍率 ＝ クリック1回の粗利 ÷ クリック1回の値段。
あわせて、出してからの日数・最初の14日と直近7日のクリック率／クリック1回（キャンペーン日別・Meta）、裏起毛タッチ防寒グローブ V2 が7日（11/30〜12/06）で 1.25 に届く見込み。
入力: w1203.py（data/daily）・cpc_history_1204.py と同じキャンペーン日別・o11xx〜o1203/orders_by_product_*.txt"""
import io, contextlib, collections, json, re, glob, math, datetime as dt
R = '/home/user/LOOana/'; W = R + 'scripts/daily/ic1204/cpc/'
import os; os.chdir(R)
g = {}
with contextlib.redirect_stdout(io.StringIO()): exec(open('scripts/daily/w1203.py').read(), g)
A, ALLD, agg, WIN = g['A'], g['ALLD'], g['agg'], g['WIN']
def tot(days):
    k = 'p' + days[0] + days[-1]; WIN[k] = days; N, DC, Q, K = agg(days, k); return N, K, Q
z = lambda x: 0.0 if x in ('null', '') else float(x)
def table(f):
    s = json.load(open(f))['data']['data'].split('\n'); return [l.strip() for l in s[1:] if l.strip()]
C = collections.defaultdict(lambda: [0.0, 0.0, 0.0])
for l in table(R + 'scripts/daily/ic1201/cpmsale/meta_camp_daily_0201_1130_raw.json'):
    head, c, i, k = l.rsplit(',', 3); d, camp = head.split(',', 1); v = C[(camp, d)]; v[0] += z(c); v[1] += z(i); v[2] += z(k)
for f_, keep in (('scripts/daily/o1202/meta_camp_1201_1202_raw.txt', ('2026-12-01',)), ('scripts/daily/o1203/meta_camp_1202_1203_raw.txt', ('2026-12-02', '2026-12-03'))):
    for l in open(R + f_, encoding='utf-8'):
        if l.startswith('#') or not l.strip(): continue
        head, c, i, k, lpv, atc, pu = l.strip().rsplit(',', 6); d, camp = head.split(',', 1)
        if d in keep: v = C[(camp, d)]; v[0] += float(c); v[1] += float(i); v[2] += float(k)
def cagg(c, ds):
    t = [0.0, 0.0, 0.0]
    for d in ds:
        v = C.get((c, d))
        if v: t[0] += v[0]; t[1] += v[1]; t[2] += v[2]
    return t
OB = collections.defaultdict(dict)
for f in sorted(glob.glob('scripts/daily/o1*/orders_by_product_*.txt')):
    for l in open(f):
        q = l.strip().split(',')
        if len(q) >= 3 and q[0][:5] == '2026-' and q[2].isdigit(): OB[q[1]][q[0]] = int(q[2])
out = []
def P(x=''): print(x); out.append(x)
LIST = (('伸縮ガラスクリーナー', '伸縮ガラスクリーナー', '伸縮ガラスクリーナー'), ('ナノガラス脱毛パッド', 'ナノガラス脱毛パッド', 'ナノガラス脱毛パッド'), ('2WAY防眩サンバイザー', '2WAY防眩サンバイザー', '2WAY防眩サンバイザー'), ('ワイド水切りワイパー', 'ワイド水切りワイパー', 'ワイド水切りワイパー'),
        ('W固定スマホ車載ホルダー', 'W固定スマホ車載ホルダー', 'W固定スマホ車載ホルダー'), ('スマートノーズEMS美顔器 v2', 'スマートノーズEMS美顔器', 'スマートノーズEMS美顔器v2'), ('快適マジックインソール v3', '快適マジックインソール', '快適マジックインソール v3'), ('クリアビューレインガードフィルム v2', 'クリアビューレインガードフィルム', 'クリアビューレインガードフィルムv2'),
        ('4-in-1マルチクリーナー', '4-in-1マルチクリーナー', '4-in-1マルチクリーナー'), ('360°マルチクリップ車載スマホホルダー', '360°マルチクリップ車載スマホホルダー', '360°マルチクリップ車載スマホホルダー'), ('ナノガラス爪やすり', 'ナノガラス爪やすり', 'ナノガラス爪やすり'), ('裏起毛タッチ防寒グローブ V2', '裏起毛タッチ防寒グローブ', '裏起毛タッチ防寒グローブV2'), ('ワイパーリフレッシュツール', 'ワイパーリフレッシュツール', 'ワイパーリフレッシュツール'))
D7 = ALLD[-7:]; N7, K7, Q7 = tot(D7)
P('■ 配信中の商品: 直近7日（11/27〜12/03。途中から出した商品は出してから）の クリック1回の値段 ↔ クリック1回の粗利 ＝ 倍率｜1.25 に要るクリック1回の値段｜出してからの日数・最初の14日 → 直近7日の クリック率・CPM・クリック1回')
rows = []
for nm, n, camp in LIST:
    ds_all = sorted(d for (cc, d), v in C.items() if cc == camp and v[0] >= 1000); first = ds_all[0]; age = (dt.date.fromisoformat('2026-12-03') - dt.date.fromisoformat(first)).days + 1
    t7 = cagg(camp, D7); gp = N7.get(n, 0) - K7.get(n, 0); a = A(D7, n); o = sum(OB[n].get(d, 0) for d in D7)
    f14 = cagg(camp, [d for d in ds_all if (dt.date.fromisoformat(d) - dt.date.fromisoformat(first)).days < 14])
    rows.append((gp / a if a else 0, nm, age, t7, gp, a, o, f14))
for m, nm, age, t7, gp, a, o, f14 in sorted(rows, reverse=True):
    s_ = f"  {nm}: クリック1回 {t7[0]/t7[2]:.0f}円 ↔ 粗利 {gp/t7[2]:.0f}円 ＝ 倍率 {m:.2f}（利益 {gp-a:+,.0f}・注文 {o}・注文÷クリック {o/t7[2]:.2%}・1注文の粗利 {gp/o if o else 0:,.0f}）｜1.25 の線 {gp/t7[2]/1.25:.0f}円｜{age}日目"
    if age > 21: s_ += f"・クリック率 {f14[2]/f14[1]:.2%} → {t7[2]/t7[1]:.2%}（×{(t7[2]/t7[1])/(f14[2]/f14[1]):.2f}）・CPM {f14[0]/f14[1]*1000:,.0f} → {t7[0]/t7[1]*1000:,.0f}（×{(t7[0]/t7[1])/(f14[0]/f14[1]):.2f}）・クリック1回 {f14[0]/f14[2]:.0f} → {t7[0]/t7[2]:.0f}円（×{(t7[0]/t7[2])/(f14[0]/f14[2]):.2f}）"
    else: s_ += f"・クリック率 {t7[2]/t7[1]:.2%}・CPM {t7[0]/t7[1]*1000:,.0f}"
    P(s_)
# 店全体
ta = sum(C[(c, d)][0] for (c, d) in list(C) if d in D7); tk = sum(C[(c, d)][2] for (c, d) in list(C) if d in D7); tg = sum(N7.values()) - sum(K7.values())
P(f"  店全体（7日）: クリック1回 {ta/tk:.0f}円 ↔ 粗利 {tg/tk:.0f}円 ＝ 倍率 {tg/ta:.2f}。クリック1回が 11/1〜24 の 81円なら、同じ買われ方で倍率 {tg/tk/81:.2f}・12/03 の値段（113円）なら {tg/tk/113:.2f}")
# グローブ V2
P()
P('■ 裏起毛タッチ防寒グローブ V2 が 7日（11/30〜12/06）で倍率 1.25 に届く見込み')
ds = [d for d in ALLD if d >= '2026-11-30']; N, K, Q = tot(ds); n = '裏起毛タッチ防寒グローブ'; gp = N.get(n, 0) - K.get(n, 0); a = A(ds, n); q = Q.get(n, 0); o = sum(OB[n].get(d, 0) for d in ds); t = cagg('裏起毛タッチ防寒グローブV2', ds)
per = gp / q; rest = 3 * 8000; need_gp = 1.25 * (a + rest) - gp; need_q = math.ceil(need_gp / per)
lam_cost = q / a * rest                     # 4日の「個数÷広告費」が続く場合
P(f"  4日（11/30 17:53〜12/03）: 広告費 {a:,.0f}・{o}注文・{q}個・粗利 {gp:,.0f}・倍率 {gp/a:.2f}・利益 {gp-a:+,.0f}・クリック {t[2]:.0f}（クリック1回 {a/t[2]:.0f}円・クリック1回の粗利 {gp/t[2]:.0f}円・1.25 の線 {gp/t[2]/1.25:.0f}円）")
pge = lambda k, l: 1 - sum(math.exp(-l) * l ** i / math.factorial(i) for i in range(k))
P(f"  残り3日（12/04〜06・日予算 8,000 を使い切るとして 24,000円）で 1.25 に届くには 粗利 {need_gp:,.0f}＝{need_q}個以上（1個の粗利 {per:,.0f}円）。これまでの売れ方（広告費1万円あたり {q/a*10000:.2f}個）が続けば 3日で {lam_cost:.1f}個 → {need_q}個以上は {pge(need_q, lam_cost):.1%}")
best = 4 / 6650 * rest; P(f"  いちばん良かった日（12/02・6,650円で4個）の売れ方が3日続いても {best:.1f}個 → {need_q}個以上は {pge(need_q, best):.0%}")
P(f"  このままの売れ方で 12/06 まで続けた場合の残り3日の利益の見込み: {(gp/a-1)*rest:+,.0f}円（倍率 {gp/a:.2f} × 24,000円）")
open(W + 'products_1204.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
