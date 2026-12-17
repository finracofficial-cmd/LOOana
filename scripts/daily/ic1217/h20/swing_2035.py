# -*- coding: utf-8 -*-
"""12/17 20:35 ユーザー「落ち込みすぎじゃない。どうしたら改善されるんだ？1日の売れる売れないで差が大きすぎない？」
今日のここまでと、直近28日（11/19〜12/16）の1日ごとの注文・来訪。数字は保存した取得結果から読む。"""
import json, math, statistics as st
S = json.load(open('shop_h2035_raw.json'))['data']
def ple(k, lam): return sum(math.exp(-lam) * lam ** i / math.factorial(i) for i in range(k + 1))
ses = {int(r['hour_of_day']): int(r['sessions']) for r in S['s']['tableData']['rows']}
odr = {int(r['hour_of_day']): int(r['orders']) for r in S['o']['tableData']['rows']}
out = []; P = out.append
P('■ 今日（20:35 まで・20時台は途中）')
for nm, a, b in [('0〜15時台', 0, 15), ('16時〜20:35', 16, 20), ('19時〜20:35', 19, 20), ('0時〜20:35', 0, 20)]:
    s = sum(ses.get(h, 0) for h in range(a, b + 1)); o = sum(odr.get(h, 0) for h in range(a, b + 1)); e = s * 0.03; w = 2 * math.sqrt(e)
    P(f"{nm}｜来訪 {s}｜注文 {o}｜来訪×3% ＝ {e:.1f}（幅 {max(0, e - w):.0f}〜{e + w:.0f}）｜この数以下 {ple(o, e):.1%}")
d = {r['day']: int(r['orders']) for r in S['d']['tableData']['rows']}; v = {r['day']: int(r['sessions']) for r in S['ds']['tableData']['rows']}
days = sorted(d); oo = [d[x] for x in days]; vv = [v[x] for x in days]; rr = [d[x] / v[x] for x in days]
P(''); P('■ 直近28日（11/19〜12/16）1日ごと')
P(f"注文: {min(oo)}〜{max(oo)}件・平均 {st.mean(oo):.1f}・標準偏差 {st.pstdev(oo):.1f}（数の少なさだけなら {math.sqrt(st.mean(oo)):.1f}）")
P(f"来訪: {min(vv)}〜{max(vv)}・平均 {st.mean(vv):.0f}")
p = sum(oo) / sum(vv); sd_b = st.mean([math.sqrt(p * (1 - p) / n) for n in vv])
P(f"来訪あたりの注文: {min(rr):.2%}〜{max(rr):.2%}・全体 {p:.2%}・日ごとの標準偏差 {st.pstdev(rr):.2%}（数の少なさだけなら {sd_b:.2%}・比 {st.pstdev(rr)/sd_b:.2f}）")
for nm, sl in [('11/19〜11/25', slice(0, 7)), ('11/26〜12/02', slice(7, 14)), ('12/03〜12/09', slice(14, 21)), ('12/10〜12/16', slice(21, 28))]:
    P(f"{nm}｜来訪/日 {st.mean(vv[sl]):.0f}｜注文/日 {st.mean(oo[sl]):.1f}｜来訪あたり {sum(oo[sl])/sum(vv[sl]):.2%}")
for n in (55, 70, 110):
    P(f"1日 {n}件の店: 注文のぶれ ±{1/math.sqrt(n):.0%}（2σ で {n-2*math.sqrt(n):.0f}〜{n+2*math.sqrt(n):.0f}件）｜利益のぶれ 倍率1.4 で ±{1/math.sqrt(n)*3.5:.0%}・倍率1.7 で ±{1/math.sqrt(n)*2.43:.0%}")
open('swing_2035.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
