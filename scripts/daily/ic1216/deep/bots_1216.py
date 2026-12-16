# -*- coding: utf-8 -*-
"""12/16: 海外からの来訪（広告は日本だけに出しているので、ほぼ巡回・ボット）と、日本からの来訪のカートに入れる割合を、日×時間で並べる。
海外の来訪が多い時間に、日本のお客さんのカートが減るか（お店側のボット対策が本物のお客さんを止めていないか）を見る。"""
import json, math, collections, statistics as st
d = json.load(open('shop_country_dayhour_raw.json'))['data']
for k in ('f', 'j', 'c'): assert not d[k]['parseErrors'], d[k]['parseErrors']
F = collections.defaultdict(int); J = collections.defaultdict(lambda: [0, 0, 0, 0])
for r in d['f']['tableData']['rows']: F[(r['day'], int(r['hour_of_day']))] += int(r['sessions'])
for r in d['j']['tableData']['rows']:
    a = J[(r['day'], int(r['hour_of_day']))]
    for i, k in enumerate(('sessions', 'sessions_with_cart_additions', 'sessions_that_reached_checkout', 'sessions_that_completed_checkout')): a[i] += int(r[k])
def pcdf(k, lam): return sum(math.exp(-lam) * lam ** i / math.factorial(i) for i in range(int(k) + 1))
days = sorted({x[0] for x in J})
base = [x for x in days if x != '2026-12-14']
pj = sum(J[(x, h)][1] for x in base for h in range(24)) / sum(J[(x, h)][0] for x in base for h in range(24))
out = [f"■ 今日 13〜17時台の国別の来訪: " + '・'.join(f"{r['session_country']} {r['sessions']}" for r in d['c']['tableData']['rows'][:14])]
out.append(f"\n■ 日本からの来訪だけのカートに入れる割合（ふだん {pj:.2%}）と、海外からの来訪の数")
out.append("  今日の時間ごと: " + ' '.join(f"{h}時[海外{F[('2026-12-16',h)]}｜日本{J[('2026-12-16',h)][0]}・カート{J[('2026-12-16',h)][1]}]" for h in range(6, 19)))
# 窓ごと
def w(day, hs):
    n = sum(J[(day, h)][0] for h in hs); c = sum(J[(day, h)][1] for h in hs); f = sum(F[(day, h)] for h in hs); done = sum(J[(day, h)][3] for h in hs)
    return n, c, f, done
n, c, f, done = w('2026-12-16', range(13, 18))
out.append(f"  今日 13〜17時台: 日本 {n}・カート {c}（{c/n:.1%}・見込み {n*pj:.1f}・この数以下 {pcdf(c, n*pj):.2%}）・購入 {done}｜海外 {f}（来訪の {f/(n+f):.0%}）")
P = [(x, *w(x, range(13, 18))) for x in base if x != '2026-12-16']
fs = sorted(p[3] for p in P)
out.append(f"  過去の13〜17時台の海外の来訪: {fs[0]}〜{fs[-1]}・真ん中 {st.median(fs):.0f}（今日 {f}・今日より少ない日 {sum(1 for v in fs if v < f)}/{len(fs)}）")
# 時間ブロック（6時間）ごとに 海外の割合 ↔ 日本のカート率
blk = []
for x in base:
    for s in (0, 6, 12, 18):
        if x == '2026-12-16' and s >= 18: continue
        n_, c_, f_, _ = w(x, range(s, s + 6))
        if n_ >= 100: blk.append((x, s, n_, c_ / n_, f_, f_ / (n_ + f_)))
xs = [b[5] for b in blk]; ys = [b[3] for b in blk]
mx, my = st.mean(xs), st.mean(ys)
r = sum((a - mx) * (b - my) for a, b in zip(xs, ys)) / math.sqrt(sum((a - mx) ** 2 for a in xs) * sum((b - my) ** 2 for b in ys))
out.append(f"\n■ 6時間ごとのかたまり {len(blk)}個: 海外の来訪の割合 ↔ 日本の来訪のカート率 の相関 {r:+.2f}")
hi = sorted(blk, key=lambda b: -b[5])[:12]
out.append("  海外の割合が高かったかたまり（上から12個）: 日付 時間帯｜海外の数（割合）｜日本のカート率")
for b in hi: out.append(f"   {b[0][5:]} {b[1]:>2}〜{b[1]+5}時台｜{b[4]:>3}（{b[5]:.0%}）｜{b[3]:.1%}")
top = [b[3] for b in sorted(blk, key=lambda b: -b[5])[:len(blk)//4]]; rest = [b[3] for b in sorted(blk, key=lambda b: -b[5])[len(blk)//4:]]
out.append(f"  海外の割合が高い上位1/4 のカート率の平均 {st.mean(top):.2%} ↔ 残り {st.mean(rest):.2%}")
# カート率が低かったかたまり（下から10個）の海外の数
lo = sorted(blk, key=lambda b: b[3])[:10]
out.append("  カート率が低かったかたまり（下から10個）: 日付 時間帯｜日本のカート率｜海外の数（割合）")
for b in lo: out.append(f"   {b[0][5:]} {b[1]:>2}〜{b[1]+5}時台｜{b[3]:.1%}｜{b[4]:>3}（{b[5]:.0%}）")
# 日ごとの海外の来訪
out.append("\n■ 1日の海外からの来訪: " + ' '.join(f"{x[5:]}:{sum(F[(x,h)] for h in range(24))}" for x in days))
open('bots_1216.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
