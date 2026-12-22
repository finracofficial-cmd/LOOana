# -*- coding: utf-8 -*-
"""two_day_test_1222 の確かめ: 「出してから何日まで」を 10・14・21日に変えても同じ向きか。商品ごとに1票でも同じ向きか。
商品を丸ごと引き直す（重なる日をばらばらにしない）と、差がどのくらいぶれるか。出力 two_day_sens_1222.txt"""
import io, contextlib, random, collections
R = '/home/user/LOOana/'; H = R + 'scripts/daily/ic1222/feel/'; g = {}
s = open(H + 'two_day_test_1222.py', encoding='utf-8').read(); s = s[:s.index("open(H + 'two_day_test_1222.txt'")]
with contextlib.redirect_stdout(io.StringIO()): exec(s, g)
rec = g['rec']; out = []; O = out.append; rt = lambda x: sum(r['g7'] for r in x) / sum(r['a7'] for r in x) if x else float('nan')
for lim in (10, 14, 21):
    y = [r for r in rec if 4 <= r['age'] < lim and r['k7'] >= 4 and r['m7'] >= 1.25]; b = [r for r in y if r['m2'] < 1.0]; k = [r for r in y if r['m2'] >= 1.0]
    o = [r for r in rec if r['age'] >= lim and r['k7'] >= 7 and r['m7'] >= 1.25]; ob = [r for r in o if r['m2'] < 1.0]; ok = [r for r in o if r['m2'] >= 1.0]
    O(f"{lim}日で分ける｜{lim}日以内: この2日 1.0 未満 {len(b)}日・{len({r['n'] for r in b})}商品 → その後7日 {rt(b):.2f}／1.0 以上 {len(k)}日・{len({r['n'] for r in k})}商品 → {rt(k):.2f}｜それより長い: 1.0 未満 {len(ob)}日・{len({r['n'] for r in ob})}商品 → {rt(ob):.2f}／1.0 以上 {len(ok)}日・{len({r['n'] for r in ok})}商品 → {rt(ok):.2f}")
random.seed(1222)
def boot(x, n=2000):
    by = collections.defaultdict(list); [by[r['n']].append(r) for r in x]; ks = list(by); z = []
    for _ in range(n): z.append(rt([r for _ in ks for r in by[random.choice(ks)]]))
    z.sort(); return z[int(n * .1)], z[int(n * .9)]
for lab, y in (('14日以内・この2日 1.0 未満', [r for r in rec if 4 <= r['age'] < 14 and r['k7'] >= 4 and r['m7'] >= 1.25 and r['m2'] < 1.0]), ('14日以内・この2日 1.0 以上', [r for r in rec if 4 <= r['age'] < 14 and r['k7'] >= 4 and r['m7'] >= 1.25 and r['m2'] >= 1.0]), ('15日目から・この2日 1.0 未満', [r for r in rec if r['age'] >= 14 and r['k7'] >= 7 and r['m7'] >= 1.25 and r['m2'] < 1.0]), ('15日目から・この2日 1.0 以上', [r for r in rec if r['age'] >= 14 and r['k7'] >= 7 and r['m7'] >= 1.25 and r['m2'] >= 1.0])):
    lo, hi = boot(y); O(f"{lab}: その後7日 {rt(y):.2f}（商品を引き直した幅 80%: {lo:.2f}〜{hi:.2f}）")
open(H + 'two_day_sens_1222.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
